"""Adjudicate reverse leads without changing the frozen classifier or the first census."""
from __future__ import annotations

import argparse
from collections import Counter
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import re
import subprocess
import xml.etree.ElementTree as ET

from inventory import COVERAGE
from renewals import ALONE, DAYS
from reverse import match
from sources import DATA, STUDY, dump_csv, load, require, rows, write_jsonl
from verbal import read_parts

# In each pair a printed motion and question disagree. The calendar and,
# for divided votes, Clerk returns identify the measure. Preserve both labels.
IDENTITY = {
    ("117-hr-2102", "H5117"): ("117-s-2102", "2022-228"),
    ("117-hr-3826", "H8488"): ("117-s-3826", ""),
    ("118-hr-5224", "H6754"): ("118-hr-5524", "2023-714"),
    ("118-hr-9016", "H5507"): ("118-hr-9106", "2024-439"),
    ("118-hr-3960", "H6212"): ("118-s-3960", ""),
    ("118-hr-4610", "H7171"): ("118-s-4610", ""),
}
WITHDRAW = {
    "2019-01-03-v165": "calendar_rule", "2019-03-06": "motion_to_rise",
    "2019-06-12": "motion_to_rise", "2020-09-22": "renewals",
    "2021-09-21": "117-s-2382", "2021-09-29": ALONE, "2022-05-18": "117-hres-1125",
    "2022-09-14": "motion_to_rise", "2022-11-17": "117-s-533", "2024-09-24": "renewal",
}
ORDER = {("116-hr-5430", "H10269"), ("116-hr-1957", "H3607"),
         ("116-hr-6395", "H6072"), ("117-hr-5305", "H5549")}
DENIAL = re.compile(r"\b(?:not (?:been )?recognized|not (?:to )?entertain|cannot (?:be )?entertain|"
                    r"does not (?:entertain|recognize)|may not be entertained|"
                    r"not yield(?:ed|ing)? for (?:that|this|the) purpose|has not yielded|will not yield)")
SPONSOR = re.compile("cosponsor|sponsorship|hereafter|name (?:be |from|removed)|remove representatives")
LEAVE = re.compile("revise and extend|general leave|extraneous material|legislative days|"
                   "to (?:insert|include) (?:into |in )the record|may insert in the|file a supplemental")


def consent(m):
    k, p, f = m["bill_id"], m["prefix"], m["following"]
    if k in ("116-hr-2157", "117-hr-4791"):
        return "concurrence_objection" if k == "116-hr-2157" else "consideration_objection"
    if SPONSOR.search(p):
        return "sponsorship"
    if LEAVE.search(p):
        return "permission_to_file_or_insert"
    if "amend the rule" in p:
        return "request_to_change_rule"
    if DENIAL.search(re.split(r"i (?:ask|request) unanimous consent", f)[0]):
        return "not_entertained"
    if (k, m["printed"]) in ORDER:
        return "order_for_later_business"
    if "engrossment" in p:
        return "engrossment"
    if "instruct conferees" in p:
        return "instructions"
    if "request a conference" in f:
        return "disagreement_and_conference_request"
    if "house resolution 712" in p:
        return "reconsider_rule"
    if "s. con. res. 44" in p:
        return "enrollment_resolution"
    if k == "118-hr-82" and "laid on the table" in f[:50]:
        return "tabling_by_consent"
    if k == ALONE and "withdrawn" in f:
        return "withdrawal_of_ordered_vote"
    if k == "117-hr-18" and m["printed"] == "H3765" and "recognizing vfw post" in f:
        return "no_reply_before_next_speech"
    raise ValueError((k, m["printed"], p))


def reason(m):
    k, flag, p = m["bill_id"], m["flag"], m["prefix"]
    if (k, m["printed"]) in IDENTITY and flag in ("move", "question"):
        return "printed_identifier_conflict"
    if k == ALONE and flag in ("move", "question"):
        return "withdrawn_opening" if flag == "move" else "vote_ordered"
    if flag == "consent":
        return consent(m)
    if flag == "withdrawal":
        require(re.match("withdraw (the (outer|united|department|proposed|occ)|a (rule|proposed|final))", p), p)
        return "subject_or_adjacent_item"
    if flag == "resumption":
        if "previous question" in p:
            return "rule_previous_question"
        if "adoption of" in p:
            return "rule_adoption"
        if "motion to table" in p:
            return "table_reconsideration"
        if "instruct conferees" in p:
            return "instructions"
        if "veto message" in p or "on reconsideration" in p:
            return "veto_reconsideration"
    if flag == "call":
        if "instruct" in p:
            return "instructions"
        if k == "116-hr-6172":
            return "disagreement_and_conference_request"
    if flag == "chair" and "h. res. 904" in p:
        return "engrossment_resolution"
    if flag == "question" and k == "118-hr-9747" and "shall be in order" in m["following"][:35]:
        return "proposed_rule_language"
    raise ValueError((k, flag, p))


