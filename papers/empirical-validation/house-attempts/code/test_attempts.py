"""Offline invariants for the draw, reviewed dispositions, linkage and tie handling."""
from collections import Counter, defaultdict
from pathlib import Path
import unittest

from attempts import classify, precedes, role
from primary import verify_clerk
from retry_text import compare
from sources import DATA, cohort, frame, load, rows


def event(code, text, i=0, tm="", src="2", day="2021-05-12", org="House floor actions"):
    return dict(code=code, text=text, i=i, tm=tm, dt=day, src=src, org=org, typ="Floor", votes=[])


def apply(*events):
    return classify(dict(bill="117-hr-100", events=events))[0]


class CodingTests(unittest.TestCase):
    def test_authority_debate_and_amendment_cannot_open_passage(self):
        self.assertFalse(apply(
            event("H1L210", "Rule provides for suspension of the rules on Thursday."),
            event("H1L220", "Rule H. Res. 23 passed House."),
            event("H8D000", "DEBATE - The House proceeded with debate under suspension."),
            event("H8D000", "On agreeing to the amendment Agreed to by voice vote."),
            event("H41610", "On motion that the House instruct conferees Agreed to by voice vote."),
            event("H36110", "On motion to recommit Failed by voice vote.")))

    def test_no_senate_or_duplicate_library_summary(self):
        for src, org in [("", "Senate"), ("2", "Senate"), ("9", "Library of Congress")]:
            self.assertFalse(apply(event("H37300", "On motion to suspend the rules and pass the bill Failed.",
                                         src=src, org=org)))

    def test_continuations_and_retry(self):
        a, b = apply(event("H30300", "A member moved to suspend the rules and pass the bill.", i=6),
                     event("H30000", "Considered under suspension of the rules.", i=5),
                     event("H37210", "Further proceedings postponed.", i=4),
                     event("H30000", "Considered as unfinished business.", i=3),
                     event("H37300", "On motion to suspend the rules and pass the bill Failed by voice vote.", i=2),
                     event("H30000", "Considered under the provisions of rule H. Res. 44.", i=1),
                     event("H37100", "On passage Passed by voice vote."))
        self.assertEqual((a.route, a.outcome, len(a.support)), ("suspension", "failed", 5))
        self.assertEqual((b.route, b.rule, b.vote_mode), ("special", "44", "voice"))
        self.assertIn("between_attempt_order", a.flags)
        self.assertIsNone(precedes(a.end, b.start))

    def test_consent_request_and_text_change(self):
        request = event("H8D000", "A member asked unanimous consent to agree to the Senate amendment. "
                                  "A member objected.")
        self.assertEqual(role(request), "request")
        self.assertFalse(apply(request))
        a, = apply(event("H40150", "A member moved that the House concur with an amendment to "
                                   "the Senate amendment.", i=1),
                   event("H41610", "On motion that the House agree with an amendment to the Senate "
                                   "amendment Agreed to by voice vote."))
        self.assertEqual((a.phase, a.outcome), ("concur_amended", "passed"))

    def test_deeming_requires_external_evidence(self):
        self.assertFalse(apply(event("H1B000", "Pursuant to H. Res. 2, the House agreed to the Senate amendment.")))
        self.assertEqual(role(event("H1B000", "Pursuant to H. Con. Res. 4, enrollment corrections were made.")),
                         "other_business")

    def test_clock_ties_are_not_sequence(self):
        a = event("A", "a", tm="12:01:00", i=3)
        self.assertIsNone(precedes(a, event("B", "b", tm="12:01:00")))
        self.assertIsNone(precedes(a, event("B", "b")))
        self.assertTrue(precedes(a, event("B", "b", tm="12:02:00")))

    def test_exact_two_thirds_ignores_present(self):
        key = dict(bill_id="116-hr-92", rule="suspension", decision_date="2019-05-07",
                   phase="passage", outcome="passed")
        vote = dict(subject=key["bill_id"], date=key["decision_date"], question="On Motion to Suspend and Pass",
                    yes="200", no="100", present="7", result="Passed")
        verify_clerk(vote, key)
        with self.assertRaises(ValueError):
            verify_clerk(dict(vote, yes="199"), key)
        with self.assertRaises(ValueError):
            verify_clerk(dict(vote, subject="116-hres-92"), key)


