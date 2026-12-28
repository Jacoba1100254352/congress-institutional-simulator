"""Adjudication after lock 1. Keep the initial classifier and expose every change."""
from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, field
import re

from attempts import (HOUSE_EVENT, SUSPEND, classify, house, mode, ordered, phase, precedes,
                      procedure, result, role, rule_id)
from sources import DATA, load, order, require

# Verified separately in the rule crosswalk. The index is the decision,
# not just a measure number. No route is assigned from a reported rule alone.
SPECIAL_RETURN = {
    "116-hr-133": "1271", "116-hr-550": "811", "116-hr-748": "911",
    "116-hr-925": "1161", "116-hr-1158": "765", "116-hr-1865": "765",
    "116-hr-1957": "1053", "116-hr-2486": "891", "116-hr-3055": "708",
    "116-hr-3401": "466", "117-hr-1319": "198", "117-hr-1437": "1518",
    "117-hr-2471": "973", "117-hr-2617": "1531", "117-hr-3684": "601",
    "117-hr-4346": "1289", "117-hr-5376": "1316", "117-hr-5746": "868",
    "117-hr-6833": "1404", "117-hr-8404": "1510", "118-hr-5009": "1612",
}
DEEMED = {("116-hr-1520", 10): "1271", ("117-hr-1082", 6): "1531",
          ("117-hr-2617", 25): "1518", ("117-hr-4346", 28): "1204",
          ("117-hr-4373", 6): "1531", ("117-hr-7776", 25): "1512",
          ("118-hr-2882", 38): "1102", ("118-hr-4366", 27): "1061",
          ("118-hr-815", 24): "1160"}
DIVISIONS = {
    "116-hr-133": {15: 19, 13: 18, 11: 21},
    "117-hr-2471": {28: 33, 25: 27, 16: 36},
    "116-hr-550": {4: 9, 2: 8},
    "116-hr-2486": {4: 13, 2: 8}
}
FINALIZE = {("116-hr-133", 11), ("117-hr-2471", 16)}
CONSENT_START = {"116-hr-1548": 4, "116-hr-6322": 17}


@dataclass
class Episode:
    bill: str
    study_phase: str
    path: str
    start: dict
    end: dict | None
    outcome: str
    vote_mode: str
    rules: tuple = ()
    scope: str = "individual"
    notes: list = field(default_factory=list)
    evidence: list = field(default_factory=list)

    @property
    def key(self):
        return f"{self.bill}@{self.start['i']}.{self.end['i'] if self.end else 'open'}"

    @property
    def is_passage(self):
        return self.study_phase == "passage"

    @property
    def date(self):
        return (self.end or self.start)["dt"]

    def note(self, explanation):
        if explanation not in self.notes:
            self.notes.append(explanation)


def grouped(e):
    return e["code"] == "H37300" and "following bills passed" in e["text"].lower()


def gov_roll(e):
    if not e:
        return ""
    votes = set()
    for v in e["votes"]:
        c, session, chamber, n = v.split(":")
        if chamber == "House":
            votes.add((2019 + 2*(int(c)-116) + int(session)-1, int(n)))
    require(len(votes) <= 1, ("multiple roll references", e))
    return next(iter(votes), "")


def within(events, start, end):
    """Source positions define a display window, with separate time checks."""
    return [e for e in events if start["i"] >= e["i"] >= (end["i"] if end else 0)]


