"""Forward and reverse cross-check of recorded motions. Keep publication, subject and effect separate."""
from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path
import re

from primary import SIZES
from reconcile import episodes, gov_roll
from sources import DATA, STUDY, YEARS, digest, dump_csv, load, require, rows


def key(r):
    return int(r["year"]), int(r["roll"])


def tag(k):
    return f"{k[0]}-{k[1]:03d}"


def vote_tag(e):
    return tag(gov_roll(e)) if gov_roll(e) else ""


def roll_frame(records, resolutions, batches):
    """Each roll belongs to exactly one question even when it disposes of many bills."""
    links = {}
    def add(k, group, subject, day, kind, suspend, passed, bills, locator):
        require(k and k not in links, ("Repeated or missing roll", k, subject))
        links[k] = dict(group=group, actual_subject=subject, decision_day=day, question_kind=kind,
                        suspension=int(suspend), success=int(passed), focal_bills=bills, evidence_key=locator)
    used = {}
    collective = {}
    for rec in records:
        b = rec["bill"]
        for t in episodes(rec):
            for n in t.rules:
                used.setdefault(b[:3]+"-hres-"+n, set()).add(b)
            if t.vote_mode == "recorded":
                add(gov_roll(t.end), "direct", b, t.date, t.study_phase, t.path == "suspension",
                    t.outcome == "passed", b, t.key)
            elif t.scope == "collective":
                collective[b] = t
        for e in rec["events"]:
            if e["src"] == "2" and re.match(r"On motion to recommit\b", e["text"], re.I) and gov_roll(e):
                add(gov_roll(e), "recommit", b, e["dt"], "recommit_with_instructions" if
                    "with instructions" in e["text"] else "recommit", False,
                    "Agreed to" in e["text"], b, b + "@" + str(e["i"]))
    seen = set()
    for g in batches:
        day = g["record_day"]
        k = (int(day[:4]), int(g["roll"]))
        for b in g["focal_measures"].split("|"):
            require(b not in seen and collective[b].date == day and
                    g["rule"] == f"{b[:3]}-hres-{collective[b].rules[0]}", b)
            seen.add(b)
        add(k, "collective", "multiple_measures", day, "pass_certain_bills", True, True,
            g["focal_measures"], g["source"])
    require(seen == set(collective), "Missing collective membership")
    for rec in resolutions:
        b = rec["bill"]
        if b not in used:
            continue
        for e in rec["events"]:
            if e["i"] in rec["adoption_indices"] and e["src"] == "2" and gov_roll(e):
                add(gov_roll(e), "authority", b, e["dt"], "resolution", "suspend" in e["text"].lower(), True,
                    "|".join(sorted(used[b])), b + "@" + str(e["i"]))
    return links


def pertinent(q, kind):
    q = q.lower()
    if kind == "resolution":
        return "agree" in q and "previous question" not in q
    if kind == "pass_certain_bills":
        return "certain bills" in q and "pass" in q
    if kind == "passage":
        return ("passage" in q or "and pass" in q) and "president" not in q and "veto" not in q
    if kind == "conference":
        return "agree" in q and "conference report" in q
    if kind.startswith("concur"):
        return "concur" in q and "senate" in q
    if kind.startswith("recommit"):
        return "motion to recommit" in q and ("with instructions" in q) == kind.endswith("_instructions")
    raise ValueError(kind)


def expected(t, row, key, source):
    q = row["question"]
    if t["group"] != "collective":
        require(row["subject"] == t["actual_subject"], (source, key, "subject", row, t))
    else:
        require(not row["subject"], ("Check grouped subject", key))
    require(t["decision_day"] == row["date"] and pertinent(q, t["question_kind"]), (source, key, "motion", row, t))
    require(t["suspension"] == int("suspend" in q.lower()), (source, key, "procedure"))
    require((row["result"].lower() in ("passed", "agreed to")) == bool(t["success"]) and
            row["result"].lower() in ("passed", "agreed to", "failed", "rejected"), (source, key, row["result"]))
    yes, no = int(row["yes"]), int(row["no"])
    require(yes+no > 0 and (yes >= 2*no if t["suspension"] else yes > no) == bool(t["success"]),
            (source, key, "threshold", yes, no))


def residual(row):
    """Known non-endpoint questions. Any new House subject goes back for adjudication."""
    q = row["question"].lower()
    if "certain bills" in q and "suspend" in q:
        return "unlinked_group"
    if "-hr-" not in row["subject"]:
        return ""
    if "president" in q or "veto override" in q:
        return "override"
    if "reconsider" in q:
        return "reconsideration"
    if "recommit" in q:
        return "unlinked_recommit"
    if "amendment" in q and "senate" not in q and "agreeing to" in q:
        return "amendment"
    if "retaining title" in q:
        return "division_title"
    if ("conference" in q and "report" not in q) or "instruct conferees" in q:
        return "conference_process"
    if "table appeal" in q or "committee rise" in q:
        return "procedural_motion"
    return "unlinked_other"


