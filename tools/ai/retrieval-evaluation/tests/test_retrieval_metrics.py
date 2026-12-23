import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from retrieval_metrics import score,distribution

class ScoreTests(unittest.TestCase):
    def test_default_scoring_and_negative_full_list(self):
        rows=[("ref1",["ref2","ref1","ref3","ref4"],20,10),
              ("ref5",["ref2","ref3","ref4","ref5"],30,20),
              ("",["ref2"],7,30),("",[],0,40)]
        self.assertEqual(score(rows),{"top3":1,"extra":5,"false_on_negative":1,"bytes":57,
                                      "median_ms":25,"p95_ms":40})
    def test_k_and_duplicate_rank_semantics(self):
        rows=[("a",["b","a","a"],5,1.23),("",["b"],2,2)]
        self.assertEqual(score(rows,k=1)["top1"],0)
        self.assertEqual(score(rows,k=2)["top2"],1)
        self.assertEqual(score(rows,k=3)["extra"],1)
    def test_distribution_nearest_rank_and_no_mutation(self):
        vals=list(reversed(range(1,21)))
        self.assertEqual(distribution(vals),{"median_ms":10.5,"p95_ms":19})
        self.assertEqual(vals,list(reversed(range(1,21))))
    def test_invalid(self):
        for rows in ([],[("x",[],True,2)],[("x",[],2,-1)],[("x",[],2,float("nan"))],
                     [("x",[1],2,5)],[(None,[],3,4)]):
            with self.assertRaises(ValueError): score(rows)
        with self.assertRaises(ValueError): score([("x",[],2,4)],k=0)

if __name__=="__main__": unittest.main()
