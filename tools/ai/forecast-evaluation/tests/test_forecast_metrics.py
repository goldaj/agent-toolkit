import math
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
from paired_block import moving_block_interval
from ensemble_scores import empirical_crps,score_ensemble,mc_replicate_crps
from binary_scores import binary_scores

class BootstrapTests(unittest.TestCase):
    def test_constant_gain(self):
        r=moving_block_interval([.8]*120,block=20,resamples=300,seed=20)
        self.assertAlmostEqual(r["observed_mean_gain"],.8)
        for q in r["percentile_ci95"]: self.assertAlmostEqual(q,.8)
        self.assertTrue(r["cannot_fix_selection_leakage"])
    def test_reproducibility_and_parameter_guards(self):
        values=[math.sin(i) for i in range(40)]
        self.assertEqual(moving_block_interval(values,block=5,resamples=100,seed=1),moving_block_interval(values,block=5,resamples=100,seed=1))
        for kw in (dict(block=21),dict(block=0),dict(resamples=99),dict(seed=-1)):
            with self.assertRaises(ValueError): moving_block_interval(values,**kw)
    def test_malformed_gains(self):
        for v in ([],[1,2],[[1,2],[3,4]],[float("nan")]*50):
            with self.assertRaises(ValueError): moving_block_interval(v)

class EnsembleTests(unittest.TestCase):
    def test_constructed_coverage(self):
        r=score_ensemble(list(range(1,12)),6,5)
        self.assertEqual(r["median"],6)
        self.assertTrue(r["coverage50"] and r["coverage80"] and r["coverage90"])
        self.assertEqual(r["median_absolute_error"],0)
        self.assertEqual(r["persistence_absolute_error"],1)
        self.assertTrue(r["width90"]>=r["width80"]>=r["width50"])
    def test_far_outlier(self):
        r=score_ensemble([100,101,102,103,104,105],1000,98)
        self.assertFalse(r["coverage90"])
        self.assertGreater(r["crps_native_units"],0)
    def test_crps_direct_formula_and_scale(self):
        x=[10.,11.,12.,13.,14.]
        y=11.5
        direct=sum(abs(v-y) for v in x)/len(x)-sum(abs(v-w) for v in x for w in x)/(2*len(x)**2)
        self.assertAlmostEqual(empirical_crps(x,y),direct)
        self.assertAlmostEqual(empirical_crps([v*70 for v in x],y*70),direct*70)
    def test_mc_is_separate(self):
        groups=[[1,2,3],[2,3,4],[1,3,5]]
        r=mc_replicate_crps(groups,3)
        self.assertEqual(r["replicates"],3)
        self.assertGreaterEqual(r["mc_standard_error_across_independent_ensembles"],0)
        self.assertIn("not from forecast errors",r["warning"])
        with self.assertRaises(ValueError): mc_replicate_crps(groups[:2],3)
    def test_bad_values(self):
        for x in ([],[1],[1,float("nan")],[0,1],[-1,1]):
            with self.assertRaises(ValueError): score_ensemble(x,1,1)

class BinaryTests(unittest.TestCase):
    def test_perfect_reverse_and_ties(self):
        for rows,auc in (([(0,0),(1,1)],1), ([(0,1),(1,0)],0), ([(.5,0),(.5,1)],.5)):
            self.assertEqual(binary_scores(rows)["roc_auc"],auc)
        self.assertAlmostEqual(binary_scores([(.5,0),(.5,1)])["brier"],.25)
    def test_undefined_auc_not_zero(self):
        r=binary_scores([(.2,0),(.8,0)])
        self.assertIsNone(r["roc_auc"])
        self.assertEqual(r["negative_count"],2)
    def test_reject_invalid(self):
        for rows in ([],[(1.1,1)],[(.2,2)],[(float("nan"),0)],[(.5,True)],[[0.5]],[(False,0)]):
            with self.assertRaises(ValueError): binary_scores(rows)

if __name__=="__main__": unittest.main()
