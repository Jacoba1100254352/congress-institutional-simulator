"""Distinguish the order of the business from headings, dates and mentions."""
from collections import Counter
import unittest

from same_day import consent, discharge_basis, journal_check, reconcile, report_check


class SameDay(unittest.TestCase):
    def test_disposition_follows_consideration(self):
        body = ("unanimous consent to have the committee discharged from further consideration "
                "of (h.r. 1) and for immediate consideration. there was no objection. "
                "the earlier law passed in july. the bill was read the third time, and passed.")
        offsets = consent(body, 1)
        self.assertEqual(offsets[-1], body.index("third time"))
        self.assertEqual(discharge_basis(offsets, ""), "consent_discharge")
        for alteration in [body.replace("there was no objection", "i object"),
                           body.replace("discharged", "excused"),
                           body.replace("third time, and passed", "third time"),
                           body.replace("the bill was", "(h.r. 2) was"),
                           body.replace("h.r. 1", "h.r. 10")]:
            with self.assertRaises(ValueError):
                consent(alteration, 1)

    def test_a_laying_before_the_house_needs_separate_proof(self):
        self.assertEqual(discharge_basis((-1, 10, 20, 30), "discharged_then_considered"),
                         "journal_discharge")
        for offsets, evidence in [((-1, 10, 20, 30), "call_under_rule"),
                                  ((5, 10, 30, 30), "discharged_then_considered"),
                                  ((13, 10, 20, 30), "")]:
            with self.assertRaises(ValueError):
                discharge_basis(offsets, evidence)

    def test_running_header_is_not_a_discharge(self):
        excerpt = ("t49.4 continued. t49.4 by unanimous consent the committee was discharged "
                   "from (h.r. 6322). the bill was considered. t49.5 adjournment")
        self.assertEqual(journal_check(excerpt, 6322, "49.4", "consent"), "discharged_then_considered")
        with self.assertRaises(ValueError):
            journal_check(excerpt.replace("the bill was", "t49.5 the bill was"), 6322, "49.4", "consent")

    def test_earlier_vote_and_filing_are_separate(self):
        text = "may 2, 2019. h.r. 1 reported favorably by voice vote."
        report_check(text, 1, "2019-05-02")
        with self.assertRaises(ValueError):
            report_check(text, 1, "2019-05-03")
        with self.assertRaises(ValueError):
            report_check(text.replace("h.r. 1", "h.r. 10"), 1, "2019-05-02")

    def test_complete_clock_only_population(self):
        proof, dates = reconcile()
        ties = {r["bill_id"] for r in dates if r["access_order"] == "unknown_order"}
        self.assertEqual({r["bill_id"] for r in proof}, ties)
        self.assertEqual(Counter(r["decision"] for r in proof),
                         Counter(consent_discharge=27, journal_discharge=1,
                                 filing_time_unknown=4, rule_no_explicit_discharge=1))
        self.assertEqual(sum(bool(x["journal_section"]) for x in proof), 31)
        self.assertFalse(any(r["earlier_vote"] and r["later_action"] for r in proof))
        self.assertEqual(Counter(x["bill_id"][:3] for x in proof if x["later_action"]),
                         {"116": 24, "117": 3, "118": 1})


if __name__ == "__main__":
    unittest.main()
