"""Locate floor questions in daily House editions, keeping civil and sitting dates separate."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
import re
import subprocess

from primary import LOCATOR
from reconcile import episodes, gov_roll
from snapshot import BILL_MENTION
from sources import DATA, digest, dump_csv, load, order, require, rows

# Civil timestamps after midnight on the previous House legislative day.
LATE = {"2020-03-14": "2020-03-13", "2021-02-27": "2021-02-26"}
EDITION = {"2019-01-03": "-v165", "2022-05-11": "-i80", "2022-05-19": "-i86",
           "2023-05-31": "-i93", "2024-04-15": "-i64"}
# Recorded motion identifiers, read independently of the bill histories.
BATCHES = {
    "2021-04-20": [125], "2021-05-12": [137], "2021-05-18": [148],
    "2021-06-15": [159], "2021-06-23": [177], "2021-06-29": [191],
    "2021-07-20": [212], "2022-07-19": [374], "2022-07-27": [401],
    "2022-09-14": [426], "2022-09-20": [443], "2022-09-29": [473],
    "2022-11-17": [481], "2022-12-01": [495, 496], "2022-12-06": [504],
    "2022-12-14": [522],
}
ROLL = re.compile(r"\[\s*Roll\s+No\.?\s*0*([1-9]\d*)\s*\]", re.I)
PRINTED = re.compile(r"\bH([1-9]\d{0,5})\b")
DATES = re.compile(r"\b(JANUARY|FEBRUARY|MARCH|APRIL|MAY|JUNE|JULY|AUGUST|SEPTEMBER|OCTOBER"
                   r"|NOVEMBER|DECEMBER)\s+0?([1-9]\d?),\s+(20\d\d)\b", re.I)


def pkg(day):
    day = LATE.get(day, day)
    return "CREC-" + day + EDITION.get(day, "")


def pages(path, layout, cache_text=False):
    cache = path.with_suffix(".txt" if layout else ".raw")
    if cache_text and cache.exists():
        return cache.read_text()
    return subprocess.run(["pdftotext", "-layout" if layout else "-raw", str(path), "-"],
                          capture_output=True, check=True).stdout.decode()


def grouped_members(folder, ts, cache_text=False):
    result = []
    for d, numbers in BATCHES.items():
        package = pkg(d)
        path = folder / (package + "-house.pdf")
        raw = pages(path, False, cache_text)
        assigned = {}
        records = {t.bill: t for t in ts if t.scope == "collective" and t.date == d}
        for n in numbers:
            split = re.split(r"\[Roll No\. " + str(n) + r"\]", raw)
            require(len(split) == 2, ("Ambiguous roll", d, n))
            portion = re.sub(r"VerDate[^\f]+\fCONGRESSIONAL RECORD[^\n]*\n", "", split[0])
            clean = " ".join(portion.replace("-\n", "").split())
            start = clean.rfind("I move to suspend")
            require(start >= 0, ("Missing motion", d, n))
            motion = clean[start:start+950].split("The Clerk")[0]
            members = ["117-hr-" + i for i in BILL_MENTION.findall(motion)]
            require(members and len(set(members)) == len(members), (d, n, members))
            for b in members:
                require(b in records and b not in assigned, ("Check collective assignment", b, d, n))
                assigned[b] = n
                require(b.split("-")[-1] in BILL_MENTION.findall(records[b].end["text"]), (b, d))
            roll_page = split[0].count("\f") + 1
            page = re.findall(r"CONGRESSIONAL RECORD[^\n]{0,32}?\b(H\d+)\b", split[0])
            result.append(dict(record_day=d, roll=n, rule="117-hres-" + records[members[0]].rules[0],
                               focal_measures="|".join(members), focal_count=len(members),
                               roll_page=page[-1] if page else "", pdf_page=roll_page,
                               source=f"{LOCATOR}{package}/pdf/{path.name}#page={roll_page}",
                               source_sha256=digest(path)))
        require(set(assigned) == set(records), ("Incomplete printed scope", d, set(records)-set(assigned)))
    require(len(result) == 17 and sum(int(r["focal_count"]) for r in result) == 174, "Batch totals")
    return result


def page_number(text):
    header = PRINTED.search(text[:800])
    if header:
        return "H" + header[1]
    footer = PRINTED.search(text[-900:])
    return "H" + footer[1] if footer else ""


def locations(folder, ts, use_cache=False):
    agenda = defaultdict(set)
    for t in ts:
        for e in (t.start, t.end):
            if e:
                agenda[pkg(e["dt"])].add((e["dt"], t.bill, gov_roll(e)))
        if t.outcome == "open":
            for e in t.evidence:
                agenda[pkg(e["dt"])].add((e["dt"], t.bill, gov_roll(e)))
    missing, sources, anchors = [], [], []
    for package, targets in sorted(agenda.items()):
        nums, votes = defaultdict(list), defaultdict(list)
        day = package[5:15]
        dt = date.fromisoformat(day)
        contents = {}
        for book in ("house", "bk2", "bk3"):
            path = folder / f"{package}-{book}.pdf"
            if not path.exists():
                missing.append(path.name)
                break
            raw = pages(path, True, use_cache)
            pp = raw.split("\f")
            if not pp[-1].strip():
                pp.pop()
            contents[book] = pp
            for index, page in enumerate(pp, 1):
                # The second book may include the Daily Digest and Senate.
                if book != "house" and index > 1 and not re.search(
                        r"CONGRESSIONAL RECORD.{0,6}HOUSE\b", page[:1200]):
                    continue
                for n in set(BILL_MENTION.findall(page)):
                    nums[int(n)].append((book, index))
                for n in set(ROLL.findall(page)):
                    votes[int(n)].append((book, index))
            header = " ".join(raw[:6000].split())
            reported_day = any((month.upper(), int(d), int(y)) == (dt.strftime("%B").upper(), dt.day, dt.year)
                               for month, d, y in DATES.findall(header))
            sources.append(dict(package=package, book=book, record_day=day, date_in_header=int(reported_day),
                                pages=len(pp), url=f"{LOCATOR}{package}/pdf/{path.name}", sha256=digest(path)))
            if "incomplete record of house proceedings" not in " ".join(raw.lower().split()):
                break
        if not contents:
            continue
        for civil, b, vote in sorted(targets, key=lambda v: (v[0], order(v[1]), v[2] or (0, 0))):
            n = int(b.split("-")[-1])
            pages_bill = nums[n]
            pages_vote = votes[vote[1]] if vote else []
            book, p = (pages_vote or pages_bill or [("house", None)])[0]
            anchors.append(dict(bill_id=b, action_day=civil, package=package, book=book, record_day=day,
                                roll=vote[1] if vote else "", bill_hit=int(bool(pages_bill)),
                                roll_hit=int(bool(pages_vote)) if vote else "",
                                match_basis="printed_roll" if pages_vote else "measure_mention" if pages_bill else "unlocated",
                                pdf_page=p, printed_page=page_number(contents[book][p-1]) if p else "",
                                bill_pages="|".join(f"{k}.{v}" for k, v in pages_bill),
                                roll_pages="|".join(f"{k}.{v}" for k, v in pages_vote)))
    print(len(sources), "daily files", Counter(a["match_basis"] for a in anchors),
          "missing", len(missing), missing[:10])
    print("Unmatched headers", [r["package"] for r in sources if not r["date_in_header"]][:10])
    return sources, anchors, missing


def main():
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument("--out", type=Path, default=DATA)
    p.add_argument("--local-text", action="store_true", help="Use local extractions only for exploratory checks")
    p.add_argument("--batches-only", action="store_true")
    args = p.parse_args()
    ts = [t for rec in load(DATA / "house-histories.jsonl.gz") for t in episodes(rec)]
    dump_csv(args.out / "collective-rolls.csv", grouped_members(args.folder, ts, args.local_text))
    if not args.batches_only:
        sources, anchors, missing = locations(args.folder, ts, args.local_text)
        dump_csv(args.out / "record-days.csv", sources)
        dump_csv(args.out / "record-anchors.csv", anchors)
        require(not missing, ("Missing editions", len(missing)))


if __name__ == "__main__":
    main()
