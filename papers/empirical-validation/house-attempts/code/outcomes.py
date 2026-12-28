"""Construct analysis units from observed episodes. No predictions or simulated outcomes."""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import date
from pathlib import Path

from attempts import precedes
from reconcile import audits, episodes
from sources import DATA, STUDY, YEARS, dump_csv, frame, load, order, require, write_jsonl

FIRST = ("special", "suspension", "other")
ANY = ("special", "suspension", "mixed", "other")
OLD = dict(adopted_special_rule="special", suspension="suspension",
           mixed_special_rule_and_suspension="mixed", other_detected_floor_path="other",
           not_floor_considered="")


def joint(routes):
    special, suspension = ("special" in routes, "suspension" in routes)
    return "mixed" if special and suspension else "special" if special else "suspension" if suspension else "other"


def route(t):
    return t.path if t.path in FIRST else "other"


def predictors(c, party, introduced):
    dt = date.fromisoformat(introduced)
    y = 2019 + (int(c)-116)*2
    require(date(y, 1, 3) <= dt <= date(y+2, 1, 3), (c, dt))
    # Jan 1-3 at the end of a Congress remain in the fourth calendar half.
    half = min(4, 1 + 2*(dt.year-y) + int(dt.month >= 7))
    majority = "R" if c == "118" else "D"
    party_class = ("majority" if party == majority else "minority" if party in ("D", "R")
                   else "missing" if party in ("", "unknown") else "other")
    return f"{party_class}.{half}"


def carriers(data):
    result = {}
    for r in load(data / "resolution-histories.jsonl.gz"):
        if not r["adoption_indices"]:
            continue
        adoption = [e for e in r["events"] if e["i"] in r["adoption_indices"] and e["src"] == "2"]
        if len(adoption) == 1:
            result[r["bill"]] = "suspension" if "suspend the rules" in adoption[0]["text"].lower() else "special"
    return result


def mixed_partition(passage, later, direct):
    if direct != "mixed":
        return "unconfirmed_overlap"
    if any(t.outcome == "failed" for t in passage[:-1]):
        return "failed_passage_with_return"
    if joint({route(t) for t in passage}) != "mixed" and any(
            t.study_phase in ("concur", "concur_amended") for t in later):
        return "subsequent_direct_concurrence"
    return "other_direct_combination"


def unit(b, row, seq, last, cpaths):
    c = row["congress"]
    passage = [t for t in seq if t.is_passage and t.scope != "deemed"]
    deemed = [t for t in seq if t.scope == "deemed"]
    later = [t for t in seq if not t.is_passage and t.scope not in ("deemed", "completion")]
    require((not seq) or passage or deemed, ("later question without bill passage", b))
    direct = {route(t) for t in passage + later}
    extra = {cpaths[c + "-hres-" + n] for t in deemed for n in t.rules}
    old = OLD[row["floor_path"]]
    # A one-case diagnostic, independent of the ledger recoding.
    corrected = "special" if b == "118-hr-4366" else old
    failed = [t for t in passage if t.outcome == "failed"]
    require(not failed or failed == [passage[0]], ("need failure-level expansion", b))
    if failed:
        require(all(precedes(failed[0].end, t.start) is True for t in passage[1:]),
                ("unresolved return order", b))
    passed = any(t.outcome == "passed" for t in passage)
    access = int(bool(passage))
    final = passage[0].outcome if passage else ""
    first = route(passage[0]) if passage else ""
    report = dict(bill_id=b, congress=c, cell=predictors(c, row["sponsor_party"], row["introduced_date"]),
                  old=old, corrected=corrected, access=access, passed=int(passed),
                  access_including_deemed=int(access or bool(deemed)),
                  passed_including_deemed=int(passed or any(t.is_passage for t in deemed)),
                  first=first, first_result=final, any_direct=joint(direct) if direct else "",
                  any_passage=joint({route(t) for t in passage}) if access else "",
                  with_carrier=joint(direct | extra) if direct or extra else "",
                  carrier="|".join(sorted(extra)), passage_rows=len(passage), post_rows=len(later),
                  at_risk=int(bool(failed) and failed[0].date < last) if failed else None,
                  returned=int(len(passage) > 1) if failed else None,
                  first_disposition=("passed" if final == "passed" else "failed" if final == "failed"
                                     else "nonfinal" if access else ""),
                  mixed_partition=mixed_partition(passage, later, joint(direct)) if old == "mixed" else "")
    require(bool(old) == (row["floor_considered"] == "1"), ("historical denominator", b))
    return report


