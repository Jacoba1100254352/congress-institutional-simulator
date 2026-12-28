"""Check motion identity, vote tests, forward links, and reverse exclusions."""
import unittest

from rolls import DATA, expected, load, residual, roll_frame, rows


class MotionCheck(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.links = roll_frame(load(DATA / "house-histories.jsonl.gz"), load(DATA / "resolution-histories.jsonl.gz"),
                               rows(DATA / "collective-rolls.csv"))

    def test_suspension(self):
        # Yes = 2*no is sufficient, and present votes do not change the calculation.
        t = dict(group="direct", actual_subject="116-hr-8", decision_day="2019-02-01",
                 question_kind="passage", suspension=1, success=1)
        v = dict(subject="116-hr-8", question="On Motion to Suspend the Rules and Pass",
                 result="Passed", yes=200, no=100, present=47, date="2019-02-01")
        expected(t, v, "example", "fixture")
        for fields in (dict(yes=199), dict(subject="116-hres-8"), dict(date="2019-02-02"),
                       dict(question="On Passage"), dict(question="On Motion to Suspend the Rules and Concur")):
            with self.assertRaises(ValueError):
                expected(t, dict(v, **fields), "example", "fixture")
        with self.assertRaises(ValueError):
            expected(dict(t, suspension=0), dict(v, yes=100, question="On Passage"), "example", "fixture")

    def test_reverse_candidates(self):
        for question, code in (("On Passage", "unlinked_other"),
                               ("On agreeing to the amendment", "amendment"),
                               ("On motion to recommit", "unlinked_recommit"),
                               ("On Passage, Objections of the President to the Contrary Notwithstanding", "override"),
                               ("On motion to concur in the Senate amendment", "unlinked_other")):
            self.assertEqual(residual(dict(question=question, subject="117-hr-1")), code)
        self.assertEqual(residual(dict(question="On Motion to Suspend the Rules and Pass Certain Bills",
                                       subject="")), "unlinked_group")

    def test_shared_date_different_membership(self):
        a, b = [self.links[2022, n] for n in (495, 496)]
        self.assertEqual(a["decision_day"], b["decision_day"])
        self.assertEqual(a["actual_subject"], "multiple_measures")
        self.assertEqual(a["focal_bills"].split("|"), ["117-hr-"+s for s in ("4601", "4772", "5943", "7158")])
        self.assertEqual(b["focal_bills"].split("|"), ["117-hr-"+s for s in ("4899", "8203", "9308")])

    def test_carrier_and_recommit_identity(self):
        x = self.links[2024, 64]
        self.assertEqual((x["group"], x["actual_subject"], x["suspension"]),
                         ("authority", "118-hres-1061", 1))
        self.assertIn("118-hr-4366", x["focal_bills"].split("|"))
        self.assertEqual(self.links[2024, 175]["question_kind"], "recommit")
        self.assertEqual(self.links[2019, 98]["question_kind"], "recommit_with_instructions")

    def test_known_exceptions(self):
        self.assertEqual(self.links[2020, 240]["actual_subject"], "116-hr-8900")
        self.assertEqual(self.links[2020, 240]["suspension"], 1)
        self.assertEqual(sum(t["group"] == "direct" for t in self.links.values()), 953)
        self.assertEqual(sum(t["group"] == "collective" for t in self.links.values()), 17)


if __name__ == "__main__":
    unittest.main()
