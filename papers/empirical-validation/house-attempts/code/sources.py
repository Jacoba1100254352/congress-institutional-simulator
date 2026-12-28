"""Pin the original sampling frame and collect reusable public evidence."""
from __future__ import annotations

import argparse
import csv
from collections import defaultdict
import gzip
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET
import zipfile

STUDY = Path(__file__).resolve().parents[1]
ROOT = STUDY.parents[2]
RAW = ROOT / "data/validation/raw"
DATA = STUDY / "data"
CACHE = ROOT / "out/validation-cache/govinfo-billstatus"
sys.path.insert(0, str(ROOT / "scripts/validation"))
from build_govinfo_bill_census_dataset import (  # noqa: E402
    KNOWN_ARCHIVE_PINS, at, canonical_actions_sha256, children, parse_actions, text_at
)

PILOT = ROOT / "reports/house-floor-attempt-pilot-sample.csv"
FIXTURES = {"118-hr-9495", "118-hr-4366"}
MIXED = "mixed_special_rule_and_suspension"
YEARS = ("116", "117", "118")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def rows(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def dump_csv(path, table, columns=None):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns or list(table[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(table)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def order(key):
    congress, kind, number = key.split("-")
    return int(congress), kind, int(number)


def frame():
    items = rows(RAW / "house_agenda_control.csv")
    panel = {row["bill_id"]: row for row in items}
    require(len(items) == len(panel) == 29335, "Unexpected frame or duplicate ID")
    return panel


def cohort(panel):
    """Independent reconstruction. Never use the new labels for sampling."""
    groups = defaultdict(list)
    for k, v in panel.items():
        if v["congress"] not in YEARS[:2]:
            continue
        stratum = v["floor_path"]
        if v["floor_considered"] == "0":
            stratum = "no_floor_" + ("committee_advanced" if int(v["committee_advanced"])
                                     else "no_committee_advance")
        groups[v["congress"], stratum].append(k)
    expected, holdback = {}, set()
    for (c, stratum), bills in groups.items():
        if stratum not in {MIXED, "adopted_special_rule", "suspension",
                           "no_floor_committee_advanced", "no_floor_no_committee_advance"}:
            continue
        ranking = sorted((sha256(("house-floor-pilot-v1:" + b).encode()).hexdigest(), b) for b in bills)
        for rank, (_, bill) in enumerate(ranking[:6 if stratum == MIXED else 1], 1):
            expected[bill] = (c, stratum, rank, len(bills))
        if stratum.startswith("no_floor_"):
            # Two additional negative checks per original Congress and advancement status.
            holdback.update(b for _, b in ranking[1:3])
    actual = rows(PILOT)
    require(len(actual) == len(expected) == 20, "Unexpected pilot size")
    require(len(holdback) == 8 and not holdback.intersection(expected), "Invalid negative holdback")
    for row in actual:
        key = row["bill_id"]
        value = (row["cohort"], row["stratum"], int(row["rank_in_stratum"]), int(row["stratum_size"]))
        require(expected.get(key) == value, f"Unexpected pilot bill or rank {key}")
        for field in ("source_url", "source_xml_sha256", "actions_sha256"):
            require(row[field] == panel[key][field], f"{field} mismatch for {key}")
    require(set(expected) == {r["bill_id"] for r in actual}, "Sample membership differs")
    mixed = {b for b, r in panel.items() if r["congress"] in YEARS[:2] and r["floor_path"] == MIXED}
    require(len(mixed) == 38 and len(mixed.intersection(expected)) == 12, "Mixed frame changed")
    return {**{b: "original20" for b in expected},
            **{b: "mixed_extra" for b in mixed - set(expected)},
            **{b: "negative_holdback" for b in holdback},
            **{b: "known_fixture" for b in FIXTURES}}


def version(item):
    urls = [text_at(e, "url") for e in children(at(item, "formats"), "item")]
    ids = sorted({part for url in urls for part in re.findall(r"(?:BILLS|PLAW)-\w+", url)})
    return [text_at(item, "date")[:10], text_at(item, "type"), ids]


def record(blob, key, panel):
    b = at(ET.fromstring(blob), "bill")
    c, kind, n = key.split("-")
    require(text_at(b, "congress") == c and
            (text_at(b, "number") or text_at(b, "billNumber")) == n and
            (text_at(b, "type") or text_at(b, "billType")).lower() == kind, f"Identity mismatch {key}")
    history = parse_actions(b)
    xml_hash, actions_hash = sha256(blob).hexdigest(), canonical_actions_sha256(history)
    if kind == "hr":
        require(panel[key]["source_xml_sha256"] == xml_hash and
                panel[key]["actions_sha256"] == actions_hash, f"History mismatch {key}")
    amendments = []
    for m in children(at(b, "amendments"), "amendment"):
        if text_at(m, "type") == "HAMDT":
            latest = at(m, "latestAction")
            amendments.append([text_at(m, "number"), text_at(latest, "actionDate"),
                               text_at(latest, "actionTime"), text_at(latest, "text")])
    return dict(bill=key, xml=xml_hash, history=actions_hash, count=len(history), amendments=amendments,
                versions=[version(v) for v in children(at(b, "textVersions"), "item")],
                events=[dict(i=i, dt=a.date, tm=a.time, typ=a.action_type, code=a.code,
                             src=a.source_code, org=a.source_name, text=a.text, votes=list(a.recorded_votes))
                        for i, a in enumerate(history)])


def get_records(directory, congress, kind, wanted, panel):
    path = directory / f"BILLSTATUS-{congress}-{kind}.zip"
    pin, size = KNOWN_ARCHIVE_PINS[int(congress), kind]
    require(digest(path) == pin, f"Archive hash mismatch {path.name}")
    with zipfile.ZipFile(path) as z:
        names = [s for s in z.namelist() if s.endswith(".xml")]
        require(len(names) == len(set(names)) == size, f"Archive inventory changed {path.name}")
        found = set()
        for name in sorted(names):
            match = re.fullmatch(rf"BILLSTATUS-{congress}{kind}(\d+)\.xml", name)
            require(match, f"Unexpected member {name}")
            key = f"{congress}-{kind}-{match[1]}"
            if wanted is not None and key not in wanted:
                continue
            require(key not in found, f"Duplicate measure {key}")
            found.add(key)
            yield record(z.read(name), key, panel)
        if wanted is not None:
            require(found == {k for k in wanted if k.startswith(f"{congress}-{kind}-")}, "Missing record")


def write_jsonl(path, values):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("wb") as file, gzip.GzipFile(filename="", mode="wb", fileobj=file, mtime=0) as compressed:
        for rec in values:
            compressed.write((json.dumps(rec, separators=(",", ":"), ensure_ascii=False) + "\n").encode())


def load(path):
    with gzip.open(path, "rt", encoding="utf-8") as file:
        for line in file:
            yield json.loads(line)


def extract(scope, directory, dest):
    panel = frame()
    labels = cohort(panel)
    use = {"pilot": {"original20", "known_fixture"},
           "mixed": {"original20", "known_fixture", "mixed_extra"},
           "checks": set(labels.values())}
    chosen = {b for b in labels if labels[b] in use[scope]}
    records = {r["bill"]: r for c in YEARS for r in get_records(directory, c, "hr", chosen, panel)}
    require(set(records) == chosen, "Sample incomplete")
    write_jsonl(dest, (records[k] for k in sorted(records, key=order)))
    print(f"{scope}: {len(chosen - FIXTURES)} development bills, {len(FIXTURES)} fixtures, "
          f"{sum(r['count'] for r in records.values())} actions")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("scope", choices=("pilot", "mixed", "checks"))
    p.add_argument("output", type=Path)
    p.add_argument("--archive-dir", type=Path, default=CACHE)
    args = p.parse_args()
    extract(args.scope, args.archive_dir, args.output)