def build(data=DATA):
    panel = frame()
    cpaths = carriers(data)
    records = list(load(data / "house-histories.jsonl.gz"))
    by = {r["bill"]:episodes(r) for r in records}
    require(len(by) == len(records), "Repeated case")
    last = {c:max(t.date for b, seq in by.items() if b.startswith(c+"-") for t in seq
                  if t.is_passage and t.outcome in ("passed", "failed")) for c in YEARS}
    units = [unit(b, panel[b], by.get(b, []), last[b[:3]], cpaths) for b in sorted(panel, key=order)]
    return units, by, last, records


def describe(data, out):
    table, by, last, recs = build(data)
    write_jsonl(out / "bill-outcomes.jsonl.gz", table)
    dump_csv(out / "adjudications.csv", [r for rec in recs for r in audits(rec, by[rec["bill"]])])
    mixed, errors, failed = [], [], []
    stages = []
    for c in YEARS:
        subset = [r for r in table if r["congress"] == c]
        ts = [t for b, seq in by.items() if b.startswith(c+"-") for t in seq]
        p = [t for t in ts if t.is_passage]
        direct = [t for t in ts if t.scope not in ("deemed", "completion")]
        stages.append(dict(congress=c, introduced_bills=len(subset), old_floor_bills=sum(bool(r["old"]) for r in subset),
                           direct_bills=sum(r["access"] for r in subset),
                           deemed_only_bills=sum(r["access_including_deemed"]-r["access"] for r in subset),
                           passed_bills=sum(r["passed"] for r in subset), passage_rows=len(p),
                           passage_individual_decisions=sum(t.scope == "individual" and
                               t.outcome in ("passed", "failed") for t in p),
                           passage_collective_members=sum(t.scope == "collective" for t in p),
                           passage_vacated=sum(t.outcome == "vacated" for t in p),
                           passage_recommitted=sum(t.outcome == "recommitted" for t in p),
                           passage_open=sum(t.outcome == "open" for t in p),
                           direct_post_rows=len(direct)-len(p),
                           completion_rows=sum(t.scope == "completion" for t in ts),
                           deemed_rows=sum(t.scope == "deemed" for t in ts), all_rows=len(ts),
                           failed_votes=sum(r["returned"] is not None for r in subset),
                           last_passage_business=last[c], at_risk=sum(r["at_risk"] or 0 for r in subset),
                           returns_at_risk=sum(r["returned"] or 0 for r in subset if r["at_risk"]),
                           same_day_only_returns=sum(1 for r in subset if r["returned"] and
                               not r["at_risk"])))
        for r in subset:
            b = r["bill_id"]
            if r["returned"] is not None:
                seq = [t for t in by[b] if t.is_passage]
                failed.append(dict(bill_id=b, failure_key=seq[0].key, date=seq[0].date, route=r["first"],
                                   last_business=last[c], at_risk=r["at_risk"], returned=r["returned"],
                                   next_key=seq[1].key if r["returned"] else "",
                                   next_day=seq[1].start["dt"] if r["returned"] else "",
                                   passed=r["passed"]))
            if r["old"] == "mixed":
                mixed.append(r)
            if r["old"] != r["any_direct"]:
                errors.append(r)
    dump_csv(out / "transitions.csv", stages)
    dump_csv(out / "old-mixed.csv", mixed)
    dump_csv(out / "reclassified.csv", errors)
    dump_csv(out / "failures.csv", failed)
    print("Mixed development labels", Counter(r["mixed_partition"] for r in mixed if r["congress"] != "118"))
    print("Introduction, access, passage, failures at risk, returns",
          [tuple(t[k] for k in ("introduced_bills", "direct_bills", "passed_bills", "at_risk", "returns_at_risk"))
           for t in stages])


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--data", type=Path, default=DATA)
    p.add_argument("--out", type=Path, default=STUDY / "results")
    args = p.parse_args()
    describe(args.data, args.out)
