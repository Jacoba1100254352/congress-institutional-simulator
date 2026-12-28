import unittest

from reading import DATA, STUDY, by, compose, decision, reference


class Evidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = by(compose(DATA, STUDY/"results", STUDY/"corrected"), "key")

    def test_two_votes_and_a_change(self):
        a = self.rows["118-hr-9495@16.10"]
        b = self.rows[a["next_passage_key"]]
        self.assertEqual((a["bill_roll"], b["bill_roll"]), ("2024-458", "2024-477"))
        self.assertEqual((a["threshold"], b["threshold"]), ("two_thirds", "majority"))
        self.assertEqual((a["direct_yes"], b["direct_yes"]), ("256", "219"))
        self.assertEqual(a["comparison_results"], "changed_on_return")
        self.assertNotEqual(a["normalized_sha256"], b["normalized_sha256"])

    def test_indirect_subject(self):
        d = self.rows["118-hr-4366@27.27"]
        self.assertEqual((d["subject"], d["authority_votes"]), ("118-hres-1061", "2024-064"))
        self.assertEqual(d["decision_evidence"], "adoption_of_carrier")
        self.assertFalse(d["direct_yes"] or d["bill_roll"] or d["start_time"])
        self.assertEqual(d["start_precision"], "effect_only")

    def test_group_members_share_one_vote(self):
        groups = [r for r in self.rows.values() if r["scope"] == "collective"]
        self.assertEqual(len(groups), 174)
        self.assertEqual(len({r["collective_roll"] for r in groups}), 17)
        self.assertTrue(all(not r["bill_roll"] and not r["direct_no"] for r in groups))

    def test_different_dates_and_incomplete_evidence(self):
        after_midnight = {r["bill_id"] for r in self.rows.values() if r["end_day"] != r["closing_record_day"]}
        self.assertEqual(after_midnight, {"116-hr-6160", "116-hr-6201", "117-hr-1319"})
        unverified = [r for r in self.rows.values() if r["text_evidence"] == "motion_body_unverified"]
        self.assertEqual(len(unverified), 10)
        self.assertTrue(all(r["reports_on_orders"] and r["listed_package"] and not r["published_output"]
                            and not r["normalized_sha256"] for r in unverified))

    def test_future_output_is_not_an_input(self):
        r = dict(key="x", phase="passage", start_day="2024-02-02")
        h = dict(versions=[["2024-02-03", "Reported in House", ["rh"]],
                           ["2024-02-02", "Engrossed in House", ["eh"]]])
        self.assertEqual(reference(r, h)[-1], "no_prior_listing")
        h["versions"].append(["2024-02-02", "Introduced in House", ["ih"]])
        self.assertEqual(reference(r, h)[2:], ("ih", "day_tie"))

    def test_wrong_roll_subject(self):
        r = dict(key="X", bill_id="X", subject="X", bill_roll="V", scope="individual")
        with self.assertRaises(ValueError):
            decision(r, {"V": dict(group="direct", actual_subject="Y")}, {})


if __name__ == "__main__":
    unittest.main()
