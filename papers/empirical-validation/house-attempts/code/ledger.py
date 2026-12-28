"""A source-addressable question ledger and separate, conservative amendment links."""
from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path
import re

from attempts import precedes, role
from reconcile import episodes, gov_roll
from record_evidence import pkg
from rolls import tag, vote_tag
from sources import DATA, STUDY, cohort, dump_csv, frame, load, require, rows

PRINT = re.compile(r"Rules Committee Print\s+(\d{3}-\d+)", re.I)
REPORT = re.compile(r"H\.\s*Rept\.\s*(\d{3}-\d+)", re.I)
PARTS = {
    "116-hr-550@9.4": ("4(a)", "116-48"), "116-hr-550@8.2": ("4(b)", "116-49"),
    "116-hr-2486@13.4": ("4(a)", "116-52"), "116-hr-2486@8.2": ("4(b)", "116-53"),
}
CARRIED = {f"118-hr-{n}" for n in (8034, 8035, 8036, 8038)}


def join(values):
    return "|".join(dict.fromkeys(str(x) for x in values if x not in (None, "")))


def end_day(t):
    return t.end["dt"] if t.end else max(e["dt"] for e in t.evidence)


def precision(e):
    if not e:
        return ""
    return {0:"day", 1:"minute", 2:"second"}[e["tm"].count(":")]


def hamdt_links(rec, seq):
    """A dated last action is neither an offer date nor necessarily an independent member amendment."""
    for n, day, tm, text in rec["amendments"]:
        possible = [t for t in seq if t.is_passage and t.start["dt"] <= day <= end_day(t)] if day else []
        code = ("missing_date" if not day else "outside_dates" if not possible else
                "multiple_windows" if len(possible)>1 else "one_date_window")
        if len(possible) == 1:
            t = possible[0]
            event = dict(dt=day, tm=tm)
            if precedes(event, t.start) is True or t.end and precedes(t.end, event) is True:
                code = "outside_clocks"
        result = ("failed" if re.search(r"\bfailed\b|not agreed to|rejected", text, re.I) else
                  "agreed" if re.search(r"\bagreed to\b|\badopted\b", text, re.I) else "other_or_missing")
        yield dict(bill_id=rec["bill"], hamdt_id=rec["bill"][:3]+"-hamdt-"+n, last_day=day, last_time=tm,
                   candidate_keys=join(t.key for t in possible), basis=code, last_result=result, latest_action=text)


def text_link(t, rec, authority, retry):
    """Distinguish an output publication from a verified motion text."""
    def version(name, asof=False):
        choices = sorted((v for v in rec["versions"] if v[1] in name and
                          (not asof or v[0] <= t.date)), reverse=True)
        if not choices:
            return "", ""
        day, kind, ids = choices[0]
        return day, join(ids) or "unlinked:"+kind

    text_day, text_id, senate_day, senate = "", "", "", ""
    if t.is_passage and t.outcome == "passed":
        text_day, text_id = version({"Engrossed in House", "Considered and Passed House"})
        if t.bill in CARRIED:
            text_id = "included_in:BILLS-118hr815eah"
            text_day = "2024-04-20"
        require(text_id, (t.key, "Missing publication ID or status"))
    elif t.study_phase.startswith("concur"):
        senate_day, senate = version({"Engrossed Amendment Senate"}, True)
        if t.study_phase == "concur_amended":
            text_day, text_id = version({"Engrossed Amendment House"})
            require(text_day == t.date and text_id, ("Ambiguous output text", t.key))
    source = " ".join(x["text"] for x in (t.start, t.end) if x)
    prints = [n for a in authority for n in PRINT.findall(a["operative_excerpt"])]
    if t.key in PARTS:
        letter, n = PARTS[t.key]
        require("section " + letter in t.end["text"], t.key)
        prints = [n]
    if t.is_passage and t.bill in retry:
        ref = retry[t.bill]
        which = "first" if t.outcome == "failed" else "second"
        require(t.outcome in ("passed", "failed") and int(ref.get(which+"_roll") or ref[which+"_vote_roll"]) ==
                gov_roll(t.end)[1], ("Retry ID", t.key))
        text_state, page, url, text_hash = ("normalized_record_body", ref[which+"_page"],
                                            ref[which+"_url"], ref[which+"_normalized_sha256"])
    else:
        text_state = ("carrier_output" if text_id.startswith("included_in:") else
                      "version_without_package" if text_id.startswith("unlinked:") else
                      "output_package_only" if text_id else "senate_version_only" if senate else
                      "conference_report" if REPORT.search(source) else "motion_body_unverified")
        page, url, text_hash = "", "", ""
    return dict(text_basis=text_state, publication=text_id, publication_date=text_day, incoming_senate=senate,
                senate_date=senate_day, rule_print_mentions=join(prints), report_mentions=join(REPORT.findall(source)),
                text_page=page, compared_text_url=url, normalized_text_sha256=text_hash)


