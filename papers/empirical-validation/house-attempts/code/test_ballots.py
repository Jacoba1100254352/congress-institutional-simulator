from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from ballots import positions, summarize, transitions
from sources import digest


class BallotTests(unittest.TestCase):
    def test_switches_stay_separate_from_turnover(self):
        first = dict(a="yea", b="nay", c="present", d="yea", e="not_voting", f="nay")
        last = dict(a="nay", b="yea", c="yea", e="yea", f="nay", g="yea")
        n = transitions(first, last)
        self.assertEqual(n.total(), 7)
        self.assertEqual((n["unlisted", "yea"], n["yea", "unlisted"]), (1, 1))
        self.assertEqual(summarize(n), dict(yea_both=0, nay_both=1, to_yea=1, to_nay=1,
                                           new_yea=3, lost_yea=1, net_switch=0,
                                           net_participation=2, binary_both=3))

    def test_roster_identity_and_margins(self):
        def ballot(i, v):
            return f'<recorded-vote><legislator name-id="{i}"/><vote>{v}</vote></recorded-vote>'

        with TemporaryDirectory() as folder:
            path = Path(folder)/"test.xml"
            def read(i, no):
                path.write_text("<root>"+ballot("A","Aye")+ballot(i,"No")+"</root>")
                return positions(path, dict(yes=1, no=no, present=0, sha256=digest(path), vote_id="test"))
            self.assertEqual(read("B", 1), {"A": "yea", "B":"nay"})
            for i, no in (("A",1), ("",1), ("B",2)):
                with self.assertRaises(ValueError):
                    read(i, no)
