import unittest
from datetime import datetime, timezone, timedelta
from fractions import Fraction as F
from monitoring import arrival_report,distribution_distance,volume_change,robust_signal
UTC=timezone.utc
def t(h,m=0):return datetime(2026,1,1,h,m,tzinfo=UTC)

class MonitoringTests(unittest.TestCase):
    def test_time_partition(self):
        r=arrival_report([(t(10),t(11)),(t(10,59),t(12,1)),(t(11),t(11)),(t(10),t(13)),(t(10),t(9))],t(10),t(11),t(12),t(12,30))
        self.assertEqual(r,{"on_time":1,"late":1,"not_yet_observed":1,"outside":1,"invalid":1})
    def test_deadline_inclusive(self):
        self.assertEqual(arrival_report([(t(10),t(12))],t(10),t(11),t(12),t(12))["on_time"],1)
    def test_as_of(self):
        self.assertEqual(arrival_report([(t(10),t(12))],t(10),t(11),t(12),t(11))["not_yet_observed"],1)
    def test_naive(self):
        self.assertEqual(arrival_report([(datetime(2026,1,1,10),t(10))],t(10),t(11),t(12),t(12))["invalid"],1)
    def test_offset(self):
        e=datetime(2026,1,1,14,tzinfo=timezone(timedelta(hours=4)))
        self.assertEqual(arrival_report([(e,t(11))],t(10),t(11),t(12),t(12))["on_time"],1)
    def test_invalid_bounds(self):
        with self.assertRaises(ValueError):arrival_report([],t(11),t(10),t(12),t(12))
    def test_invalid_deadline(self):
        with self.assertRaises(ValueError):arrival_report([],t(10),t(12),t(11),t(12))
    def test_distance(self):
        self.assertEqual(distribution_distance(["A"]*8+["B"]*2,["A"]*2+["B"]*8),F(3,5))
    def test_disjoint(self):
        self.assertEqual(distribution_distance(["A"],["B"]),1)
    def test_same_proportions(self):
        self.assertEqual(distribution_distance(["A","B"],["A","B"]*3),0)
    def test_empty_distance(self):
        self.assertIsNone(distribution_distance([],["A"]))
    def test_union(self):
        self.assertEqual(distribution_distance(["A","B"],["B","C"]),F(1,2))
    def test_volume(self):
        self.assertEqual(volume_change(100,60),F(-2,5))
    def test_zero_baseline(self):
        self.assertIsNone(volume_change(0,1))
    def test_invalid_volume(self):
        with self.assertRaises(ValueError):volume_change(-1,1)
    def test_robust_alert(self):
        r=robust_signal([98,99,100,101,102],115)
        self.assertEqual((r["median"],r["mad"],r["score"],r["status"]),(100,1,F(20235,2000),"ALERT"))
    def test_robust_normal(self):
        self.assertEqual(robust_signal([98,99,100,101,102],102)["status"],"NORMAL")
    def test_flat_normal(self):
        self.assertEqual(robust_signal([100]*5,101)["status"],"NORMAL")
    def test_flat_alert(self):
        self.assertEqual(robust_signal([100]*5,102)["status"],"ALERT")
    def test_short_history(self):
        self.assertEqual(robust_signal([100,101],120)["status"],"UNKNOWN")
    def test_even_median(self):
        self.assertEqual(robust_signal([1,2,3,4,5,6],3)["median"],F(7,2))
    def test_invalid_history(self):
        with self.assertRaises(ValueError):robust_signal([1,2,3,4,True],6)