def rule_data(t, rec, authorities, files, grants):
    keys = [t.bill[:3]+"-hres-"+n for n in t.rules]
    auth = [authorities[(t.bill, k)] for k in keys]
    rules = [files[k] for k in keys]
    clauses = [a["clause"] for a in auth]
    if t.key in PARTS:
        clauses = ["2+3+"+PARTS[t.key][0]+"+5"]
    prior = ""
    if t.path == "prior_order":
        ev, = [e for e in rec["events"] if e["src"] == "2" and e["text"].startswith("ORDER OF PROCEDURE")]
        prior = f'{ev["i"]}@{ev["dt"]}'
    if t.scope == "deemed":
        rights = "no_separate_bill_question"
    elif t.scope == "completion":
        rights = "implementation_of_division"
    elif t.path == "suspension":
        rights = "no_separate_floor_amendment"
    elif t.path == "special" and t.is_passage:
        rights = join(grants[t.bill, k] for k in keys)
        require(rights, ("Check rights", t.key))
    elif t.path == "special":
        rights = "specified_motion"
    elif prior:
        rights = "specified_by_consent_order"
    else:
        rights = "consent_terms_only"
    return auth, dict(rule_ids=join(keys), rule_clauses="|".join(clauses),
                      authority_scope=("vacatur_and_grouping" if t.outcome == "vacated" or t.scope == "collective"
                                       else "conditional_deeming" if "effect_conditional_on_four_other_dispositions" in t.notes
                                       else "deeming" if t.scope == "deemed" else "direct" if keys else ""),
                      adoption_keys="|".join(r["rule_id"]+"@"+r["adoption_index"] for r in rules),
                      adoption_days="|".join(r["adoption_date"] for r in rules),
                      authority_votes="|".join(r["adoption_roll"] or "unrecorded" for r in rules),
                      prior_order_index_date=prior, amendment_opportunity=rights,
                      automatic_text_signal=max([int(x["automatic_text_signal"]) for x in auth], default=""))


def motion_info(t, collective):
    recorded = t.vote_mode == "recorded"
    subject = t.bill
    if t.scope == "collective":
        subject = "multiple_measures"
    elif t.scope == "deemed":
        subject = t.bill[:3]+"-hres-"+t.rules[0]
    if t.scope in ("deemed", "completion"):
        threshold = "no_separate_vote"
    elif t.path == "suspension":
        threshold = "two_thirds"
    elif t.vote_mode == "consent":
        threshold = "without_objection"
    else:
        threshold = "majority"
    moves = [e for e in t.evidence if role(e) == "motion"]
    if t.scope in ("deemed", "completion", "collective"):
        moves = []
    return dict(subject=subject, threshold=threshold,
                motion_indices=join(e["i"] for e in moves),
                bill_roll=vote_tag(t.end) if recorded else "",
                collective_roll=collective[t.bill] if t.scope == "collective" else "",
                recommit_roll=vote_tag(t.end) if t.outcome == "recommitted" else "",
                division_text=t.end["text"] if t.scope == "division" else "",
                as_amended_wording=int(any("as amended" in e["text"].lower() for e in moves+[t.start]+([t.end] if t.end else []))))