def printed_id(k):
    _, chamber, n = k.split("-")
    return ("s. " if chamber == "s" else "h.r. ") + n


def reconcile(m, read, cal, votes):
    k = m["bill_id"]
    actual, roll = IDENTITY[k, m["printed"]]
    t, loc = read(m["package"])
    a = t.rindex("i move to suspend the rules", 0, m["offset"])
    q = t.index("the question is on the motion offered", a)
    require(t.find("i move to suspend the rules", a+1, q) < 0, k)
    subjects = [printed_id(k), printed_id(actual)]
    if m["flag"] == "question":
        subjects.reverse()
    require(subjects[0] in t[a:a+97] and subjects[1] in t[q:q+240], k)
    c = cal[actual]
    vote = votes[roll] if roll else {}
    if roll:
        require(vote["source_subject"].replace(" ", "").lower() == actual.split("-", 1)[1].replace("-", "")
                and vote["result"] == "Passed" and "Suspend" in vote["question"], actual)
    else:
        require("rules were suspended" in t[q:q+650] and "the bill was passed" in t[q:q+650], actual)
    return dict(printed_candidate=k, inferred_subject=actual, package=m["package"],
                motion_printed=subjects[0], question_printed=subjects[1],
                motion_page=loc(a)[3], question_page=loc(q)[3],
                motion_url=loc(a)[0]+"#page="+str(loc(a)[2]), question_url=loc(q)[0]+"#page="+str(loc(q)[2]),
                calendar=c["source"], roll=roll, clerk=vote.get("source", ""), mode="recorded" if roll else "voice")


def objections(m, read):
    t, loc = read(m["package"])
    start = m["offset"]
    end = t.index("objection is heard", start)
    before = t[start:end]
    if m["bill_id"] == "117-hr-4791":
        # A second request dispenses with reading. Only it was accepted.
        require(before.index("reading be dispensed with") < before.index("there was no objection") <
                before.index("objection to the original request") < before.index("i object"), before[-100:])
    else:
        require("concur in the senate amendment" in before and "i ask unanimous consent" not in before, start)
    return loc(end)[3], loc(end)[0]+"#page="+str(loc(end)[2])


def insertion(folder):
    # The Record's house style marks inserted statements with a different
    # typeface. Check both the legend and the switch in the PDF text layer.
    f = folder/"CREC-2022-03-28-house.pdf"
    def page(n):
        return subprocess.run(["pdftohtml", "-xml", "-stdout", "-f", n, "-l", n, f],
                              check=True, capture_output=True).stdout
    first, other = page("1"), page("17")
    def fonts(raw, target):
        root = ET.fromstring(raw)
        font = {e.get("id"): e.get("family") for e in root.iter("fontspec")}
        return {font[t.get("font")] for t in root.iter("text") if target in "".join(t.itertext())}
    require(fonts(first, "indicates words inserted or appended") and
            fonts(first, "this typeface") == fonts(other, "and pass H.R. 1621") ==
            {"Helvetica"} and "MIonic" in fonts(other, "time."), "Review typeface in H3883")


