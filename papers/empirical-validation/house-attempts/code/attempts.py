"""Event coding v1. A motion is the unit. Only House actions can open a direct attempt."""
from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, field
import re

from sources import require

RULE = re.compile(r"\bH\s*\.?\s*Res\s*\.?\s*(\d+)\b", re.I)
SUSPEND = re.compile(r"\bsuspend(?:ing)? (?:the )?rules\b|under suspension\b", re.I)
POST = re.compile(r"\b(?:concur|agree) (?:in |to |with )?(?:an amendment to |an amendment in |"
                  r"amendments to )?(?:the )?Senate\b|(?:agree to|adopt) (?:the )?conference report", re.I)
PROCEDURAL = re.compile(r"\b(?:instruct conferees|recommit|disagree|insist|request a conference"
                        r"|that the committee rise|lay on the table|enrollment correction)\b", re.I)
DEEMED = re.compile(r"(?:house (?:has |is considered to have )?(?:passed|agreed|concurred|adopted)"
                    r"|(?:bill|measure) (?:is |was |shall be )?(?:considered |deemed )?(?:as )?passed"
                    r"|(?:considered|deemed) to have (?:passed|agreed|concurred))", re.I)
HOUSE_EVENT = frozenset(("Floor", "ResolvingDifferences"))
RESULT = re.compile(r"\b(failed|rejected|not agreed to|passed|agreed to|adopted)\b", re.I)


def precedes(first, second):
    """Strict chronological evidence only. Never use the item index to break a tie."""
    if first["dt"] != second["dt"]:
        return (first["dt"] < second["dt"]) if first["dt"] and second["dt"] else None
    if first["tm"] and second["tm"] and first["tm"] != second["tm"]:
        return first["tm"] < second["tm"]
    return None


def time_key(e):
    return e["dt"], e["tm"], -e["i"]


def ordered(events):
    """Use document order within a partially timed day solely to assemble candidates."""
    days = defaultdict(list)
    for e in events:
        days[e["dt"]].append(e)
    for day in sorted(days):
        part = days[day]
        if all(e["tm"] for e in part):
            yield from sorted(part, key=time_key)
        else:
            yield from sorted(part, key=lambda e: -e["i"])


def house(e):
    return e["src"] == "2" and "senate" not in e["org"].lower()


def rule_id(text):
    matched = RULE.search(text)
    return matched[1] if matched else ""


def phase(text):
    if "conference report" in text.lower():
        return "conference"
    if re.search(r"\bSenate (?:amendment|bill)", text, re.I):
        if re.search(r"with (?:an? |further )?amendment|as amended|amendments? to the Senate", text, re.I):
            return "concur_amended"
        return "concur"
    return "passage"


def procedure(text):
    if SUSPEND.search(text):
        return "suspension"
    if rule_id(text):
        return "special"
    if re.search("unanimous consent|without objection", text, re.I):
        return "consent"
    if re.search("previous (?:special )?order|prior order", text, re.I):
        return "prior_order"
    return "other"


def result(e):
    """Require an explicit disposition. Do not infer passage from a later stage."""
    status = RESULT.findall(e["text"].split(" (consideration:")[0])
    if not status:
        return "open"
    return "failed" if status[-1].lower() in ("failed", "rejected", "not agreed to") else "passed"


def mode(e):
    if e["votes"] or re.search(r"\bRoll No\.?\s*\d+|recorded vote|yeas and nays", e["text"], re.I):
        return "recorded"
    if re.search(r"\bvoice vote\b", e["text"], re.I):
        return "voice"
    if re.search(r"unanimous consent|without objection", e["text"], re.I):
        return "consent"
    return "unknown"