def make(data, out):
    panel = frame()
    sample = cohort(panel)
    files = {r["rule_id"]:r for r in rows(data / "resolution-files.csv")}
    authorities = {(r["bill_id"], r["rule_id"]):r for r in rows(data / "verified-authorities.csv")}
    grants = {(r["bill_id"], r["rule_id"]):r["observed_rights"] for r in rows(out / "grant-audit.csv")}
    retry = {r["bill_id"]:r for r in rows(data / "retry-text.csv")+rows(data / "additional-retry.csv")}
    collective = {b:tag((int(g["record_day"][:4]), int(g["roll"])))
                  for g in rows(data / "collective-rolls.csv") for b in g["focal_measures"].split("|")}
    require(len(collective) == 174 and len(retry) == 8, "Source coverage")
    ledger, amendments = [], []
    for r in load(data / "house-histories.jsonl.gz"):
        b = r["bill"]
        seq = episodes(r)
        links = list(hamdt_links(r, seq))
        amendments.extend(links)
        for i, t in enumerate(seq):
            first, last = t.start, t.end or {}
            a, authority = rule_data(t, r, authorities, files, grants)
            after = [u for u in seq[i+1:] if u.is_passage and t.is_passage]
            nxt = seq[i+1] if i+1 < len(seq) else None
            tie = "end_reference" if t.scope in ("deemed", "completion", "collective") else "opening"
            related = [v for v in links if v["basis"] == "one_date_window" and v["candidate_keys"] == t.key]
            end_refs = [v for v in t.evidence if v["code"] == "H34400"]
            entry = dict(bill_id=b, chamber="House", key=t.key, sample=sample.get(b, "census"), display=i+1,
                         phase=t.study_phase, scope=t.scope, path=t.path, outcome=t.outcome, mode=t.vote_mode,
                         **motion_info(t, collective), **authority,
                         **text_link(t, r, a, retry), hamdt_latest_in_window=len(related),
                         hamdt_last_agreed=sum(x["last_result"]=="agreed" for x in related),
                         bill_amendment_action_indices=join(v["i"] for v in end_refs),
                         start_basis=tie, start_index=first["i"], start_day=first["dt"],
                         start_time=first["tm"] if tie == "opening" else "",
                         start_precision=precision(first) if tie == "opening" else "effect_only",
                         end_index=last.get("i", ""), end_day=last.get("dt", ""),
                         end_time=last.get("tm", ""), end_precision=precision(last),
                         last_evidence_day=end_day(t), first_record=pkg(first["dt"]),
                         decision_record=pkg(last["dt"]) if last else "",
                         next_display_key=nxt.key if nxt else "",
                         next_passage_key=after[0].key if after else "",
                         later_passage_basis=("clock" if after and precedes(last, after[0].start) is True
                                              else "authority" if after and t.outcome == "vacated"
                                              else "uncertain" if after else ""),
                         notes=join(t.notes), billstatus=panel[b]["source_url"], xml_sha256=r["xml"])
            ledger.append(entry)
    require(len({r["key"] for r in ledger}) == len(ledger), "Question ID collision")
    dump_csv(out / "ledger.csv", ledger)
    dump_csv(out / "amendment-links.csv", amendments)
    print(len(ledger), "bill-question rows", Counter(r["scope"] for r in ledger))
    print("H.Amdt. links", Counter(r["basis"] for r in amendments))
    print("Version evidence", Counter(r["text_basis"] for r in ledger))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--data", type=Path, default=DATA)
    p.add_argument("--out", type=Path, default=STUDY / "results")
    args = p.parse_args()
    make(args.data, args.out)