class ReviewedCases(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.panel = frame()
        cls.sample = cohort(cls.panel)
        cls.reviewed = rows(DATA / "mixed-sources.csv")
        cls.recs = {b["bill"]: b for b in load(DATA / "review-histories.jsonl.gz")}

    def test_sample_and_sources(self):
        expected = {b for b, s in self.sample.items() if s != "negative_holdback"}
        self.assertEqual(set(self.recs), expected)
        self.assertEqual({r["bill_id"] for r in self.reviewed}, expected)
        self.assertEqual(len([r for r in self.sample.values() if r == "mixed_extra"]), 26)
        for b, rec in self.recs.items():
            self.assertEqual(rec["xml"], self.panel[b]["source_xml_sha256"])
            self.assertEqual(rec["history"], self.panel[b]["actions_sha256"])
            self.assertEqual(rec["count"], len(rec["events"]))
        rows_first = [d for d in self.reviewed if d["sample"] != "mixed_extra"]
        self.assertEqual(rows_first, rows(DATA / "pilot-sources.csv"))

    def test_every_reviewed_direct_question(self):
        by_bill = defaultdict(list)
        for k in self.reviewed:
            if k["phase"] != "none" and not k["phase"].startswith("deemed"):
                by_bill[k["bill_id"]].append(k)
        for b, record in self.recs.items():
            actual, _ = classify(record)
            self.assertEqual(len(actual), len(by_bill[b]), b)
            for a, k in zip(actual, by_bill[b]):
                self.assertEqual((a.phase, a.rule or a.route, a.end["dt"], a.outcome),
                                 (k["phase"], k["rule"], k["decision_date"], k["outcome"]), b)
                self.assertEqual(a.end["votes"][0].split(":")[-1] if a.end["votes"] else a.vote_mode,
                                 k["roll"], b)
                self.assertFalse(a.flags, b)

    def test_carrier_versus_bill(self):
        b = self.recs["118-hr-4366"]
        a, q = classify(b)
        self.assertEqual(len(a), 1)
        self.assertEqual([(e["i"], e["code"]) for r, e in q if r == "indirect"], [(27, "H1B000")])
        self.assertEqual(role(b["events"][30]), "outside_house")
        k = next(k for k in self.reviewed if k["phase"].startswith("deemed"))
        self.assertEqual((k["vote_subject"], k["roll"], k["clause"]), ("118-hres-1061", "64", "1"))
        self.assertEqual((k["clerk_yes"], k["clerk_no"]), ("339", "85"))

    def test_text_and_failure_fixture(self):
        pairs = compare(load(DATA / "retry-bodies.jsonl.gz"))
        self.assertEqual([p["bill_id"] for p in pairs if not p["equal_first_second"]], ["118-hr-9495"])
        self.assertEqual([{k: str(v) for k, v in p.items()} for p in pairs], rows(DATA / "retry-text.csv"))
        a, b = classify(self.recs["118-hr-9495"])[0]
        self.assertEqual((a.outcome, b.outcome, b.rule), ("failed", "passed", "1576"))
        self.assertEqual((a.end["dt"], b.end["dt"]), ("2024-11-12", "2024-11-21"))

    def test_extra_non_passage_business(self):
        a, q = classify(self.recs["116-hr-2157"])
        self.assertEqual(sum(t == "request" and "objected" in e["text"] for t, e in q), 3)
        self.assertEqual([t.phase for t in a], ["passage", "concur"])
        self.assertEqual(len(classify(self.recs["117-hr-4521"])[0]), 1)


if __name__ == "__main__":
    unittest.main()
