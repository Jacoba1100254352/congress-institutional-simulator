"""Audit the sample and two retained checks against the stable inputs and regenerated links."""
from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path

from reading import by
from sources import DATA, RAW, STUDY, cohort, frame, load, require, rows


def census(data, panel):
    records = by(load(data/"house-histories.jsonl.gz"), "bill")
    require(len(records) == 2250 and sum(len(r["events"]) for r in records.values()) == 25101,
            "Candidate frame")
    require(sum(int(r["actions_count"]) for r in panel.values()) == 166060, "Action count")
    require({b for b, p in panel.items() if p["floor_considered"] == "1"} <= records.keys(), "Missing positive")
    for b, r in records.items():
        p = panel[b]
        require((r["xml"], r["history"], r["count"]) ==
                (p["source_xml_sha256"], p["actions_sha256"], int(p["actions_count"])), b)
        idx = [a["i"] for a in r["events"]]
        require(idx == sorted(set(idx)) and all(0 <= i < r["count"] for i in idx), b)
    print("Frame", len(panel), "candidates", len(records), "all retained hashes match")


def selected(data, group, ledger, clerk):
    eligible = {k for k, x in group.items() if x != "negative_holdback"}
    histories = by(load(data/"review-histories.jsonl.gz"), "bill")
    require(histories.keys() == eligible, "Review census")
    mixed = rows(data/"mixed-sources.csv")
    pilot = rows(data/"pilot-sources.csv")
    keys = rows(data/"review-keys.csv")
    require(len(pilot) == 29 and len(mixed) == len(keys) == 63, "Review row counts")
    require(pilot == [r for r in mixed if group[r["bill_id"]] != "mixed_extra"], "Pilot membership")
    require({r["bill_id"] for r in mixed} == eligible, "Expansion")
    grant = by(rows(data/"survey-checks.csv"), "grant_id")
    rules = by(rows(data/"resolution-files.csv"), "rule_id")
    books = by(rows(data/"record-days.csv"), "url")
    matched = set()
    for r, k in zip(mixed, keys, strict=True):
        b = r["bill_id"]
        require(r["sample"] == group[b] and all(k[f] == r[f] for f in k), b)
        if r["phase"] == "none":
            require(not any(v["bill_id"] == b for v in ledger), b)
            continue
        options = [v for v in ledger if v["bill_id"] == b and v["phase"] == r["phase"].removeprefix("deemed_")
                   and v["end_day"] == r["decision_date"] and v["outcome"] == r["outcome"]]
        require(len(options) == 1, b)
        v, = options
        require(v["key"] not in matched, b)
        matched.add(v["key"])
        if r["roll"] == "voice":
            require(v["mode"] == "voice" and not v["bill_roll"], b)
        else:
            key = r["decision_date"][:4]+"-"+r["roll"].zfill(3)
            require(key == (v["authority_votes"] if v["scope"] == "deemed" else v["bill_roll"]), b)
            vote = clerk[key]
            require(vote["subject"] == r["vote_subject"] == v["subject"], b)
            for f in ("sha256", "question", "vote_type", "source", "yes", "no", "present"):
                require(vote[f] == r["clerk_"+f], (b, f))
        if r["rule_id"]:
            order = rules[r["rule_id"]]
            require(r["rule_id"] in v["rule_ids"].split("|") and r["rule_sha256"] == order["file_sha256"]
                    and r["rule_xml_sha256"] == order["xml_sha256"], b)
        if r["grant_id"]:
            g = grant[r["grant_id"]]
            require((r["survey_sha256"], r["survey_document"]) ==
                    (g["survey_source_sha256"], g["survey_source_url"]), b)
        for c in ("", "order_"):
            url = r[c+"record_url"].split("#")[0]
            if url:
                require(books[url]["sha256"] == r[c+"record_sha256"], b)
    require(matched == {r["key"] for r in ledger if r["bill_id"] in eligible}, "Unexpected sample questions")
    print("Pilot 20, mixed expansion 26, known fixtures 2, matched", len(matched), "questions or effects")


def receipts(data, original, base, panel, group, ledger, clerk):
    index = by(rows(original/"index-comparison.csv"), "congress")
    crosswalk = rows(base/"roll-crosswalk.csv")
    require(sum(int(x["rows"]) for x in index.values()) == 3183 and len(clerk) == 3193, "Index totals")
    counts = Counter((str(116+(int(v["vote_id"][:4])-2019)//2), v["group"]) for v in crosswalk)
    for c, ref in index.items():
        require(ref["totals_match"] == "1" and all(counts[c, label] == int(ref[label])
                for label in ("direct", "collective", "authority", "recommit")), c)
    grants = {r["covered_measure_id"] for r in rows(RAW/"house_special_rule_grants.csv")}
    mentioned = {r["bill_id"] for r in rows(data/"resolution-links.csv")}
    pilot = by(rows(data/"pilot-negative-check.csv"), "bill_id")
    original_ids = {k for k, v in group.items() if v == "original20" and panel[k]["floor_considered"] == "0"}
    checks = by(rows(original/"negative-checks.csv"), "bill_id")
    require(len(pilot) == 4 and pilot.keys() == original_ids and len(checks) == 12 and
            checks.keys() == original_ids | {k for k,v in group.items() if v == "negative_holdback"}, "Negatives")
    absent = {r["bill_id"] for r in ledger} | grants | mentioned | {v["subject"] for v in clerk.values()}
    require(not absent.intersection(checks), "Negative has a lead")
    for b, r in checks.items():
        c = b[:3]
        compare = index[c]
        if b in pilot:
            require(all(r[k] == v for k, v in pilot[b].items()), b)
        require((group[b], panel[b]["actions_count"], panel[b]["source_xml_sha256"]) ==
                (r["sample"], r["actions"], r["bill_xml_sha256"]), b)
        require(r["clerk_matches"] == r["survey_grants"] == r["voteview_matches"] ==
                r["action_candidates"] == "0" and not r["referenced_by"], b)
        require(int(r["clerk_rows"]) == sum((int(v["year"])-2019)//2+116 == int(c)
                                            for v in clerk.values()), b)
        require((r["voteview_sha256"], r["voteview_rows"]) == (compare["sha256"], compare["rows"]), b)
    print("Reconciled 12 negatives and three external-index receipts with panel, links, grants and Clerk")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--base", type=Path, default=STUDY/"results")
    p.add_argument("--out", type=Path, default=STUDY/"corrected")
    args = p.parse_args()
    panel = frame()
    group = cohort(panel)
    ledger = rows(args.out/"reading.csv")
    clerk = {r["year"]+"-"+r["roll"].zfill(3): r for r in rows(DATA/"clerk-index.csv")}
    census(DATA, panel)
    selected(DATA, group, ledger, clerk)
    receipts(DATA, STUDY/"results", args.base, panel, group, ledger, clerk)
