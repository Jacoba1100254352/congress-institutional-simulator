"""Exercise denominators, pooled rates, branch decomposition and held-out label isolation."""
import unittest

from forecast import BINARY, FIRST, Rates, Sequence, counts, dist, error, one_reassignment
from outcomes import predictors


def row(cell="majority.1", first="special", result="passed", passed=1, returned=None):
    route = "mixed" if returned else first
    return dict(cell=cell, first=first, first_disposition=result, access=int(bool(first)), passed=passed,
                access_including_deemed=int(bool(first)), passed_including_deemed=passed, any_direct=route,
                any_passage=route, with_carrier=route, at_risk=int(returned is not None), returned=returned)


class ForecastTest(unittest.TestCase):
    def setUp(self):
        self.train = [row(), row(first="suspension", result="failed", returned=1),
                      row(first="suspension", result="failed", returned=0, passed=0),
                      row(first="special", result="nonfinal"), row(first="", result="", passed=0)]
        self.model = Sequence(self.train)

    def test_intro_boundary(self):
        self.assertEqual(predictors("117", "R", "2023-01-03"), "minority.4")
        self.assertEqual(predictors("118", "R", "2023-07-01"), "majority.2")
        self.assertEqual(predictors("116", "unknown", "2019-01-16"), "missing.1")
        self.assertEqual(predictors("116", "I", "2019-01-16"), "other.1")

    def test_failure_denominator(self):
        self.assertEqual(counts(self.train, "return"), (1, 1))
        self.train[1]["at_risk"] = 0
        self.assertEqual(counts(self.train, "return_all"), (1, 1))
        self.assertEqual(counts(self.train, "return"), (1, 0))
        self.assertIsNone(dist((0, 0)))

    def test_single_cell_reconstructs_marginals(self):
        for k in ("access", "passed", "first", "any_direct", "any_passage", "with_carrier"):
            expected = dist(counts(self.train, k))
            for x, y in zip(self.model.profile("majority.1")[k], expected):
                self.assertAlmostEqual(x, y)

    def test_prior_mass_and_sparse_routes(self):
        model = Rates([row(), row(cell="minority.1", passed=0)], "passed", BINARY, 5, True)
        self.assertEqual(model.predict("majority.1", "special"), (2.5/6, 3.5/6))
        self.assertEqual(model.predict("missing.4", "special"), (0.5, 0.5))
        self.assertEqual(model.predict("majority.1", "suspension"), (0.5, 0.5))
        self.assertIsNone(Rates([], "first", FIRST, 20).predict("majority.1"))

    def test_test_labels_excluded(self):
        tests = [row(), row(first="suspension", result="failed", returned=0, passed=0)]
        changed = [row(first="other", passed=0), row(first="special", result="nonfinal")]
        for name, weight in (("passed", "introductions"), ("first", "eligible"),
                             ("any_direct", "eligible"), ("any_direct", "predicted_access")):
            self.assertEqual(self.model.predict(tests, name, weight), self.model.predict(changed, name, weight))
        # Conditional return can use the first failed route but not a test recovery.
        self.assertEqual(self.model.predict(tests, "return", ""), (0.5, 0.5))
        self.assertIsNone(self.model.predict(changed, "return", ""))

    def test_zero_branch_and_single_change_bounds(self):
        model = Sequence([row()])
        self.assertAlmostEqual(model.profile("majority.1")["passed"][1], 1)
        self.assertIsNone(model.predict(self.train, "return", ""))
        self.assertAlmostEqual(error((0.3, 0.7), (0.6, 0.4)), 0.3)
        lo, hi = one_reassignment((1, 3), (0.5, 0.5))
        self.assertEqual((lo, hi), (0, 0.5))


if __name__ == "__main__":
    unittest.main()
