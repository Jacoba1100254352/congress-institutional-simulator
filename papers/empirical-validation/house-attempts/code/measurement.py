"""Post-score diagnostic of the old phrase markers, mixed membership and their replacements."""
from __future__ import annotations

import argparse
from collections import Counter
from hashlib import sha256
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from primary import house_number, text_sections
from reading import by, group, joined
from sources import DATA, RAW, STUDY, YEARS, dump_csv, frame, load, order, require, rows


def paired_mentions(hits, questions, units):
    """Read actual clauses on resolutions identified by a Rules Committee report row."""
    documents = by(load(DATA/"adopted-orders.jsonl.gz"), "rule_id")
    with TemporaryDirectory() as temp:
        file = Path(temp)/"order.htm"
        for b in sorted(hits, key=order):
            a = [v for v in hits[b] if v["action_code"] == "H1L210"]
            if not a:
                continue
            report, = a
            note, = [v for v in hits[b] if v["action_code"] == "H8D000"]
            require(note["text"].startswith(("Rule provides", "The resolution")), b)
            m = re.match(r"Rules Committee Resolution H\. Res\. (\d+) Reported", report["text"])
            require(m and all(v["source_code"] == "2" for v in (note, report)), b)
            h = b[:3]+"-hres-"+m[1]
            direct, = [t for t in questions[b] if t["phase"] == "passage" and t["path"] == "special"]
            require(h == direct["rule_ids"], b)
            file.write_bytes(documents[h]["html"].encode())
            contents = {n:t.split("</pre>")[0].strip() for n,t in text_sections(file).items()
                        if "suspend the rules" in t.lower()}
            require(contents and all(not house_number(b.split("-")[2]).search(t)
                                     for t in contents.values()), b)
            require(all(n != direct["rule_clauses"] for n in contents), (h, b))
            distinct = [t for t in questions[b] if t["path"] == "suspension"]
            require((units[b]["any_direct"] == "mixed") == bool(distinct), b)
            yield dict(bill_id=b, old=units[b]["old"], observed=units[b]["any_direct"],
                       summary_index=note["action_index"], report_index=report["action_index"],
                       billstatus=note["source_url"], xml_sha256=note["source_xml_sha256"],
                       rule_id=h, bill_clause=direct["rule_clauses"],
                       suspension_provisions="|".join(contents),
                       section_hashes="|".join(sha256(t.encode()).hexdigest() for t in contents.values()),
                       rule_url=documents[h]["source"], separate_motions=joined(distinct, "key"))


def sequence(r, q):
    if r["any_direct"] != "mixed":
        return ""
    # A combination of routes within passage could be a withdrawal as well as
    # a loss. Check the actual decision and the link rather than assuming a loss.
    if r["any_passage"] == "mixed":
        failure, = [x for x in q if x["outcome"] == "failed" and x["phase"] == "passage"]
        require(failure["path"] == "suspension" and r["returned"] == 1 and any(
            x["key"] == failure["next_passage_key"] and x["path"] == "special" and
            x["outcome"] == "passed" for x in q), r["bill_id"])
        return "defeat_then_return"
    other = {"special": "suspension", "suspension": "special"}[r["first"]]
    later = [x for x in q if x["path"] == other and x["phase"] != "passage"]
    require(later, r["bill_id"])
    if all(t["phase"] == "conference" for t in later):
        return r["first"]+"_then_"+other+"_conference"
    require(all(t["phase"].startswith("concur") for t in later), r["bill_id"])
    return r["first"]+"_then_"+other+"_concurrence"


