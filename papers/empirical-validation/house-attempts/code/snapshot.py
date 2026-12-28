"""Create an offline evidence subset from the pinned government sources, with no model predictions."""
from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path
import re
from zipfile import ZipFile
from xml.etree import ElementTree as ET

from primary import SIZES, clerk_row
from sources import (CACHE, DATA, KNOWN_ARCHIVE_PINS, RAW, YEARS, digest, dump_csv, frame, get_records,
                     order, require, rows, write_jsonl)

BILL_MENTION = re.compile(r"\bH\s*\.?\s*R\s*\.?\s*(\d+)\b", re.I)
FLAG = re.compile(r"suspend|suspension|agreed to|agree to|pass(?:age|ed| the)|deem|concur|considered"
                  r"|conference report|order.*House|H\.\s*Res\.", re.I)


def collect_hr(cache, dest):
    panel = frame()
    seen = set()
    stats = Counter()

    def all_rows():
        for c in YEARS:
            records = []
            for rec in get_records(cache, c, "hr", None, panel):
                key = rec["bill"]
                require(key in panel and key not in seen, key)
                seen.add(key)
                stats["all_actions"] += rec["count"]
                # Preserve original item positions even where committee referrals,
                # unrelated Senate business and signing actions are left out.
                ev = [e for e in rec["events"] if e["typ"] in ("Floor", "ResolvingDifferences")
                      or e["votes"] or FLAG.search(e["text"]) or e["code"].startswith(("H3", "H4", "H1B"))]
                if not ev and not rec["amendments"] and panel[key]["floor_considered"] == "0":
                    continue
                rec["events"] = ev
                stats["retained"] += len(ev)
                records.append(rec)
            print(c, "candidate histories", len(records), stats, flush=True)
            yield from sorted(records, key=lambda r: order(r["bill"]))

    write_jsonl(dest / "house-histories.jsonl.gz", all_rows())
    require(seen == set(panel), "Incomplete read")
    print("Verified bill members and action hashes", len(seen), flush=True)


def collect_hres(cache, dest):
    panel = frame()
    all_rules = []
    crossrefs = []
    for c in YEARS:
        path = cache / f"BILLSTATUS-{c}-hres.zip"
        with ZipFile(path) as z:
            for rec in get_records(cache, c, "hres", None, panel):
                key = rec["bill"]
                _, _, n = key.split("-")
                b = ET.fromstring(z.read(f"BILLSTATUS-{c}hres{n}.xml")).find("bill")
                scope = [b.findtext("title", ""), *[i.text or "" for p in ("titles/item/title",
                         "actions/item/text", "summaries/item/text") for i in b.findall(p)]]
                named = {v for t in scope for v in BILL_MENTION.findall(t)}
                linked = {v.findtext("number") for v in b.findall("relatedBills/item")
                          if v.findtext("type", "").upper() == "HR"}
                passed = [e for e in rec["events"] if (e["src"] == "2" and e["code"] in ("H37100", "H37300")
                          and re.search("agreed to|passed", e["text"], re.I) and
                          not re.search("failed|rejected|not agreed", e["text"], re.I))
                          or e["code"] == "8000"]
                for num in sorted((named | linked) - {None}, key=int):
                    if f"{c}-hr-{num}" in panel:
                        crossrefs.append(dict(rule_id=key, bill_id=f"{c}-hr-{num}", named=int(num in named),
                                              related=int(num in linked), adoption_signal=int(bool(passed))))
                if not (passed or named or linked):
                    continue
                rec["title"] = b.findtext("title", "")
                rec["events"] = [e for e in rec["events"] if e in passed or e["votes"] or
                                 (e["src"] == "2" and e["typ"] == "Floor" and FLAG.search(e["text"]))]
                rec["adoption_indices"] = [e["i"] for e in passed]
                all_rules.append(rec)
        print(c, "cumulative resolution candidates", len(all_rules), flush=True)
    write_jsonl(dest / "resolution-histories.jsonl.gz", sorted(all_rules, key=lambda r: order(r["bill"])))
    dump_csv(dest / "resolution-links.csv", sorted(crossrefs, key=lambda r: (order(r["rule_id"]),
                                                                             order(r["bill_id"]))))


def collect_clerk(evidence, dest):
    result = []
    for year, high in SIZES.items():
        for roll in range(1, high + 1):
            result.append(clerk_row(evidence / "clerk" / f"{year}-{roll:03d}.xml"))
    require(len(result) == len(set(r["source"] for r in result)) == 3193, "Roll sequence")
    dump_csv(dest / "clerk-index.csv", result)
    print("Verified rolls", len(result), flush=True)


def pins(cache, dest):
    result = []
    for c in YEARS:
        for kind in ("hr", "hres"):
            pin, count = KNOWN_ARCHIVE_PINS[int(c), kind]
            file = cache / f"BILLSTATUS-{c}-{kind}.zip"
            require(digest(file) == pin, file)
            result.append(dict(file=file.name, sha256=pin, members=count,
                               url=f"https://www.govinfo.gov/bulkdata/BILLSTATUS/{c}/{kind}/{file.name}"))
    dump_csv(dest / "archive-pins.csv", result)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("scope", choices=["hr", "hres", "clerk", "pins", "all"])
    p.add_argument("--archive-dir", type=Path, default=CACHE)
    p.add_argument("--evidence", type=Path)
    p.add_argument("--out", type=Path, default=DATA)
    args = p.parse_args()
    for key, func in (("pins", pins), ("hr", collect_hr), ("hres", collect_hres), ("clerk", collect_clerk)):
        if args.scope in (key, "all"):
            func(args.evidence if key == "clerk" else args.archive_dir, args.out)