def read_index(folder):
    votes, pins = {}, []
    for c in YEARS:
        path = folder / f"H{c}.csv"
        entries = rows(path)
        for x in entries:
            key = int(x["date"][:4]), int(x["clerk_rollnumber"])
            match = re.fullmatch(r"H(RES|R)(\d+)", x["bill_number"])
            b = f"{c}-h{match[1].lower()}-{match[2]}" if match else ""
            require(key not in votes and x["congress"] == c, (c, key))
            votes[key] = dict(subject=b, question=x["vote_question"], yes=x["yea_count"], no=x["nay_count"],
                              result=x["vote_result"], date=x["date"])
        pins.append(dict(congress=c, rows=len(entries), sha256=digest(path),
                         source=f"https://voteview.com/static/data/out/rollcalls/H{c}_rollcalls.csv"))
    return votes, pins


def check(votes, links, source, complete=True):
    excluded = []
    for k, row in sorted(votes.items()):
        if k in links:
            expected(links[k], row, k, source)
        else:
            reason = residual(row)
            if reason:
                excluded.append(dict(vote_id=tag(k), subject=row["subject"], exclusion=reason))
    undone = [r for r in excluded if r["exclusion"].startswith("unlinked")]
    if complete:
        require(not undone, ("Unresolved questions", len(undone), undone[:6]))
        require(links.keys() <= votes.keys(), ("Unverified questions", len(links.keys()-votes.keys())))
    print(source, len(votes), "mapped", Counter(v["group"] for k, v in links.items() if k in votes),
          "other named", Counter(r["exclusion"] for r in excluded))
    return excluded


def compare_index(data, folder, out, clerk=None):
    links = roll_frame(load(data / "house-histories.jsonl.gz"), load(data / "resolution-histories.jsonl.gz"),
                       rows(data / "collective-rolls.csv"))
    votes, pins = read_index(folder)
    check(votes, links, "index")
    results = []
    for p in pins:
        keys = {k for k in votes if 116 + (k[0]-2019)//2 == int(p["congress"])}
        mapped = links.keys() & keys
        counts = Counter(links[k]["group"] for k in sorted(mapped))
        if clerk:
            discrepancies = sum(tuple(int(votes[k][v]) for v in ("yes", "no")) !=
                                tuple(int(clerk[k][v]) for v in ("yes", "no")) for k in sorted(mapped))
            require(not discrepancies, ("Check index discrepancies", p["congress"], discrepancies))
        results.append(dict(**p, **{k:counts[k] for k in ("direct", "collective", "authority", "recommit")},
                            totals_match=int(bool(clerk))))
    dump_csv(out / "index-comparison.csv", results)


def audit(data, out):
    links = roll_frame(load(data / "house-histories.jsonl.gz"), load(data / "resolution-histories.jsonl.gz"),
                       rows(data / "collective-rolls.csv"))
    entries = rows(data / "clerk-index.csv")
    votes = {key(v):v for v in entries}
    require(set(votes) == {(y, n) for y, size in SIZES.items() for n in range(1, size+1)} and
            len(entries) == len(votes), "Clerk coverage")
    excluded = check(votes, links, "Clerk")
    dump_csv(out / "other-recorded-questions.csv", excluded)
    crosswalk = []
    for k, t in sorted(links.items()):
        v = votes[k]
        # The question controls. Some suspension votes have a generic
        # YEA-AND-NAY type with no threshold prefix. Preserve those cases.
        prefix = "2/3" in v["vote_type"]
        require(not prefix or t["suspension"], ("Conflicting vote type", k, v["vote_type"]))
        source = ("suspension_question_and_type" if prefix else
                  "suspension_question_only" if t["suspension"] else "ordinary_question")
        crosswalk.append(dict(vote_id=tag(k), **t, question=v["question"], vote_type=v["vote_type"],
                              threshold_basis=source,
                              reported_subject=v["source_subject"], clerk_day=v["date"], clerk_time=v["clerk_time"],
                              yes=v["yes"], no=v["no"], present=v["present"], result=v["result"],
                              source=v["source"], sha256=v["sha256"]))
    dump_csv(out / "roll-crosswalk.csv", crosswalk)
    return votes


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--data", type=Path, default=DATA)
    p.add_argument("--out", type=Path, default=STUDY / "results")
    p.add_argument("--index-folder", type=Path)
    args = p.parse_args()
    votes = audit(args.data, args.out)
    if args.index_folder:
        compare_index(args.data, args.index_folder, args.out, votes)