def direct_passage(bill, events):
    """Group the substantive starts, never the number of times debate resumed."""
    decisions = []
    starts = []
    for e in events:
        code = e["code"]
        if code == "H30000" and role(e) == "consideration":
            starts.append(e)
        elif code in ("H30200", "H30300", "H30500", "H30800") or CONSENT_START.get(bill) == e["i"]:
            starts.append(e)
        # The en-bloc disposition of two Senate amendments uses a passage code.
        if code == "H37300" and grouped(e) and bill in ("117-hr-5641", "117-hr-7077"):
            continue
        if code in ("H37100", "H37300"):
            decisions.append((starts, e, result(e)))
            starts = []
        elif code == "H36210" and "Agreed to" in e["text"]:
            decisions.append((starts, e, "recommitted"))
            starts = []
    if starts:
        decisions.append((starts, None, "open"))
    out = []
    for signals, end, disposition in decisions:
        require(signals, ("Missing substantive start", bill))
        start = signals[0]
        # Unfinished business can invoke another operative rule. H.Res.508
        # is identified by eight amendment-debate entries and the adopted
        # rule's opening clause. A stray H.Res.1170 debate mention on
        # 117 H.R.5585 fails the operative-subject check and stays excluded.
        window = within(events, start, end)
        rules = tuple(dict.fromkeys(rule_id(e["text"]) for e in window
                      if (e["code"] == "H30000" or (bill == "117-hr-3684" and e["code"] == "H8D000"
                          and e["text"].startswith("DEBATE") and rule_id(e["text"]) == "508"))
                      and rule_id(e["text"])))
        if any(e["code"] == "H30300" for e in signals):
            route = "suspension"
        elif rules:
            route = "special"
        elif any(e["code"] == "H30500" for e in signals):
            route = "private_calendar"
        elif any(e["code"] == "H30800" for e in signals):
            route = "prior_order"
        else:
            route = "consent"
        episode = Episode(bill, "passage", route, start, end, disposition,
                          mode(end) if end else "none", rules,
                          evidence=within(events, start, end))
        if disposition == "recommitted":
            episode.note("recommitted_before_passage")
            episode.vote_mode = "no_passage_vote"
        if len(rules) > 1:
            episode.note("further_rule_same_question")
        if len(signals) > 1 and precedes(signals[0], signals[1]) is None:
            episode.note("start_signals_tied")
        if route == "suspension" and signals[0]["code"] == "H30000":
            episode.note("consideration_before_or_tied_with_motion")
        if (bill, start["i"]) == ("118-hr-5860", 18):
            episode.note("motion_restatement_and_text_request")
        if not end:
            episode.note("open_at_close")
        out.append(episode)
    return out


def later_questions(bill, events):
    by_index = {e["i"]: e for e in events}
    out = []
    previous = None
    for e in events:
        key = (bill, e["i"])
        if key in DEEMED:
            require(rule_id(e["text"]) == DEEMED[key], ("deeming", bill, e))
            name = "concur_amended" if re.search(r"with (?:(?:the|an) )?amendment", e["text"], re.I) else "concur"
            out.append(Episode(bill, name, "deemed", e, e, "passed", "no_bill_vote",
                               (DEEMED[key],), "deemed", ["requires_operative_clause"], [e]))
            previous = e
            continue
        if e["code"] not in ("H41610", "H42510") and not (
                grouped(e) and bill in ("117-hr-5641", "117-hr-7077")):
            continue
        if re.search(r"\b(?:disagree|instruct conferees|close portions)\b", e["text"], re.I):
            continue
        if bill == "118-hr-815":
            require(e["i"] == 21, "Recheck section 6")
            out[-1].note("effect_conditional_on_four_other_dispositions")
            out[-1].evidence += [by_index[23], e]
            continue
        available = [m for m in events if (previous is None or previous["i"] > m["i"]) and m["i"] > e["i"]]
        starts = [m for m in available if (m["code"] in ("H40110", "H40130", "H40140", "H40150", "H40200")
                  and not re.search(r"\b(?:disagree|instruct conferees|close portions)\b", m["text"], re.I))
                  or (m["code"] == "H8D000" and role(m) in ("motion", "request")
                      and "objected" not in m["text"] and phase(m["text"]) != "passage")]
        if bill in DIVISIONS:
            start = by_index[DIVISIONS[bill][e["i"]]]
        else:
            start = starts[0] if starts else e
        if e["code"] == "H42510":
            name = "conference"
        elif bill in DIVISIONS:
            name = "concur_amended"
        elif re.search(r"agree to the Senate amendment to the House amendment to the Senate amendment "
                       r"Agreed to", e["text"], re.I):
            # The new proposition is the Senate's second amendment. The
            # embedded House amendment belongs to an earlier deemed action.
            name = "concur"
        elif grouped(e) or key == ("117-hr-1917", 7):
            name = "concur"
        else:
            name = phase(e["text"])
        require(name in ("concur", "concur_amended", "conference"), (key, e["text"]))
        if SUSPEND.search(e["text"]):
            route, rules = "suspension", ()
        elif bill in SPECIAL_RETURN:
            route, rules = "special", (SPECIAL_RETURN[bill],)
        elif bill in ("116-hr-6395", "117-hr-5305"):
            route, rules = "prior_order", ()
        else:
            require(mode(e) == "consent", ("Check non-consent route", bill, e))
            route, rules = "consent", ()
        a = Episode(bill, name, route, start, e, result(e), mode(e), rules,
                    evidence=within(events, start, e))
        if key in FINALIZE:
            a.scope = "completion"
            a.note("completion_after_division")
        elif bill in DIVISIONS:
            a.scope = "division"
            a.note("part_of_divided_question")
        if key == ("117-hr-1917", 7):
            a.note("truncated_disposition_check_clerk")
        if len(starts) > 1 and bill not in DIVISIONS:
            a.note("duplicate_motion_descriptions")
        if start == e:
            a.note("opening_not_located")
        out.append(a)
        previous = e
    return out


