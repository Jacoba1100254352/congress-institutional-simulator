import unittest

from amendment_votes import local_matches, question


class TestAmendmentVotes(unittest.TestCase):
    def test_questions(self):
        def select(text):
            return question(dict(subject="116-hr-3877",question=text))
        self.assertTrue(select("On Agreeing to the Amendment"))
        self.assertTrue(select("On Agreeing to the Massie of Kentucky Amendment to the Title"))
        self.assertFalse(select("On Motion to Suspend the Rules and Pass, as Amended"))
        self.assertFalse(select("On Agreeing to the Conference Report"))
        self.assertFalse(question(dict(subject="118-hres-383",question="On Agreeing to the Amendment")))

    def test_de_novo_and_two_dates(self):
        def event(roll,num,index,stage,day="d1"):
            return dict(bill_id="118-hr-1",hamdt_id=index,day=day,roll=roll,reported_index=index,
                        clerk_number=num,stage=stage,result="Failed" if roll in ("r1","r3") else "Agreed to")
        items=[event("r1","17","017","committee_before_de_novo"),
               event("r2","17","017","house_de_novo"),
               event("r3","18","019","final_action"),event("r4","19","020","final_action","d2"),
               event("r5","21","","final_action")]
        trial=list(local_matches(items))
        self.assertEqual(len(trial),8)
        self.assertEqual([r["status"] for r in trial[:4]],["ambiguous","wrong","no_match","missing_input"])
        self.assertEqual(trial[0]["candidates"],"r1|r2")
        self.assertEqual(trial[1]["result_differs"],1)
        self.assertEqual(trial[5]["status"],"no_match")
