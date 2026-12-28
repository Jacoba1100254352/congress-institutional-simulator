"""Reconstruct bill endpoints from the published rows and report what uncertain links can change."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from pathlib import Path

from corrected import CORRECTED, ORIGINAL
from inventory import COVERAGE
from renewals import DAYS
from sources import DATA, YEARS, dump_csv, load, require, rows


def any_route(entries):
    types = {r["path"] for r in entries} & {"suspension", "special"}
    if not entries:
        return ""
    return "mixed" if len(types) == 2 else next(iter(types), "other")


def ordered(x, y):
    if x["next_passage_key"] != y["key"] or x["end_day"] > y["start_day"]:
        return False
    if x["end_day"] < y["start_day"]:
        return True
    if x["later_passage_basis"] == "explicit_withdrawal_and_renewal":
        return x["outcome"] == "withdrawn" and x["bill_id"] in DAYS and y["start_basis"] == "printed_renewal"
    if x["outcome"] == "vacated" and y["scope"] == "collective":
        if not (x["end_time"] and y["end_time"] and y["rule_clauses"] and
                y["authority_scope"] == "vacatur_and_grouping" and y["start_precision"] == "effect_only"):
            return False
        if x["later_passage_basis"] == "authority":
            return x["end_time"] == y["end_time"] and "clock_tie" in y["notes"]
        return x["later_passage_basis"] == "clock" and x["end_time"] < y["end_time"]
    return bool(x["end_time"] and y["start_time"] and x["end_time"] < y["start_time"])


def audit(base, out):
    seq = defaultdict(list)
    old = {i["bill_id"]: i for i in load(base/"bill-outcomes.jsonl.gz")}
    current = {i["bill_id"]: i for i in load(out/"bill-outcomes.jsonl.gz")}
    require(len(current) == 29335 and current.keys() == old.keys(), "Introductions")
    require({b for b in current if old[b] != current[b]} == set(DAYS), "Unexpected revisions")
    questions = rows(out/"ledger.csv")
    votes = {r["year"]+"-"+r["roll"].zfill(3):r for r in rows(DATA/"clerk-index.csv")}
    direct_rolls, collective = set(), set()
    for x in questions:
        b, key = x["bill_id"], x["key"]
        require(b in current and x["start_day"] and x["chamber"] == "House", key)
        require(x["subject"] and x["outcome_source"] and x["amendment_opportunity"], key)
        if x["path"] == "suspension":
            require(x["threshold"] == "two_thirds" and x["named_motion_source"], key)
        if x["bill_roll"]:
            require(x["bill_roll"] not in direct_rolls, key)
            direct_rolls.add(x["bill_roll"])
            v = votes[x["bill_roll"]]
            for n in ("yes", "no", "present"):
                require(v[n] == x["direct_"+n], key)
            yes, no = int(v["yes"]), int(v["no"])
            passed = (yes >= 2*no) if x["threshold"] == "two_thirds" else (yes > no)
            require(passed == (x["outcome"] == "passed") and v["subject"] == b and x["subject"] == b, key)
        else:
            require(not any(x["direct_"+n] for n in ("yes", "no", "present")), key)
        if x["collective_roll"]:
            collective.add(x["collective_roll"])
        seq[b].append(x)
    require(len(seq) == 2177 and len(questions) == 2448 and len(direct_rolls) == 953 and
            len(collective) == 17 and not direct_rolls & collective, "Roll accounting")
    for b, r in current.items():
        q = seq.get(b, [])
        direct = [i for i in q if i["scope"] not in ("completion", "deemed")]
        p = [i for i in direct if i["phase"] == "passage"]
        failures = [i for i in p if i["outcome"] == "failed"]
        require(len(p) == r["passage_rows"] and len(direct)-len(p) == r["post_rows"], b)
        require(int(bool(p)) == r["access"] and int(any(i["outcome"] == "passed" for i in p)) == r["passed"], b)
        require(r["first"] == any_route(p[:1]) and r["any_passage"] == any_route(p) and
                r["any_direct"] == any_route(direct), b)
        require(all(x["next_display_key"] == y["key"] for x, y in zip(q, q[1:])), b)
        require(all(ordered(x, y) for x, y in zip(p, p[1:])), b)
        if failures:
            require(failures == p[:1] and int(len(p) > 1) == r["returned"] and r["at_risk"] == 1, b)
            if r["returned"]:
                require(p[0]["end_day"] < p[1]["start_day"] and p[1]["path"] == "special", b)
        else:
            require(r["returned"] is None and r["at_risk"] is None, b)
    require(Counter(r["mixed_partition"] for r in current.values() if r["old"] == "mixed" and
                    r["congress"] != "118") == {"unconfirmed_overlap":27, "failed_passage_with_return":6,
                                                 "subsequent_direct_concurrence":5}, "Pilot partition")
    return current, seq


def coverage(base, current, seq):
    leads = list(load(COVERAGE/"lead-index.jsonl.gz"))
    outside = rows(COVERAGE/"outside-windows.csv")
    require(len(leads) == 7320 and len({(m["package"], m["offset"]) for m in leads}) == len(leads),
            "Reverse lead keys")
    keys = {(r["package"], int(r["offset"])): r for r in outside}
    require(len(keys) == 576 and {k for k in keys} ==
            {(r["package"], r["offset"]) for r in leads if not r["links"]}, "Outside coverage")
    require({m["bill_id"] for m in leads} <= current.keys(), "Candidate frame")
    negative = {r["bill_id"] for r in rows(base/"negative-checks.csv")}
    require(len(negative) == 12 and not negative.intersection(m["bill_id"] for m in leads), "Negative readback")
    signals = rows(COVERAGE/"phrase-index.csv")
    starts = [s["linked_key"] for s in signals if s["classification"] in ("individual", "withdrawn")]
    expected = [x["key"] for q in seq.values() for x in q if x["scope"] == "individual"
                and x["path"] == "suspension"]
    require(Counter(starts) == Counter(expected), "Opening coverage")
    roll = [s["linked_key"] for s in signals if s["classification"] == "collective"]
    groups = {x["collective_roll"] for q in seq.values() for x in q if x["scope"] == "collective"}
    require(Counter(roll) == Counter(groups), "Group coverage")
    cal = {r["bill_id"]:r for r in rows(DATA/"calendar-entries.csv") if "-hr-" in r["bill_id"]}
    union = {k for k, r in cal.items() if "1" in (r["suspended"], r["considered"], r["passage_signal"])}
    require(union == {b for b, x in current.items() if x["old"]} == set(seq)-{"117-hr-978"}, "Calendar union")
    require({b for b, r in cal.items() if r["suspended"] == "1"} ==
            {b for b, x in current.items() if x["any_direct"] in ("suspension", "mixed") and
             b != "117-hr-978"}, "Calendar suspension")
    print(len(leads), "leads,", len(starts), "individual suspensions,", len(groups), "collective motions")


def bounds(base, out, current, seq):
    chronology = rows(out/"chronology-by-bill.csv")
    amendments = rows(base/"amendment-links.csv")
    unsolved = {r["bill_id"] for r in rows(COVERAGE/"outside-windows.csv") if
                r["classification"] == "no_reply_before_next_speech"}
    require(unsolved == {"117-hr-18"} and not unsolved.intersection(seq), "Unanswered request")
    for c in (*YEARS, "development", "all"):
        def keep(b):
            return c == "all" or c == b[:3] or (c == "development" and b[:3] in YEARS[:2])
        obs = [x for b, x in current.items() if keep(b)]
        eligible = [x for x in obs if x["access"]]
        unknown = sum(keep(b) for b in unsolved)
        last = [x for x in chronology if keep(x["bill_id"])]
        hamdt = [x for x in amendments if keep(x["bill_id"])]
        opened = [x for x in eligible if x["first_result"] == "open"]
        fail = [x for x in obs if x["at_risk"]]
        n = sum(x["returned"] for x in fail)
        def make(target, assumption, count, denominator, lo, hi):
            return dict(cohort=c, target=target, assumption=assumption, numerator=count,
                        denominator=denominator, observed=count/denominator, minimum=lo, maximum=hi)
        def fixed(target, assumption, count, denominator, missing):
            return make(target, assumption, count, denominator, count/denominator, (count+missing)/denominator)
        for target, key, d in (("committee_to_visit", "access_order", last),
                               ("amendment_date_window", "basis", hamdt)):
            classes = Counter(x[key] for x in d)
            if target == "committee_to_visit":
                count = classes["later_date"]+classes["same_day_later_time"]
                yield fixed(target, "same_day_unknown_order", count, len(d), classes["unknown_order"])
            else:
                count = classes["one_date_window"]
                yield fixed(target, "allow_all_unmatched_dates", count, len(d), len(d)-count)
        yield fixed("access", "admit_unanswered_consent_request", len(eligible), len(obs), unknown)
        # These extreme stress tests deliberately change observed definitions.
        # No open motion is an observed lost vote or a passage.
        yield fixed("passed", "treat_all_open_as_passed", sum(r["passed"] for r in obs), len(obs), len(opened))
        yield make("return", "if_all_open_had_failed_and_remained_at_risk", n, len(fail),
                   n/(len(fail)+len(opened)), (n+len(opened))/(len(fail)+len(opened)))
        for name in ("first", "any_direct"):
            for category in ["suspension", "special", "other"] + (["mixed"] if name == "any_direct" else []):
                hits = sum(x[name] == category for x in eligible)
                size = len(eligible)
                yield make(name+"_"+category, "one_unanswered_request_assign_any_category", hits, size,
                           hits/(size+unknown), (hits+unknown)/(size+unknown))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", type=Path, default=ORIGINAL)
    parser.add_argument("--out", type=Path, default=CORRECTED)
    args = parser.parse_args()
    data, questions = audit(args.base, args.out)
    coverage(args.base, data, questions)
    dump_csv(args.out/"bounds.csv", list(bounds(args.base, args.out, data, questions)))
