"""Apply the dated Record extension to a separate copy and reuse the pre-score estimators."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from pathlib import Path

import check_errors
from forecast import REPORT, score
from inventory import COVERAGE
from renewals import ALONE, DAYS, END_DAY
from sources import DATA, STUDY, YEARS, dump_csv, frame, load, order, require, rows, write_jsonl

ORIGINAL = STUDY/"results"
CORRECTED = STUDY/"corrected"


def additional(template, item, member_hash, next_key):
    b = item["bill_id"]
    alone = b == ALONE
    row = dict.fromkeys(template, "")
    row.update(bill_id=b, chamber="House", key=b+"@record", sample="census", display="1", phase="passage",
               scope="individual", path="suspension", outcome="withdrawn", mode="none", subject=b,
               threshold="two_thirds", as_amended_wording=str(int(alone)),
               amendment_opportunity="no_separate_floor_amendment", text_basis="normalized_record_body",
               text_page=item["first_page"], compared_text_url=item["first_url"]+"#page="+item["first_body_pdf"],
               normalized_text_sha256=item["first_normalized_sha256"],
               hamdt_latest_in_window="0", hamdt_last_agreed="0", start_basis="printed_motion",
               start_day=item["start_day"], start_precision="day", end_index="0" if alone else "",
               end_day=item["withdrawal_day"], end_time="17:55:12" if alone else "",
               end_precision="second" if alone else "day", last_evidence_day=item["withdrawal_day"],
               first_record="CREC-"+item["start_day"], decision_record="CREC-"+item["withdrawal_day"],
               next_display_key=next_key, next_passage_key=next_key,
               later_passage_basis="" if alone else "explicit_withdrawal_and_renewal",
               notes=("voice_opinion_challenged_ordered_vote_vacated_by_consent" if alone else
                      "motion_withdrawn_before_question_order_explicit_in_record"),
               billstatus=f"https://www.govinfo.gov/bulkdata/BILLSTATUS/{b[:3]}/hr/BILLSTATUS-{b.replace('-', '')}.xml",
               xml_sha256=member_hash)
    return row


def renewal(original, change):
    require(original["outcome"] == "passed" and original["mode"] == "voice" and
            original["publication"] == change["eh_version"], original["key"])
    # The one printed BillStatus opening does not date both Record motions.
    # The original opening time and index remain visible in results/ledger.csv.
    return dict(original, display="2", start_basis="printed_renewal", start_time="", start_index="",
                motion_indices="", start_precision="day", text_basis="normalized_record_body",
                normalized_text_sha256=change["next_normalized_sha256"], text_page=change["next_page"],
                compared_text_url=change["first_url"]+"#page="+change["next_body_pdf"],
                notes="sole_BillStatus_opening_clock_unassigned_between_two_motions")


def ledger(base):
    old = rows(base/"ledger.csv")
    changes = {r["bill_id"]: r for r in rows(COVERAGE/"withdrawals.csv")}
    members = {r["bill"]: r["xml"] for r in load(DATA/"house-histories.jsonl.gz") if r["bill"] in changes}
    require(members.keys() == changes.keys() == DAYS.keys(), "Withdrawal sources")
    clocks = rows(COVERAGE/"withdrawal-clock.csv")
    require(clocks[0]["time"] == "17:55:12" and clocks[0]["item"] == "0", ALONE)
    expanded = []
    for r in old:
        b = r["bill_id"]
        if b in changes:
            require(b != ALONE and r["display"] == "1" and not r["next_display_key"], b)
            expanded.append(additional(r, changes[b], members[b], r["key"]))
            r = renewal(r, changes[b])
        expanded.append(r)
    expanded.append(additional(old[0], changes[ALONE], members[ALONE], ""))
    expanded.sort(key=lambda r: (*order(r["bill_id"]), int(r["display"])))
    roll = {r["vote_id"]: r for r in rows(base/"roll-crosswalk.csv")}
    voice = {r["key"]: r for r in rows(DATA/"unrecorded-checks.csv")}
    rules = {r["rule_id"]: r["source"] for r in rows(DATA/"resolution-files.csv")}
    movements = {r["linked_key"]: r["source"] for r in rows(COVERAGE/"phrase-index.csv") if r["linked_key"]}
    collective = {r["record_day"][:4]+"-"+r["roll"]: r["source"] for r in rows(DATA/"collective-rolls.csv")}
    for r in expanded:
        b, k, scope = r["bill_id"], r["key"], r["scope"]
        v = roll[r["bill_roll"]] if r["bill_roll"] else {}
        if v:
            require(v["group"] == "direct" and v["actual_subject"] == b, k)
        motion = {"passage": "pass", "concur": "concur", "concur_amended": "concur_with_amendment",
                  "conference": "adopt_conference_report"}[r["phase"]]
        if r["path"] == "suspension":
            motion = "suspend_and_"+motion
        if scope != "individual":
            motion = scope+"_"+motion
        origin = movements.get(k, movements.get(r["collective_roll"], ""))
        rr = "|".join(rules[q] for q in r["rule_ids"].split("|") if q)
        if v:
            disposition = v["source"]
        elif k in voice:
            disposition = voice[k]["result"]
        elif scope == "collective":
            disposition = collective[r["collective_roll"]]
        elif r["outcome"] == "withdrawn":
            disposition = changes[b]["withdrawal_url"]+"#page="+changes[b]["withdrawal_pdf"]
        elif r["recommit_roll"]:
            disposition = roll[r["recommit_roll"]]["source"]
        elif scope == "deemed" or r["outcome"] == "vacated":
            disposition = rr or r["billstatus"]
        else:
            disposition = r["billstatus"]
        yield dict(**r, motion=motion, direct_yes=v.get("yes", ""), direct_no=v.get("no", ""),
                   direct_present=v.get("present", ""), named_motion_source=origin,
                   authority_source=rr, outcome_source=disposition)


def units(base, entries):
    by = defaultdict(list)
    for e in entries:
        if e["phase"] == "passage":
            by[e["bill_id"]].append(e)
    for r in load(base/"bill-outcomes.jsonl.gz"):
        b = r["bill_id"]
        if b in DAYS:
            require(r["passage_rows"] == int(b != ALONE) and r["returned"] is None and
                    r["first"] == ("suspension" if b != ALONE else ""), b)
            r.update(access=1, access_including_deemed=1, first="suspension", first_result="withdrawn",
                     first_disposition="nonfinal", any_direct="suspension", any_passage="suspension",
                     with_carrier="suspension", passage_rows=r["passage_rows"]+1)
        q = by[b]
        require(len(q) == r["passage_rows"] and bool(q) == bool(r["access"]) and
                any(x["outcome"] == "passed" for x in q) == bool(r["passed"]), b)
        require(not q or q[0]["outcome"] == r["first_result"], b)
        yield r


def transitions(base, entries, table):
    for r in rows(base/"transitions.csv"):
        c = r["congress"]
        p = [t for t in entries if t["bill_id"][:3] == c and t["phase"] == "passage"]
        us = [t for t in table if t["congress"] == c]
        n = sum(t["outcome"] == "withdrawn" for t in p)
        r.update(direct_bills=sum(x["access"] for x in us), passage_rows=len(p), passage_withdrawn=n,
                 all_rows=sum(t["bill_id"][:3] == c for t in entries),
                 nonfinal_first=sum(t["first_disposition"] == "nonfinal" for t in us),
                 passed_after_nonfinal=sum(t["passed"] for t in us if t["first_disposition"] == "nonfinal"),
                 renewed_after_withdrawal=sum(bool(t["next_passage_key"]) for t in p if t["outcome"] == "withdrawn"))
        require(len(p) == sum(int(r["passage_"+f]) for f in ("individual_decisions", "collective_members",
                                                             "vacated", "recommitted", "open", "withdrawn")), c)
        yield r


def chronology(base, out):
    detail = rows(base/"chronology-by-bill.csv")
    stamp = rows(COVERAGE/"withdrawal-clock.csv")[1]
    require(stamp["date"] == frame()[ALONE]["committee_advanced_date"] < DAYS[ALONE], "Committee order")
    for row in detail:
        if row["bill_id"] in DAYS:
            require(row["advance_date"] < row["first_floor_date"] and row["access_order"] == "later_date", row)
            row.update(later_event_index="Record", later_event_time="")
    detail.append(dict(bill_id=ALONE, advance_date=stamp["date"], first_floor_date=DAYS[ALONE],
                       original_order="added_from_record", clocks="1@unknown", access_order="later_date",
                       later_event_index="Record", later_event_date=DAYS[ALONE], later_event_time="",
                       final_visit_date=END_DAY))
    detail.sort(key=lambda r: order(r["bill_id"]))
    summaries = []
    for c in (*YEARS, "development"):
        xs = [r for r in detail if r["bill_id"][:3] == c or
              (c == "development" and r["bill_id"][:3] in YEARS[:2])]
        for cat in ("advanced_first", "floor_first", "same_day", "added_from_record", "all"):
            tally = Counter(r["access_order"] for r in xs if r["original_order"] == cat or cat == "all")
            summaries.append(dict(cohort=c, original_order=cat, cooccurring_bills=sum(tally.values()),
                                  **{n:tally[n] for n in ("later_date", "same_day_later_time", "unknown_order",
                                                         "no_subsequent_visit")}))
    dump_csv(out/"chronology-by-bill.csv", detail)
    dump_csv(out/"chronology.csv", summaries)


def changed_errors(base, out):
    old = rows(base/"aggregate-errors.csv")
    for prior, row in zip(old, rows(out/"aggregate-errors.csv"), strict=True):
        identity = {k: row[k] for k in ("target", "outcome", "comparator", "weighting")}
        require(all(prior[k] == v for k, v in identity.items()), identity)
        if row["outcome"] in ("old", "corrected", "return", "return_all"):
            require(row == prior, identity)
        if row != prior:
            yield dict(**identity, old_n=prior["denominator"], new_n=row["denominator"],
                       old_error=prior["error"], new_error=row["error"],
                       difference=float(row["error"])-float(prior["error"]) if row["error"] else "")


def run(base, out):
    require(out.resolve() != base.resolve(), "Write a separate correction")
    entries = list(ledger(base))
    table = list(units(base, entries))
    require(len(entries) == len(set(t["key"] for t in entries)) == 2448, "Duplicate motion")
    dump_csv(out/"ledger.csv", entries)
    write_jsonl(out/"bill-outcomes.jsonl.gz", table)
    dump_csv(out/"transitions.csv", list(transitions(base, entries, table)))
    dump_csv(out/"reclassified.csv", [r for r in table if r["old"] != r["any_direct"]])
    chronology(base, out)
    score(table, REPORT, out)
    check_errors.validate(out)
    dump_csv(out/"changed-errors.csv", list(changed_errors(base, out)))


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--base", type=Path, default=ORIGINAL)
    cli.add_argument("--out", type=Path, default=CORRECTED)
    opt = cli.parse_args()
    run(opt.base, opt.out)
