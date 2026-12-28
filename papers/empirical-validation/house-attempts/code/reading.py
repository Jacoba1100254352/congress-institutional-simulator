"""Join the documentary extensions without updating any locked outcomes or missing clocks."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from pathlib import Path

from sources import DATA, STUDY, dump_csv, load, require, rows


def by(table, field):
    result = {}
    for r in table:
        k = r[field]
        require(k and k not in result, (field, k))
        result[k] = r
    return result


def group(table, field):
    index = defaultdict(list)
    for r in table:
        index[r[field]].append(r)
    return index


def joined(items, field):
    return "|".join(r[field] for r in items if r[field])


def reference(r, history):
    """Describe publication context without using an engrossment as the motion."""
    if r["phase"] != "passage":
        return "", "", "", ""
    kinds = {"Introduced in House", "Reported in House", "Referred to Committee House"}
    candidates = sorted((d, typ, ids) for d, typ, ids in history["versions"]
                        if typ in kinds and d and d <= r["start_day"])
    if not candidates:
        return "", "", "", "no_prior_listing"
    day, kind, ids = candidates[-1]
    require(len(candidates) < 2 or candidates[-2][0] < day, r["key"])
    return day, kind, "|".join(ids), ("day_tie" if day == r["start_day"] else "earlier")


def decision(r, votes, verbal):
    """Identify the subject of a vote before linking the decision source."""
    b, k = r["bill_id"], r["key"]
    if r["bill_roll"]:
        v = votes[r["bill_roll"]]
        require(r["scope"] in {"individual", "division"} and v["group"] == "direct" and
                v["actual_subject"] == r["subject"] == b and
                (v["yes"], v["no"], v["present"]) ==
                (r["direct_yes"], r["direct_no"], r["direct_present"]) and
                v["decision_day"] == r["end_day"], k)
        return "direct_roll", v["source"]
    require(not any(r[c] for c in ("direct_yes", "direct_no", "direct_present")), k)
    if r["scope"] == "collective":
        v = votes[r["collective_roll"]]
        require(v["group"] == "collective" and b in v["focal_bills"].split("|")
                and v["decision_day"] == r["end_day"], k)
        return "shared_roll", v["source"]
    if r["scope"] == "deemed":
        v = votes[r["authority_votes"]]
        require(v["group"] == "authority" and v["actual_subject"] == r["subject"] != b, k)
        return "adoption_of_carrier", v["source"]
    if r["scope"] == "completion":
        return "summary_only", r["outcome_source"]
    if k in verbal:
        v = verbal[k]
        require(r["mode"] in {"voice", "consent"} and v["bill_id"] == b
                and v["phase"] == r["phase"] and r["decision_record"] in v["result"], k)
        return v["evidence"], v["result"]
    if r["recommit_roll"]:
        v = votes[r["recommit_roll"]]
        require(v["group"] == "recommit" and v["actual_subject"] == b and
                v["success"] == "1" and r["outcome"] == "recommitted", k)
        return "recommit_only", v["source"]
    require(r["outcome"] in {"vacated", "withdrawn", "open"}, k)
    return r["outcome"], r["outcome_source"]


def recommittals(ledger, votes, roles):
    result = {}
    for v in votes.values():
        if v["group"] != "recommit":
            continue
        candidates = [k for k, r in ledger.items()
                      if r["bill_id"] == v["actual_subject"]
                      and r["start_day"] <= v["decision_day"] <= (r["end_day"] or r["last_evidence_day"])]
        require(len(candidates) == 1, v["vote_id"])
        k, = candidates
        require(k not in result and ledger[k]["phase"] == "passage", k)
        instructions = [a for a in roles[k] if a["mechanism"] == "instructions"]
        if instructions:
            require(len(instructions) == 1 and instructions[0]["related_motion_vote"] == v["vote_id"], k)
        require((v["success"] == "1") ==
                bool(instructions or ledger[k]["recommit_roll"] == v["vote_id"]), k)
        result[k] = v
    require(len(result) == 208, "Recorded recommittals")
    return result


def compose(data, base, out):
    ledger = by(rows(out/"ledger.csv"), "key")
    votes = by(rows(base/"roll-crosswalk.csv"), "vote_id")
    verbal = by(rows(data/"unrecorded-checks.csv"), "key")
    motions = by(rows(out/"printing-locators.csv"), "key")
    authority = by(rows(data/"consent-orders.csv"), "bill_id")
    roles = group(rows(out/"amendment-roles.csv"), "key")
    extras = group([r for r in rows(out/"additional-orders.csv") if r["attached_key"]], "attached_key")
    comparisons = group(rows(out/"text-comparisons.csv"), "left")
    retry = by(rows(data/"retry-text.csv") + rows(data/"additional-retry.csv"), "bill_id")
    histories = by(load(data/"house-histories.jsonl.gz"), "bill")
    reports = {v["rule_id"]: list(dict.fromkeys(v["citations"]))
               for v in load(data/"adopted-orders.jsonl.gz")}
    for index in (roles, extras, motions, verbal, comparisons):
        require(index.keys() <= ledger.keys(), "Unattached evidence")
    recommit = recommittals(ledger, votes, roles)
    require(set(motions) == {k for k, r in ledger.items()
                              if r["path"] == "suspension" and r["phase"] == "passage"}, "Printing census")
    require(set(verbal) == {k for k, r in ledger.items() if r["scope"] == "individual"
                             and r["mode"] in {"voice", "consent"}}, "Unrecorded questions")
    used = set()
    for k, r in ledger.items():
        b = r["bill_id"]
        evidence, disposition = decision(r, votes, verbal)
        am = roles[k]
        extra = extras[k]
        applied = [x for x in r["rule_ids"].split("|") if x] + [x["rule_id"] for x in extra]
        reports_for_orders = list(dict.fromkeys(c for rule in applied for c in reports[rule]))
        day, kind, version, timing = reference(r, histories[b])
        rr = recommit.get(k, {})
        v = verbal.get(k, {})
        m = motions.get(k)
        consent = authority[b]["source"] if r["path"] == "prior_order" else ""
        text = r["text_basis"]
        digest = page = url = ""
        publication = r["publication"]
        if m:
            require(m["day"] == r["first_record"] and m["bill_id"] == b and
                    m["outcome"] == r["outcome"] and m["scope"] == r["scope"], k)
            text = "group_print" if r["scope"] == "collective" else "individual_print"
            digest, page, url = m["normalized_sha256"], m["printed"], m["source"]
            if m["output_version"]:
                require(not publication.startswith("BILLS-") or publication == m["output_version"], k)
                publication = m["output_version"]
        elif r["normalized_text_sha256"]:
            t = retry[b]
            require(r["phase"] == "passage" and r["path"] == "special" and
                    t["second_normalized_sha256"] == t["engrossed_normalized_sha256"], k)
            text = "return_print"
            digest, page, url = t["second_normalized_sha256"], t["second_page"], t["second_url"]
            used.add(b)
        require(not r["normalized_text_sha256"] or digest == r["normalized_text_sha256"], k)
        for pair in comparisons[k]:
            require(pair["sha256_left"] == digest and pair["bill_id"] == b, k)
        next_key = r["next_passage_key"]
        if next_key:
            later = ledger[next_key]
            require(later["bill_id"] == b and later["phase"] == "passage" and
                    r["later_passage_basis"] and r["start_day"] <= later["start_day"], k)
        if r["scope"] in {"completion", "deemed", "collective"}:
            require(r["start_precision"] == "effect_only" and not r["start_time"], k)
        yield {
            **{c: r[c] for c in ("key", "bill_id", "chamber", "display", "phase", "scope", "path",
                                  "subject", "motion", "threshold", "amendment_opportunity",
                                  "rule_ids", "rule_clauses", "authority_votes")},
            "authority_url": consent or r["authority_source"],
            "further_provisions": "|".join(x["rule_id"] + "#" + x["section"] for x in extra),
            "reports_on_orders": "|".join(reports_for_orders),
            "rules_print_mentions": r["rule_print_mentions"], "other_report_mentions": r["report_mentions"],
            "listed_date": day, "listed_kind": kind, "listed_package": version, "listing_timing": timing,
            "amendment_entries": len(am),
            "amendment_votes": joined(am, "recorded_votes"),
            "recommitment_roll": rr.get("vote_id", ""),
            "recommitment_agreed": rr.get("success", ""),
            "text_evidence": text, "text_page": page, "print_url": url, "normalized_sha256": digest,
            "senate_input": r["incoming_senate"], "published_output": publication,
            "compared_with": joined(comparisons[k], "right"),
            "comparison_results": joined(comparisons[k], "result"),
            "opening_record_day": r["first_record"][5:15],
            **{c: r[c] for c in ("start_day", "start_time", "start_precision", "start_basis")},
            "closing_record_day": r["decision_record"][5:15],
            **{c: r[c] for c in ("end_day", "end_time", "end_precision", "mode", "bill_roll",
                                  "direct_yes", "direct_no", "direct_present", "collective_roll", "outcome")},
            "decision_evidence": evidence,
            "question_source": v.get("subject") or r["named_motion_source"] or url or r["billstatus"],
            "decision_source": disposition,
            **{c: r[c] for c in ("next_display_key", "next_passage_key", "later_passage_basis", "notes")},
        }
    require(used == set(retry), "Return texts")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data", type=Path, default=DATA)
    p.add_argument("--base", type=Path, default=STUDY/"results")
    p.add_argument("--out", type=Path, default=STUDY/"corrected")
    args = p.parse_args()
    result = list(compose(args.data, args.base, args.out))
    require(len(result) == 2448 and len({x["bill_id"] for x in result}) == 2177, "Study frame")
    require(sum(x["amendment_entries"] for x in result) == 2433, "Amendment coverage")
    print("Reading file", len(result), dict(Counter(x["text_evidence"] for x in result)))
    dump_csv(args.out/"reading.csv", result)
