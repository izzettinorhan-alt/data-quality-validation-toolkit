import unittest
from fractions import Fraction as F
from measurement import coverage, wilson, numeric_profile, budget

class MeasurementTests(unittest.TestCase):
    def test_overlap(self):
        c=coverage([1,2,3,4,5],[1,2,2,4,9])
        self.assertEqual((c["expected"],c["observed"],c["matched"],c["missing"],c["unexpected"],c["coverage"]),(5,4,3,2,1,F(3,5)))
    def test_empty_expected(self):
        self.assertIsNone(coverage([], [1])["coverage"])
    def test_empty_observed(self):
        self.assertEqual(coverage([1],[])["coverage"], F(0))
    def test_full_sample_wilson(self):
        low, high=wilson(100,100)
        self.assertAlmostEqual(low,.9630065,places=6)
        self.assertAlmostEqual(high,1)
    def test_half_sample(self):
        low,high=wilson(50,100)
        self.assertAlmostEqual(low,1-high)
        self.assertAlmostEqual(low,.403832,places=6)
    def test_invalid_wilson(self):
        for good,n in [(0,0),(5,4),(-1,1)]:
            with self.assertRaises(ValueError):
                wilson(good,n)
    def test_profile(self):
        p=numeric_profile([10,12,12,14,100,None,"", "12",True,float("nan")])
        self.assertEqual(p,{"missing":2,"invalid":3,"valid":5,"total":10,"min":10,"max":100,"median":12,"mad":2})
    def test_all_rejected(self):
        p=numeric_profile([None,"x"])
        self.assertIsNone(p["median"])
        self.assertEqual(p["total"],2)
    def test_zero(self):
        p=numeric_profile([0,0])
        self.assertEqual(p["mad"],0)
    def test_no_budget_population(self):
        self.assertEqual(budget(0,0,0,F(99,100))["status"],"UNKNOWN")
    def test_budget_exact(self):
        b=budget(990,8,2,F(99,100))
        self.assertEqual((b["sli"],b["allowance"],b["consumed"],b["remaining"],b["status"]),(F(99,100),10,10,0,"PASS"))
    def test_budget_fail(self):
        self.assertEqual(budget(989,8,3,F(99,100))["status"],"FAIL")
    def test_budget_fraction(self):
        b=budget(19,1,0,F(99,100))
        self.assertEqual((b["allowance"],b["remaining"]),(F(1,5),F(-4,5)))
    def test_budget_invalid(self):
        with self.assertRaises(ValueError):
            budget(-1,2,0,F(99,100))
    def test_zero_target(self):
        self.assertEqual(budget(0,1,0,F(0))["status"],"PASS")

if __name__=="__main__":
    unittest.main()
