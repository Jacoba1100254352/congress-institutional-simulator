"""Independently reconstruct issue and page accounting, including the special volumes."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from pathlib import Path
import re

from inventory import COVERAGE, EXTENTS, SHARED
from sources import DATA, digest, dump_csv, require, rows

RANGES = {("CREC-2019-12-17", "bk3"): (424, "H11484/12112"),
          ("CREC-2020-12-21", "bk4"): (541, "H8851/9148"),
          ("CREC-2022-03-09", "bk4"): (739, "H3215/3708")}
BLANK = {"CREC-2019-01-18": 238, "CREC-2020-01-27": 30, "CREC-2021-02-08": 16,
         "CREC-2022-01-18": 20, "CREC-2024-01-09": 12}
KINDS = {"2019-02-13": "conference", "2019-12-09": "conference", "2019-12-17": "statement",
         "2020-12-03": "conference", "2020-12-21": "House_amendment", "2021-12-07": "statement",
         "2022-03-09": "House_amendment", "2022-12-08": "authorization",
         "2023-12-06": "conference", "2024-03-22": "statement"}
MOTION = re.compile(r"the speaker pro tempore\.|\bi (?:call up|move to suspend|ask unanimous consent)\b"
                    r"|the question was taken", re.I)


def inspect(external, audit):
    details = []
    for r in rows(audit/"issue-inventory.csv"):
        pkg, part = r["package"], r["book"]
        if r["folder"] != "inserts" and not (pkg in BLANK and part == "house"):
            continue
        raw = external/r["folder"]/f"{pkg}-{part}.raw"
        require(digest(raw) == r["text_sha256"], raw)
        text = raw.read_text()
        pages = text.split("\f")
        p, label, signal = "", "", ""
        if part == "house":
            p, kind = BLANK[pkg], "printer_only"
            require(pages[p-1].startswith("VerDate ") and len(pages[p-1]) <= 160 and
                    int(r["last"])-int(r["first"])+1 == int(r["H_pages"])+1, pkg)
        else:
            kind = KINDS[pkg[5:]] if part == "bk2" else "statement"
            signal = len(MOTION.findall(" ".join(re.sub(r"(\w)-\s*\n(?=\w)", r"\1", text).split())))
            require(not signal, "Check insert "+pkg)
            if (pkg, part) in RANGES:
                p, label = RANGES[pkg, part]
                require(label in pages[p-1][:120], (pkg, label))
        details.append(dict(package=pkg, book=part, content=kind, special_leaf=p, range_printed=label,
                            motion_phrases=signal, source=r["source"]+("#page="+str(p) if p else "")))
    return details


def validate(audit):
    records = rows(audit/"issue-inventory.csv")
    catalog = {r["package"]: r for r in rows(audit/"issue-metadata.csv")}
    coverage = rows(audit/"volumes.csv")
    old = {(r["package"], r["book"]): r["sha256"] for r in rows(DATA/"record-days.csv")}
    index = {(r["package"], r["book"]): r["sha256"] for r in records}
    require(len(index) == len(records) == 1302 and old.items() <= index.items(), "Source membership")
    listing = defaultdict(list)
    for r in records:
        listing[r["package"]].append(r)
        require(r["congress"] in ("116", "117", "118") and r["issue"] and
                re.fullmatch("[0-9a-f]{64}", r["sha256"]), r)
    maps = sum(int(r["packages"]) for r in rows(audit/"sitemap-pins.csv"))
    require(maps-2+3 == len(listing) == 1276, "Edition count")
    ignored = {pkg for pkg, books in listing.items() if books[0]["sitemap"] == "0"}
    require(ignored == {"CREC-2023-05-31-i93", "CREC-2025-01-02", "CREC-2025-01-03-v170"}, ignored)
    for pkg, books in listing.items():
        first = books[0]
        require(len({(r["volume"], r["issue"]) for r in books}) == 1, pkg)
        if first["book"] == "dailydigest":
            require(len(books) == 1 and not catalog[pkg]["first"] and first["digest_no_sitting"] in
                    ("stated", "season_typo", "see_"+SHARED.get(pkg, "?")), pkg)
            if pkg in SHARED:
                partner = listing[SHARED[pkg]][0]
                require(partner["book"] == "house" and partner["package"][:15] == pkg[:15], pkg)
        if pkg in catalog:
            m = catalog[pkg]
            require(all(first[name] == m[name] for name in ("volume", "issue", "first")), pkg)
            require((m["last"], books[-1]["last"]) == tuple(map(str, EXTENTS.get(pkg, (m["last"],)*2))), pkg)
    holes = rows(audit/"pagination.csv")
    leaves = rows(audit/"extra-pages.csv")
    require(len(leaves) == 21 and {x["range_printed"] for x in leaves if x["range_printed"]} ==
            {v[1] for v in RANGES.values()}, "Extra leaves")
    require({r["within_section"] for r in holes if r["within_section"]} == set(BLANK), "Blank leaves")
    ranges = {(int(r["volume"]), int(r["first"]), int(r["last"])) for r in holes if int(r["count"]) > 1}
    require(ranges == {(165, 11485, 12112), (166, 8852, 9148), (168, 3216, 3708)}, ranges)
    for summary in coverage:
        v = summary["volume"]
        part = [r for r in records if r["volume"] == v]
        number = Counter(int(r["issue"]) for r in part if r["book"] in ("house", "dailydigest"))
        require(number == Counter(range(1, int(summary["final_number"])+1)), v)
        missing = [x for x in holes if x["volume"] == v]
        require(all(int(x["first"]) % 2 == 0 for x in missing if x["count"] == "1"), v)
        count = sum(int(r["H_pages"]) for r in part)
        require(count == int(summary["distinct_H"]) and
                count+sum(int(h["count"]) for h in missing) == int(summary["last_H"]), v)
    print(len(listing), "issues,", len(records), "sections,", sum(int(r["H_pages"]) for r in records),
          "numbered House leaves, all issue numbers accounted for")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--evidence", type=Path)
    p.add_argument("--data", type=Path, default=COVERAGE)
    args = p.parse_args()
    if args.evidence:
        dump_csv(args.data/"extra-pages.csv", inspect(args.evidence, args.data))
    validate(args.data)
