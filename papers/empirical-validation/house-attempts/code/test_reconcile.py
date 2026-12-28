"""Regression tests for the documented census adjudications."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import unittest

from attempts import classify, precedes
from reconcile import DEEMED, episodes, gov_roll
from sources import DATA, RAW, cohort, digest, frame, load, rows


class CensusCheck(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.panel = frame()
        cls.records = {r["bill"]: r for r in load(DATA / "house-histories.jsonl.gz")}
        cls.seq = {k: episodes(r) for k, r in cls.records.items()}
        cls.questions = [q for ts in cls.seq.values() for q in ts]

    def test_second_senate_amendment_is_not_a_new_house_amendment(self):
        for b in ("117-hr-2617", "117-hr-4346"):
            deemed, new = self.seq[b][-2:]
            self.assertEqual((deemed.scope, deemed.study_phase), ("deemed", "concur_amended"))
            self.assertEqual((new.scope, new.study_phase), ("individual", "concur"))
            self.assertIn("Senate amendment to the House amendment", new.end["text"])

    def test_freeze(self):
        self.assertEqual(digest(Path(__file__).with_name("attempts.py")),
                         "db57d03a254b6be4846d02465020a96590980e14bf27078aef2e73d492c6e245")
        self.assertEqual(digest(RAW / "house_agenda_control.csv"),
                         "d801a86290d2eb7127736ef259a44847fe5d19acff2c4dd738d2f00ba0556f7b")
        for b, r in self.records.items():
            self.assertEqual((r["xml"], r["history"]), (self.panel[b]["source_xml_sha256"],
                                                        self.panel[b]["actions_sha256"]))
            self.assertEqual(len(r["events"]), len({e["i"] for e in r["events"]}))
        for b, label in cohort(self.panel).items():
            if label == "negative_holdback":
                self.assertFalse(self.seq.get(b))
        self.assertEqual({b for b, xs in self.seq.items() if xs},
                         {b for b, r in self.panel.items() if r["floor_considered"] == "1"})

    def test_original_decisions_survive(self):
        keys = rows(DATA / "mixed-sources.csv")
        for bill in {k["bill_id"] for k in keys}:
            expected = [k for k in keys if k["bill_id"] == bill and k["phase"] != "none"]
            actual = self.seq.get(bill, [])
            self.assertEqual(len(expected), len(actual), bill)
            for t, k in zip(actual, expected):
                self.assertEqual((t.date, t.outcome, t.study_phase, t.rules[0] if t.rules else t.path),
                                 (k["decision_date"], k["outcome"], k["phase"].removeprefix("deemed_"),
                                  k["rule"]), bill)
                if t.scope != "deemed" and k["roll"].isdigit():
                    self.assertEqual(gov_roll(t.end), (int(t.date[:4]), int(k["roll"])))

    def test_vacatur_and_shared_dispositions(self):
        batches = [t for t in self.questions if t.scope == "collective"]
        self.assertEqual(Counter(t.study_phase for t in batches), {"passage": 172, "concur": 2})
        for t in batches:
            xs = self.seq[t.bill]
            prev = xs[xs.index(t) - 1]
            self.assertEqual((prev.outcome, prev.rules, prev.study_phase), ("vacated", t.rules, t.study_phase))
            self.assertFalse(gov_roll(t.end))
        ex = self.seq["117-hr-397"]
        self.assertIsNone(precedes(ex[0].end, ex[1].start))
        self.assertIn("clock_tie_sequence_by_operative_clause", ex[1].notes)

    def test_recommittal_delays_and_divisions(self):
        self.assertEqual([x.outcome for x in self.seq["118-hr-2925"]], ["recommitted", "passed"])
        self.assertEqual(self.seq["118-hr-2670"][0].rules, ("582", "583"))
        self.assertEqual(self.seq["116-hr-2740"][0].rules, ("431", "436"))
        self.assertEqual(self.seq["117-hr-3684"][0].rules, ("504", "508"))
        self.assertEqual(self.seq["117-hr-5585"][0].rules, ("1191",))
        self.assertEqual([x.scope for x in self.seq["116-hr-133"]][-3:], ["division", "division", "completion"])
        self.assertEqual(self.seq["117-hr-3648"][0].outcome, "open")
        self.assertEqual(len(self.seq["118-hr-7888"]), 1)
        self.assertEqual(len(self.seq["116-hr-729"]), 1)
        self.assertEqual(len(self.seq["118-hr-5860"]), 1)
        self.assertEqual(len(self.seq["116-hr-1594"]), 1)

    def test_new_retry_and_indirect_links(self):
        first, last = self.seq["117-hr-6531"]
        self.assertEqual((first.outcome, last.rules, last.outcome), ("failed", ("1119",), "passed"))
        self.assertEqual((gov_roll(first.end), gov_roll(last.end)), ((2022, 163), (2022, 211)))
        self.assertEqual(Counter(x.scope for x in self.questions)["deemed"], len(DEEMED))
        self.assertEqual(self.seq["118-hr-815"][-1].scope, "deemed")
        self.assertEqual(self.seq["118-hr-815"][-1].study_phase, "concur_amended")
        self.assertFalse(any(t.vote_mode == "recorded" for t in self.questions if t.scope == "deemed"))


if __name__ == "__main__":
    unittest.main()