def report(base, out):
    units = by(load(out/"bill-outcomes.jsonl.gz"), "bill_id")
    questions = group(rows(out/"reading.csv"), "bill_id")
    panel = frame()
    require(panel.keys() == units.keys(), "Frame")
    signals = [s for s in rows(RAW/"house_procedure_audit_actions.csv") if s["evidence_kind"] == "suspension"]
    require(all(x["source_xml_sha256"] == panel[x["bill_id"]]["source_xml_sha256"] and
                x["actions_sha256"] == panel[x["bill_id"]]["actions_sha256"] for x in signals), "Status hashes")
    hits = group(signals, "bill_id")
    pairs = list(paired_mentions(hits, questions, units))
    pair = by(pairs, "bill_id")
    require(len(pair) == 32 and len({a["rule_id"] for a in pairs}) == 19, "Report context")
    spurious = {b for b,t in pair.items() if not t["separate_motions"]}
    require(len(spurious) == 29 and len({pair[b]["rule_id"] for b in spurious}) == 18 and all(
        len(hits[b]) == 2 for b in spurious), "Paired signals only")
    dump_csv(out/"rule-phrases.csv", pairs)
    routes = {b:sequence(r, questions[b]) for b,r in units.items() if r["access"]}
    additional = {r["bill_id"] for r in rows(base/"grant-audit.csv") if r["status"] == "additional_operative_link"}
    changes = []
    for b in sorted(units, key=order):
        v = units[b]
        if v["old"] == v["any_direct"] and v["old"] != "mixed":
            continue
        q = questions[b]
        if b in spurious:
            reason = "other_suspension_provisions"
        elif b == "118-hr-4366":
            s, = hits[b]
            require("Senate" in s["text"] and v["with_carrier"] == "mixed", b)
            reason = "senate_action"
        elif b == "117-hr-978":
            require(v["first_result"] == "withdrawn" and not v["old"], b)
            reason = "withdrawn_without_decision"
        elif v["old"] == v["any_direct"]:
            reason = "same_category"
        elif b in additional:
            reason = "additional_passage_authority"
        else:
            require(routes[b] == "suspension_then_special_concurrence", b)
            reason = "later_concurrence_authority"
        changes.append(dict(bill_id=b, congress=b[:3], old=v["old"], any_direct=v["any_direct"],
                            any_passage=v["any_passage"], first=v["first"], with_carrier=v["with_carrier"],
                            reason=reason, mixed_sequence=routes[b], added_passage_link=int(b in additional),
                            phrase_indices=joined(hits.get(b, ()), "action_index"), evidence_keys=joined(q, "key"),
                            vote_links=joined(q, "bill_roll"), orders=joined(q, "rule_ids")))
    require(len(changes) == 61 and sum(x["old"] != x["any_direct"] for x in changes) == 47, "Differences")
    dump_csv(out/"membership.csv", changes)
    original = {b for b,r in units.items() if r["old"] == "mixed"}
    observed = {b for b,r in units.items() if r["any_direct"] == "mixed"}
    passage = {b for b,r in units.items() if r["any_passage"] == "mixed"}
    returns = {b for b,r in units.items() if r["returned"] == 1}
    require(len(original) == 42 and len(observed) == 28 and len(original & observed) == 14
            and len(returns) == 8 and len(original & returns) == 7 and passage == returns, "Mixed partitions")
    ever = {b for b,q in questions.items() if any(t["path"] == "suspension" for t in q)}
    initial = {b for b,r in units.items() if r["first"] == "suspension"}
    decided = {b for b,q in questions.items() if any(
        t["path"] == "suspension" and t["phase"] == "passage" and t["outcome"] in {"passed","failed"} for t in q)}
    code = {s["bill_id"] for s in signals if s["action_code"] == "H30300"}
    require(ever <= set(hits) and set(hits)-ever == spurious | {"118-hr-4366"}
            and code == decided and initial-decided == {"117-hr-978"}, "Screen differences")
    tests = (("old_mixed", original, "any_direct_mixed", observed),
             ("old_mixed", original, "mixed_passage", passage),
             ("old_mixed", original, "return_after_defeat", returns),
             ("any_suspension_phrase", set(hits), "any_direct_suspension", ever),
             ("H30300", code, "any_direct_suspension", ever),
             ("H30300", code, "first_suspension", initial),
             ("H30300", code, "decided_suspension_passage", decided))
    counts = []
    for c in (*YEARS, "all"):
        included = {b for b in units if c == "all" or b.startswith(c+"-")}
        for name, raw, target, coded in tests:
            i, j = raw & included, coded & included
            counts.append(dict(cohort=c, screen=name, target=target, introductions=len(included),
                               screen_positive=len(i), linked_positive=len(j), both=len(i & j),
                               screen_only=len(i-j), linked_only=len(j-i), neither=len(included-(i | j))))
    dump_csv(out/"membership-counts.csv", counts)
    print("Direct mixed histories", Counter(routes[b] for b in observed))
    print("Changes and retained mixed", Counter(t["reason"] for t in changes))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--base", type=Path, default=STUDY/"results")
    p.add_argument("--out", type=Path, default=STUDY/"corrected")
    args = p.parse_args()
    report(args.base, args.out)
