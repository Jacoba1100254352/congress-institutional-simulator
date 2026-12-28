"""Negative controls for page anchors and complete coverage of question-level dispositions."""
import unittest

from verbal import NUMBER, consent, voice_suspension
from sources import DATA, STUDY, rows


class VoiceTest(unittest.TestCase):
    def test_postponement_is_not_a_decision(self):
        prefix = "suspend the rules and pass the bill h.r. 1. the question was taken. "
        postponed = "two-thirds in the affirmative, the ayes have it. i demand a vote. postponed. "
        final = "two-thirds being in the affirmative, the rules were suspended and the bill was passed."
        for words in (postponed, postponed+final, "h.r. 2. "+final):
            t = prefix+words
            self.assertIsNone(voice_suspension(t, NUMBER.search(t), "passage"))
        t = prefix+final
        self.assertEqual(voice_suspension(t, NUMBER.search(t), "passage")[0], "suspension_voice")
        self.assertIsNone(voice_suspension(t, NUMBER.search(t), "concur"))

    def test_consent_requests(self):
        lead = "i ask unanimous consent to consider h.r. 15. "
        end = "there was no objection. the bill was read the third time, and passed."
        for words in ("i object. ", "the question is now h.r. 45. "):
            t = lead+words+end
            self.assertIsNone(consent(t, NUMBER.search(t), "passage"))
        self.assertIsNotNone(consent(lead+end, NUMBER.search(lead), "passage"))

    def test_all_unrecorded(self):
        ledger = rows(STUDY / "results/ledger.csv")
        need = {r["key"]:r for r in ledger if r["mode"] in ("voice","consent")
                and r["scope"] != "completion"}
        checks = rows(DATA / "unrecorded-checks.csv")
        records = {r["url"]:r for r in rows(DATA / "record-days.csv")}
        self.assertEqual(len(checks), 1126)
        self.assertEqual(set(need), {r["key"] for r in checks})
        for line in checks:
            r = need[line["key"]]
            self.assertEqual((line["bill_id"], line["phase"], line["procedure"]),
                             (r["bill_id"], r["phase"], r["path"]))
            for side in ("subject", "result"):
                u, page = line[side].split("#page=")
                record = records[u]
                self.assertEqual(record["sha256"], line[side+"_sha256"])
                self.assertEqual(record["package"], r["decision_record"])
                self.assertTrue(0 < int(page) <= int(record["pages"]))
                self.assertRegex(line[side+"_page"], "^H[0-9]+$")


if __name__ == "__main__":
    unittest.main()