def formulas(items, motions, by_key, withdrawals, groups):
    seen, collective, use = set(), set(), Counter()
    tails = {(r["package"], r["offset"]-len(r["prefix"])): r for r in motions}
    require(len(tails) == len(motions), "Duplicate motion key")
    for r in items:
        text, package = r["text"], r["pkg"]
        target, link = "", ""
        if r["tag"] == "withdraw":
            label = WITHDRAW[package[5:]]
            target = label
            if label in ("renewals", "renewal"):
                nearest = min((x for x in withdrawals.values() if x["start_day"] == package[5:]),
                              key=lambda x: abs(int(x["withdrawal_offset"])-r["offset"]))
                target = nearest["bill_id"]
            kind = "withdrawal_phrase"
        else:
            m = tails.pop((package, r["offset"]), None)
            if not m:
                match_ = re.search(r"[(]((?:h\. (?:con\. )?res\.|s\.|h\.j\. res\.) \d+)[)]", text[:140])
                require(match_, ("Other subject", text[:120]))
                target = match_[1]
                kind = "senate_bill" if target.startswith("s.") else "resolution"
            else:
                target = m["bill_id"]
                position = (target, m["printed"])
                if position in IDENTITY:
                    kind, target = "senate_bill_misprinted", IDENTITY[position][0]
                elif "h. res." in m["prefix"]:
                    kind = "carrier"
                    link = m["links"]
                    target = by_key[link]["subject"]
                    require(by_key[link]["scope"] == "deemed" and target != m["bill_id"], link)
                elif "the bills:" in text or re.match(r"i move .+?pass,? h\.r\. \d+, h\.r\. \d+", text):
                    kind = "collective"
                    link = groups[(package[5:], target)]
                    require(link not in collective, (link, target))
                    collective.add(link)
                elif target == "117-hr-1621" and r["printed"] == "H3883":
                    kind = "inserted_statement"
                elif target in withdrawals and int(withdrawals[target]["first_offset"]) == r["offset"]:
                    kind, link = "withdrawn", target+"@record"
                else:
                    candidates = [by_key[k] for k in m["links"].split("|") if k and
                                  by_key[k]["path"] == "suspension" and by_key[k]["scope"] == "individual"]
                    require(len(candidates) == 1 and candidates[0]["first_record"] == package, target)
                    kind, link = "individual", candidates[0]["key"]
                    require(link not in seen, link)
                    seen.add(link)
        use[kind] += 1
        yield dict(package=package, offset=r["offset"], printed=r["printed"], pdf_page=r["pdf"],
                   signal=r["tag"], classification=kind, subject=target, linked_key=link,
                   source=r["source"]+"#page="+str(r["pdf"]))
    require(not tails, ("Missing motion phrase", len(tails)))
    require(seen == {k for k, s in by_key.items() if s["scope"] == "individual" and s["path"] == "suspension"}
            and len(seen) == 1826 and len(collective) == 17 and use["withdrawn"] == 4, use)


def build(evidence, scratch, out, cached):
    ledger = rows(STUDY/"results/ledger.csv")
    anchors = {(r["package"], r["book"]): r for r in rows(COVERAGE/"issue-inventory.csv")}
    cal = {r["bill_id"]: r for r in rows(DATA/"calendar-entries.csv")}
    votes = {r["year"]+"-"+r["roll"]: r for r in rows(DATA/"clerk-index.csv")}
    withdrawals = {r["bill_id"]: r for r in rows(COVERAGE/"withdrawals.csv")}
    grp = {(r["record_day"], k): r["record_day"][:4]+"-"+r["roll"] for r in rows(DATA/"collective-rolls.csv")
           for k in r["focal_measures"].split("|")}
    require(set(withdrawals) == set(DAYS), "Withdrawals")
    leads = list(match(load(scratch/"leads.jsonl.gz"), ledger))
    phrases = list(load(scratch/"phrase.jsonl.gz"))

    @lru_cache(3)
    def read(pkg):
        return read_parts(evidence/"records", pkg, cached)

    insertion(evidence/"records")
    records, review, clashes = [], [], []
    for r in leads:
        source = anchors[r["package"], r["book"]]
        fields = {n: r[n] for n in ("bill_id", "package", "book", "pdf_page", "printed", "offset",
                                   "flag", "known", "links")}
        fields["classification"] = "window_only" if r["links"] else reason(r)
        fields["context_sha256"] = sha256((r["prefix"]+"|"+r["following"]).encode()).hexdigest()
        records.append(fields)
        if not r["links"]:
            kind = fields["classification"]
            if kind == "printed_identifier_conflict":
                clashes.append(reconcile(r, read, cal, votes))
            page, url = objections(r, read) if kind.endswith("_objection") else ("", "")
            review.append(dict(**fields, source=source["source"]+"#page="+str(r["pdf_page"]),
                               decision_printed=page, decision_source=url))
    require(len(clashes) == 6 and len(set(m["decision_source"]+str(m["offset"]) for m in review
                                         if m["decision_source"])) == 5, "Identifier or consent review")
    linked = list(formulas(phrases, [r for r in leads if r["flag"] == "move"],
                           {r["key"]:r for r in ledger}, withdrawals, grp))
    require(len(records) == 7320 and len(review) == 576 and len(linked) == 2330, "Reverse scan counts")
    write_jsonl(out/"lead-index.jsonl.gz", records)
    dump_csv(out/"outside-windows.csv", review)
    dump_csv(out/"identifier-conflicts.csv", clashes)
    dump_csv(out/"phrase-index.csv", linked)
    print(Counter(x["classification"] for x in review))
    print(Counter(x["classification"] for x in linked))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("evidence", type=Path)
    p.add_argument("--scratch", type=Path, required=True)
    p.add_argument("--out", type=Path, default=COVERAGE)
    p.add_argument("--local-text", action="store_true")
    args = p.parse_args()
    if args.local_text:
        require(args.out.resolve() != COVERAGE.resolve(), "Use scratch output")
    build(args.evidence, args.scratch, args.out, args.local_text)
