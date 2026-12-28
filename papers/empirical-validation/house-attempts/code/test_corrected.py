"""Review guards for post-score corrections, especially same-day order."""
import unittest
from collections import Counter

from check_corrected import audit, bounds, ordered
from corrected import ORIGINAL, CORRECTED
from renewals import ALONE, DAYS
from sources import rows


class Readback(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.units, cls.seq = audit(ORIGINAL, CORRECTED)

    def test_unresolved_requests_and_known_withdrawals(self):
        self.assertEqual(self.units["117-hr-18"]["access"], 0)
        self.assertEqual(len(self.seq[ALONE]), 1)
        for b in DAYS:
            r, first = self.units[b], self.seq[b][0]
            self.assertEqual((r["access"], r["passed"], r["returned"], r["at_risk"]),
                             (1, int(b != ALONE), None, None))
            self.assertEqual((first["outcome"], first["direct_yes"], first["direct_no"]), ("withdrawn", "", ""))
            if b != ALONE:
                second = self.seq[b][1]
                self.assertNotEqual(first["normalized_text_sha256"], second["normalized_text_sha256"])
                self.assertTrue(ordered(first, second))
                self.assertFalse(ordered(dict(first, later_passage_basis="clock"), second))
                self.assertFalse(ordered(first, dict(second, start_day="1990-01-01")))

    def test_clock_ties_require_a_legislative_basis(self):
        relationships = Counter()
        for seq in self.seq.values():
            for x, y in zip(seq, seq[1:]):
                if x["next_passage_key"] and x["end_day"] == y["start_day"]:
                    relationships[x["later_passage_basis"]] += 1
                    if x["later_passage_basis"] == "authority":
                        self.assertFalse(ordered(x, dict(y, rule_clauses="")))
                        self.assertFalse(ordered(dict(x, later_passage_basis="clock"), y))
                    if x["later_passage_basis"] == "clock":
                        self.assertFalse(ordered(x, dict(y, end_time=x["end_time"])))
        self.assertEqual(relationships, {"clock":169, "authority":3, "explicit_withdrawal_and_renewal":3})

    def test_chronology_and_failure_denominators(self):
        groups = {(r["cohort"], r["target"]): r for r in bounds(ORIGINAL, CORRECTED, self.units, self.seq)}
        for label, target, count, denom in (("116", "committee_to_visit", 526, 614),
                                             ("development", "committee_to_visit", 1057, 1177),
                                             ("118", "committee_to_visit", 585, 600),
                                             ("all", "return", 8, 23)):
            r = groups[label, target]
            self.assertEqual((r["numerator"], r["denominator"]), (count, denom))
        for x in groups.values():
            self.assertTrue(0 <= x["minimum"] <= x["observed"] <= x["maximum"] <= 1)

    def test_original_scores_preserved(self):
        first, revised = [rows(d/"aggregate-errors.csv") for d in (ORIGINAL, CORRECTED)]
        for x, y in zip(first, revised, strict=True):
            if x["outcome"] in {"old", "corrected", "return", "return_all"}:
                self.assertEqual(x, y)
        self.assertNotEqual(first, revised)


if __name__ == "__main__":
    unittest.main()
