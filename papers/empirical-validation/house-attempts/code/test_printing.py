"""Text and source guards. A printed difference is never a new attempt on its own."""

import unittest
from collections import Counter, defaultdict

from correction_text import verify as corrections
from editions import check as earlier
from posted_text import posted_body
from printing import CORRECTED, DEST, comparison, normal, segments
from record_bodies import group_boundary
from sources import load, rows


class SourceChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.motions = list(load(DEST / "motions.jsonl.gz"))
        cls.published = {r["bill_id"]: r for r in load(DEST / "engrossed.jsonl.gz")}
        cls.weekly = rows(CORRECTED / "posted-comparisons.csv")
        cls.printed = {
            (r["bill_id"], r["scope"]): r["body"] for r in cls.motions if r["outcome"] != "withdrawn"
        }

    def test_scope(self):
        self.assertEqual(len(self.motions), 1973)
        self.assertEqual(len(self.published), 1778)
        self.assertEqual(
            Counter(x["outcome"] for x in self.motions if x["scope"] == "individual"),
            {"passed": 1606, "failed": 19, "withdrawn": 4, "vacated": 172},
        )
        self.assertEqual(
            {b for b, r in self.published.items() if r["partial_html_sha256"]},
            {"117-hr-5961", "117-hr-5982", "118-hr-7339"},
        )
        # Count independently of the comparison generator.
        self.assertEqual(
            sum(normal(self.printed[b, "individual"]) == normal(r["body"]) for b, r in self.published.items()),
            1476,
        )
        self.assertEqual(
            {
                b
                for (b, g), v in self.printed.items()
                if g == "collective" and normal(v) != normal(self.printed[b, "individual"])
            },
            {"117-hr-2471", "117-hr-1877"},
        )
        self.assertEqual(sum(x["publication"] == "unlinked:Engrossed in House" for x in self.motions), 10)

    def test_typography_never_changes_primary(self):
        self.assertEqual(comparison("Two years in § 3", "2 years in Sec. 3"), "secondary_only")
        self.assertEqual(comparison("May consult", "shall consult"), "residual")
        self.assertEqual(comparison("1.5", "15"), "match")  # documented limitation
        marker = "Ending text.\n‘‘PART C—POLICY’’."
        self.assertEqual(group_boundary(marker + "\nf\nOTHER DRAFT OF\n2020"), marker)
        self.assertEqual(posted_body(" \f \n", "11"), ("", "image_only"))
        self.assertEqual(posted_body("H.R. 15\nBe it enacted", "16"), ("", "check_identifier"))
        for left, right in (
            ("a", "b"),
            ("abc", ""),
            ("", "abc"),
            ("agree", "agree"),
            ("ab" + "c" * 6500 + "x", "ab" + "z" * 22 + "c" * 6500 + "x"),
        ):
            m = n = 0
            for i, j, x, y in segments(left, right):
                self.assertTrue(x or y)
                self.assertEqual((left[i : i + len(x)], right[j : j + len(y)]), (x, y))
                self.assertEqual(left[m:i], right[n:j])
                m, n = i + len(x), j + len(y)
            self.assertEqual(left[m:], right[n:])

    def test_suspension_does_not_entail_a_single_text(self):
        b = "117-hr-1877"
        self.assertIn("administratormayconsult", normal(self.printed[b, "individual"]))
        self.assertIn("administratorshallconsult", normal(self.printed[b, "collective"]))
        self.assertIn("administratormayconsult", normal(self.published[b]["body"]))
        copies = {r["role"]: r for r in self.weekly if r["bill_id"] == b}
        self.assertEqual(copies["weekly"]["to_motion"], "match")
        self.assertEqual(copies["introduced"]["to_collective"], "match")
        self.assertEqual(copies["eh_pdf"]["to_eh"], "match")
        self.assertEqual(copies["eh_pdf"]["to_motion"], "secondary_only")

    def test_published_and_printed_disagree_in_two_dated_editions(self):
        old = list(earlier(DEST))
        self.assertEqual(sum(bool(x["sha256"]) for x in old), 42)
        leads = {
            r["bill_id"]
            for r in old
            if r["earlier_stamp"]
            and r["listed_motion"] == "match"
            and r["listed_engrossed"] == "residual"
            and r["candidate_engrossed"] == "match"
        }
        self.assertEqual(leads, {"116-hr-4764", "117-hr-935"})
        for b, changed, original in (
            ("116-hr-4764", "projectedworkforce", "extramuralstemcellprograms"),
            ("117-hr-935", "endingdecember312021", "endingdecember312020"),
        ):
            original_motion = normal(self.printed[b, "individual"])
            later = normal(self.published[b]["body"])
            self.assertIn(changed, original_motion)
            self.assertNotIn(original, original_motion)
            self.assertIn(original, later)
            self.assertTrue(
                any(r["bill_id"] == b and r["role"] == "eh_pdf" and r["to_eh"] == "match" for r in self.weekly)
            )

    def test_posting_coverage_and_qualifications(self):
        q = defaultdict(list)
        for row in self.weekly:
            if row["role"] == "weekly":
                q[row["key"]].append(row)
        self.assertEqual(len(q), 139)
        self.assertEqual(sum(len(xs) == 2 for xs in q.values()), 6)
        self.assertEqual(
            sum(
                any(x["to_motion"] == "match" and x["mode"] != "after_enacting_clause" for x in xs)
                for xs in q.values()
            ),
            116,
        )
        self.assertEqual(
            {r["bill_id"] for rows in q.values() for r in rows if r["mode"] == "image_only"}, {"117-hr-8956"}
        )
        self.assertEqual(
            {r["bill_id"] for rows in q.values() for r in rows if r["mode"] == "after_enacting_clause"},
            {"118-hr-7024"},
        )
        self.assertEqual(sum(r["matches_engr"] for r in corrections(DEST)), 5)
