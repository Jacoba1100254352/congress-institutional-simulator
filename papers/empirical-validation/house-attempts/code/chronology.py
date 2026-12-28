"""Reconcile original first dates with all substantive House visits and available clocks."""
from __future__ import annotations

import argparse
from collections import Counter
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as ET

from attempts import precedes, role
from reconcile import episodes
from sources import (CACHE, DATA, KNOWN_ARCHIVE_PINS, STUDY, YEARS, digest, dump_csv, frame, load, order,
                     require, rows, parse_actions)
from build_govinfo_bill_census_dataset import (committee_discharged_match, committee_ordered_reported_match,
                                               committee_reported_match)


def extract(cache, dest):
    panel = frame()
    clocks = []
    for c in YEARS:
        path = cache / f"BILLSTATUS-{c}-hr.zip"
        require(digest(path) == KNOWN_ARCHIVE_PINS[int(c), "hr"][0], path)
        with ZipFile(path) as z:
            cooccur = [b for b, r in panel.items() if r["congress"] == c and
                       r["committee_advanced"] == r["floor_considered"] == "1"]
            for b in sorted(cooccur, key=order):
                r = panel[b]
                blob = z.read(f"BILLSTATUS-{c}hr{b.split('-')[-1]}.xml")
                require(sha256(blob).hexdigest() == r["source_xml_sha256"], b)
                actions = parse_actions(ET.fromstring(blob).find("bill"))
                for i, a in enumerate(actions):
                    if a.date != r["committee_advanced_date"]:
                        continue
                    for tag, matcher in (("ordered_reported", committee_ordered_reported_match),
                                         ("reported", committee_reported_match),
                                         ("discharged", committee_discharged_match)):
                        if matcher(a):
                            clocks.append(dict(bill_id=b, item=i, date=a.date, time=a.time, role=tag,
                                               code=a.code, source=a.source_name, basis=matcher(a)))
    dump_csv(dest, clocks)


def visits(seq):
    out = {}
    for a in seq:
        if a.scope in ("completion", "deemed"):
            continue
        for e in a.evidence:
            if e in (a.start, a.end) or role(e) in ("motion", "consideration", "decision", "continuation"):
                out[e["i"]] = e
    return sorted(out.values(), key=lambda e: (e["dt"], e["tm"], -e["i"]))


def evaluate(data, dest):
    panel = frame()
    clocks = {}
    for row in rows(data / "committee-clocks.csv"):
        clocks.setdefault(row["bill_id"], []).append(row)
    detail, table = [], []
    for rec in load(data / "house-histories.jsonl.gz"):
        b = rec["bill"]
        r = panel[b]
        if r["committee_advanced"] != "1" or r["floor_considered"] != "1":
            continue
        d, f = r["committee_advanced_date"], r["floor_considered_date"]
        first = "advanced_first" if d < f else "floor_first" if f < d else "same_day"
        q = visits(episodes(rec))
        same_day = [e for e in q if e["dt"] == d]
        subsequent = [e for e in q if e["dt"] > d]
        matching = clocks.get(b, [])
        require(d and f and q and matching, ("Missing stage", b, d, f))
        # One definite earlier advancement suffices. Ties and absent times
        # cannot prove that every advancement came after the last visit.
        t = [{"dt": x["date"], "tm": x["time"]} for x in matching]
        later_timed = [e for e in same_day if any(precedes(a, e) is True for a in t)]
        order_possible = any(precedes(a, e) is None for a in t for e in same_day)
        status = ("later_date" if subsequent else "same_day_later_time" if later_timed
                  else "unknown_order" if order_possible else "no_subsequent_visit")
        attested = (later_timed or subsequent or [{}])[0]
        detail.append(dict(bill_id=b, advance_date=d, first_floor_date=f, original_order=first,
                           clocks="|".join(str(x["item"]) + "@" + (x["time"] or "unknown") for x in matching),
                           access_order=status, later_event_index=attested.get("i", ""),
                           later_event_date=attested.get("dt", ""), later_event_time=attested.get("tm", ""),
                           final_visit_date=q[-1]["dt"]))
    for c in (*YEARS, "development"):
        xs = [r for r in detail if r["bill_id"][:3] == c or (c == "development" and r["bill_id"][:3] in YEARS[:2])]
        for cat in ("advanced_first", "floor_first", "same_day", "all"):
            tally = Counter(r["access_order"] for r in xs if r["original_order"] == cat or cat == "all")
            table.append(dict(cohort=c, original_order=cat, cooccurring_bills=sum(tally.values()),
                              **{k: tally[k] for k in ("later_date", "same_day_later_time",
                                                       "unknown_order", "no_subsequent_visit")}))
    require(len(detail) == len(clocks) == 1776, "Check original co-occurrence denominator")
    dump_csv(dest / "chronology-by-bill.csv", detail)
    dump_csv(dest / "chronology.csv", table)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--collect", type=Path)
    p.add_argument("--data", type=Path, default=DATA)
    p.add_argument("--out", type=Path, default=STUDY / "results")
    args = p.parse_args()
    if args.collect:
        extract(args.collect, args.data / "committee-clocks.csv")
    evaluate(args.data, args.out)