def episodes(rec):
    b = rec["bill"]
    events = list(ordered([e for e in rec["events"] if house(e) and e["typ"] in HOUSE_EVENT]))
    candidates = direct_passage(b, events) + later_questions(b, events)
    result_rows = []
    for a in candidates:
        if a.end and grouped(a.end):
            # The collective question is new. These individual proceedings were
            # vacated, so a second opportunity exists without a first defeat.
            before = [e for e in events if e["code"] == "H1B000" and "vacated" in e["text"]
                      and e["dt"] == a.end["dt"] and rule_id(e["text"]) == rule_id(a.end["text"])]
            require(len(before) == 1 and a.path == "suspension", ("Batch without vacatur", a.key))
            vacated = before[0]
            authority = rule_id(a.end["text"])
            require(authority and authority == rule_id(vacated["text"]), ("Vacatur mismatch", b))
            collective = Episode(b, a.study_phase, a.path, a.end, a.end, "passed", "collective_recorded",
                                 (authority,), "collective", ["group_motion_time_not_separately_reported"],
                                 [a.end])
            if precedes(vacated, a.end) is not True:
                collective.note("clock_tie_sequence_by_operative_clause")
            a.end, a.outcome, a.vote_mode = vacated, "vacated", "none"
            a.rules = (authority,)
            a.evidence = within(events, a.start, vacated)
            a.note("prior_proceedings_vacated")
            result_rows += [a, collective]
        else:
            result_rows.append(a)
    for a in result_rows:
        if a.end and a.end != a.start and precedes(a.start, a.end) is not True:
            a.note("within_question_order_unknown")
    require(len(set(a.key for a in result_rows)) == len(result_rows), ("Duplicate", b))
    return result_rows


def describe(ts, original=False):
    parts = []
    for x in ts:
        where = f"{x.start['i']}-{x.end['i'] if x.end else 'open'}"
        what = f"{x.phase}/{x.route}" if original else f"{x.study_phase}/{x.path}/{x.scope}"
        parts.append(f"{where} {what}/{x.outcome}")
    return " | ".join(parts)


def audits(rec, ts):
    orig, queue = classify(rec)
    flags = sorted(set(f for a in orig for f in a.flags))
    notes = sorted(set(f for a in ts for f in a.notes))
    initial = [(a.phase, a.route, a.outcome, a.start["i"], (a.end or {}).get("i")) for a in orig]
    revised = [(a.study_phase, a.path, a.outcome, a.start["i"], (a.end or {}).get("i")) for a in ts]
    if initial != revised or notes or flags:
        yield dict(bill_id=rec["bill"], lock1=describe(orig, True), adjudicated=describe(ts),
                   initial_flags="|".join(flags), notes="|".join(notes) or "opening_or_authority_crosscheck",
                   changed=int(initial != revised))
