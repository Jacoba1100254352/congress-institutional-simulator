"""Only invented records for validating the prospective interface."""
from datetime import timedelta
import unittest

from prospective import CLOSE, FIRST_SNAPSHOT, SEAL, TRAINING, profiles, run
from sources import digest, load


class ProspectiveTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = list(load(TRAINING))
        cls.ids = [f"120-hr-{i}" for i in (100001, 100002, 100003)]
        cls.units = profiles([dict(bill_id=k, introduced_date="2027-03-15", sponsor_party="D")
                              for k in cls.ids], "R")
        cls.targets = [dict(bill_id=k, first=r) for k, r in zip(cls.ids, ["no_direct", "other", "special"])]

    def test_sealed_training_and_closure(self):
        self.assertEqual(digest(TRAINING), SEAL)
        self.assertEqual(FIRST_SNAPSHOT-CLOSE, timedelta(days=90))

    def test_holdout(self):
        actual = run(self.units, self.targets, self.data)
        self.assertEqual(actual["eligible"], 2)
        self.assertEqual(actual["observed"], (1, 0, 1))
        self.assertEqual(self.units[self.ids[0]]["cell"], "minority.1")
        changed = [dict(r) for r in self.targets]
        changed[-1]["first"] = "suspension"
        self.assertEqual(actual["forecast"], run(self.units, changed, self.data)["forecast"])

    def test_blocks_missing_ambiguous_and_repeated(self):
        for targets in (self.targets[:2], self.targets+self.targets[:1],
                        self.targets[:2]+[dict(bill_id=self.ids[2], first="ambiguous")]):
            with self.assertRaises(ValueError):
                run(self.units, targets, self.data)


if __name__ == "__main__":
    unittest.main()