def role(e):
    """Code the positive evidence for a question; mentions are never enough."""
    t, k = e["text"], e["code"]
    if not house(e):
        return "outside_house"
    if k in ("H1L210", "H1L220") or re.match(r"^(?:Rules Committee Resolution|Rule |"
                                            r"The rule provides|Pursuant to .*, the Clerk)", t, re.I):
        return "authority"
    if k == "H1B000" or (rule_id(t) and DEEMED.search(t) and not t.startswith("On ")):
        return "indirect" if DEEMED.search(t) and not PROCEDURAL.search(t) else "other_business"
    if k == "H30000":
        if re.search(r"unfinished business|further consideration|resumed", t, re.I):
            return "continuation"
        return "consideration" if t.lower().startswith("considered") else "review"
    if k in ("H37210", "H37220", "H40142") or re.match(r"^(?:POSTPONED|PROCEEDINGS POSTPONED)", t):
        return "postponed"
    if k == "H30300" and SUSPEND.search(t) and re.search(r"\bpass\b", t, re.I):
        return "motion"
    if k in ("H37100", "H37300") or re.match(r"^On (?:passage|motion to suspend the rules and pass)\b", t, re.I):
        return "decision"
    if re.match(r"^(DEBATE|POINT OF ORDER|AMENDMENT|The previous question|ORDER OF PROCEDURE)", t, re.I):
        return "debate"
    if PROCEDURAL.search(t):
        return "other_business"
    if re.search(r"\b(?:moved|asked unanimous consent|moves)\b", t, re.I) and (
            POST.search(t) or re.search(r"\bpass (?:the |this )?(?:bill|measure|H\.R\.)", t, re.I)):
        return "request" if "asked unanimous consent" in t.lower() else "motion"
    if re.match(r"^On (?:motion|agreeing|adoption)", t, re.I) and (
            POST.search(t) or re.search(r"\bconference report\b", t, re.I)):
        return "decision"
    if re.search(r"(?:^Passed House|^Passed without|^Passed by|^On passage of|^The House passed"
                 r"|^The House agreed to the Senate|^The House concurred)", t, re.I):
        return "decision"
    if re.search(r"withdrawn|withdrew", t, re.I) and re.search("pass|suspend|concur", t, re.I):
        return "withdrawal"
    if re.search(r"\b(?:suspension|suspend|passed|concur|passage|Senate amendment|conference report"
                 r"|unanimous consent)\b", t, re.I) and e["typ"] in HOUSE_EVENT:
        return "review"
    return "other_business"


@dataclass
class Attempt:
    bill: str
    phase: str
    route: str
    start: dict
    rule: str = ""
    end: dict | None = None
    outcome: str = "open"
    vote_mode: str = ""
    support: list = field(default_factory=list)
    flags: set = field(default_factory=set)

    def add(self, e):
        if not self.support or e["i"] != self.support[-1]["i"]:
            self.support.append(e)
        if self.route == "other" and procedure(e["text"]) != "other":
            self.route = procedure(e["text"])
        if not self.rule:
            self.rule = rule_id(e["text"])
        if phase(e["text"]) == "concur_amended" and self.phase == "concur":
            self.phase = "concur_amended"

    def close(self, e):
        self.add(e)
        self.end, self.outcome, self.vote_mode = e, result(e), mode(e)
        if self.start["i"] != e["i"] and precedes(self.start, e) is not True:
            self.flags.add("within_attempt_order")
        if self.outcome == "open":
            self.flags.add("decision_unclear")
        if self.route == "other" and self.vote_mode == "consent":
            self.route = "consent"
        if self.route == "suspension" and not SUSPEND.search(e["text"]):
            self.flags.add("question_mismatch")
        if self.vote_mode == "unknown":
            self.flags.add("mode_unknown")


def classify(record):
    """Return direct candidates and a separate queue for linkage and second-pass review."""
    bill = record["bill"]
    attempts, queue = [], []
    current = request = None
    events = [e for e in record["events"] if house(e) and e["typ"] in HOUSE_EVENT]
    for e in ordered(events):
        action = role(e)
        if action in ("review", "indirect", "authority"):
            queue.append((action, e))
            continue
        if action == "request":
            request = e
            queue.append((action, e))
            continue
        if action in ("motion", "consideration", "decision"):
            q = phase(e["text"])
            route = procedure(e["text"])
            if current and (action == "motion" or q.split("_")[0] != current.phase.split("_")[0]):
                current.flags.add("new_question_without_disposition")
                current = None
            if current is None:
                start = request if request and action == "decision" and request["dt"] == e["dt"] and (
                    phase(request["text"]) == q and mode(e) == "consent") else e
                current = Attempt(bill, q, procedure(start["text"]), start)
                current.add(start)
                if start == e and action == "decision":
                    current.flags.add("decision_only")
                attempts.append(current)
            elif action == "consideration" and route != "other" and current.route not in (route, "other"):
                current.flags.add("incompatible_procedures")
            current.add(e)
            request = None
            if action == "decision":
                current.close(e)
                current = None
        elif action == "debate" and current and re.match(
                r"^DEBATE - Pursuant to (?:the provisions of )?H\.\s*Res\.", e["text"], re.I):
            # This can name the authority for an existing motion (e.g. 116 H.R. 3055).
            # It cannot open an attempt or import a suspension from a rule summary.
            if not current.rule and current.route == "other":
                current.rule = rule_id(e["text"])
                current.route = "special"
                current.support.append(e)
        elif action == "withdrawal" and current:
            current.add(e)
            current.end, current.outcome, current.vote_mode = e, "withdrawn", "none"
            current = None
        elif action in ("postponed", "continuation"):
            if current:
                current.add(e)
            elif action == "continuation":
                queue.append(("orphan_continuation", e))
    for a, nxt in zip(attempts, attempts[1:]):
        if precedes(a.end or a.start, nxt.start) is not True:
            a.flags.add("between_attempt_order")
            nxt.flags.add("between_attempt_order")
    return attempts, queue
