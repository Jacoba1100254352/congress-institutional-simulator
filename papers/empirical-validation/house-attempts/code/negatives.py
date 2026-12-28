"""Re-read sampled no-floor cases without relying on action codes or the classifier."""
from __future__ import annotations

import argparse
from collections import defaultdict
from pathlib import Path
import re
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from sources import (CACHE, KNOWN_ARCHIVE_PINS, PILOT, RAW, cohort, digest, dump_csv, frame,
                     order, require, rows)


def test_absence(evidence, cache=CACHE, holdback=False, clerk=None):
    """Return all leads, including non-operative mentions. Absence is source-specific."""
    panel = frame()
    labels = cohort(panel)
    ids = {r["bill_id"] for r in rows(PILOT) if r["stratum"].startswith("no_floor_")}
    if holdback:
        ids.update(b for b, s in labels.items() if s == "negative_holdback")
    require(len(ids) == (12 if holdback else 4), "Negative sample changed")
    results = []
    for c in (116, 117):
        paths = {kind: cache / f"BILLSTATUS-{c}-{kind}.zip" for kind in ("hr", "hres")}
        for kind, path in paths.items():
            require(digest(path) == KNOWN_ARCHIVE_PINS[c, kind][0], path)
        chosen = {b.split("-")[-1]: b for b in ids if b.startswith(str(c))}
        mentioned = defaultdict(set)
        rx = re.compile(r"\bH\s*\.?\s*R\s*\.?\s*(\d+)\b", re.I)
        with ZipFile(paths["hres"]) as resolutions:
            files = [f for f in resolutions.namelist() if f.endswith(".xml")]
            require(len(files) == KNOWN_ARCHIVE_PINS[c, "hres"][1], c)
            for f in files:
                # Cross-check titles, actions, and the independent related-bill index.
                r = ET.fromstring(resolutions.read(f)).find("bill")
                fields = [r.findtext("title", ""), *[n.text or "" for n in
                          r.findall("titles/item/title") + r.findall("actions/item/text")]]
                matches = set(rx.findall(" ".join(fields)))
                matches.update(n.findtext("number") for n in r.findall("relatedBills/item")
                               if n.findtext("type", "").upper() == "HR")
                for n in matches & set(chosen):
                    mentioned[n].add(r.findtext("number"))
        vfile = evidence / "voteview" / f"H{c}.csv" if evidence is not None else None
        index = rows(vfile) if vfile else []
        with ZipFile(paths["hr"]) as bills:
            for n, key in sorted(chosen.items(), key=lambda x: int(x[0])):
                b = ET.fromstring(bills.read(f"BILLSTATUS-{c}hr{n}.xml")).find("bill")
                items = b.findall("actions/item")
                require(items and len(items) == int(panel[key]["actions_count"]), key)
                candidates = [a for a in items if a.findtext("type") in
                              ("Floor", "ResolvingDifferences") or a.find("recordedVotes/item") is not None
                              or re.search(r"under suspension|on passage|passed House|considered under"
                                           r"|motion to (?:agree|adopt)|deemed|concurred",
                                           a.findtext("text", ""), re.I)]
                votes = [v for v in index if v["bill_number"].upper() == "HR" + n]
                grants = [r for r in rows(RAW / "house_special_rule_grants.csv")
                          if r["covered_measure_id"] == key]
                result = dict(bill_id=key, sample=labels[key], actions=len(items),
                              action_candidates=len(candidates), rule_files=len(files),
                              referenced_by="|".join(sorted(mentioned[n], key=int)), survey_grants=len(grants))
                if vfile:
                    result.update(voteview_rows=len(index), voteview_matches=len(votes),
                                  voteview_source=f"https://voteview.com/static/data/out/rollcalls/H{c}_rollcalls.csv",
                                  voteview_sha256=digest(vfile))
                result.update(bill_xml_sha256=panel[key]["source_xml_sha256"])
                if clerk is not None:
                    series = [r for r in clerk if (int(r["year"]) - 2019)//2 + 116 == c]
                    result.update(clerk_rows=len(series), clerk_matches=sum(r["subject"] == key for r in series))
                results.append(result)
    return results


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("evidence", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--archive-dir", type=Path, default=CACHE)
    p.add_argument("--holdback", action="store_true")
    p.add_argument("--clerk", type=Path)
    args = p.parse_args()
    checks = test_absence(args.evidence, args.archive_dir, args.holdback,
                          rows(args.clerk) if args.clerk else None)
    dump_csv(args.out, checks)
    print("Negative rechecks", len(checks))
