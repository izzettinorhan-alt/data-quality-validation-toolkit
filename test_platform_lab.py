import unittest
from datetime import datetime,timedelta,timezone
from fractions import Fraction as F
from platform_lab import *
from contracts import gate
from operations import create_registry,promote

class PlatformTests(unittest.TestCase):
    def test_weighted(self):
        self.assertEqual(combined_ratio(['a','b'],[PartitionCount('a',9,10),PartitionCount('b',990,1000)]),F(999,1010))
    def test_missing(self):
        self.assertIsNone(combined_ratio(['a','b'],[PartitionCount('a',9,10)]))
    def test_duplicate(self):
        self.assertIsNone(combined_ratio(['a'],[PartitionCount('a',9,10)]*2))
    def test_extra(self):
        self.assertIsNone(combined_ratio(['a'],[PartitionCount('a',9,10),PartitionCount('b',1,1)]))
    def test_empty(self):
        self.assertIsNone(combined_ratio(['a'],[PartitionCount('a',0,0)]))
    def test_bad_count(self):
        with self.assertRaises(ValueError): PartitionCount('a',2,1)
    def test_small(self):
        self.assertTrue(bounded_summary('keys',2,100)['suppressed'])
    def test_complement(self):
        self.assertTrue(bounded_summary('keys',98,100)['suppressed'])
    def test_visible(self):
        self.assertEqual(bounded_summary('keys',25,100)['count'],25)
    def test_small_total(self):
        self.assertIsNone(bounded_summary('keys',0,5)['total'])
    def test_rule_allowlist(self):
        with self.assertRaises(ValueError): bounded_summary('order-A',2,100)
    def test_bad_summary(self):
        with self.assertRaises(ValueError): bounded_summary('keys',101,100)
    def setUp(self):
        self.now=datetime(2026,12,20,12,tzinfo=timezone.utc)
        self.rows=(Order('A',200),Order('B',300))
        self.good=Snapshot(self.rows,self.now)
        self.limit=timedelta(hours=1)
    def verdict(self,snapshot,reference=None):
        return gate(snapshot.identity,POLICY,evaluate(snapshot,self.rows if reference is None else reference,self.now,self.limit))[0]
    def test_clean(self):
        self.assertEqual(self.verdict(self.good),'RELEASE')
    def test_swap(self):
        self.assertEqual(self.verdict(Snapshot((Order('A',300),Order('B',200)),self.now)),'HOLD')
    def test_duplicate_orders(self):
        self.assertEqual(self.verdict(Snapshot(self.rows+(self.rows[0],),self.now)),'HOLD')
    def test_missing_order(self):
        self.assertEqual(self.verdict(Snapshot(self.rows[:1],self.now)),'HOLD')
    def test_empty_ref(self):
        self.assertEqual(self.verdict(self.good,()),'HOLD')
    def test_stale(self):
        self.assertEqual(self.verdict(Snapshot(self.rows,self.now-timedelta(hours=2))),'HOLD')
    def test_boundary(self):
        self.assertEqual(self.verdict(Snapshot(self.rows,self.now-self.limit)),'RELEASE')
    def test_future(self):
        self.assertEqual(self.verdict(Snapshot(self.rows,self.now+timedelta(seconds=1))),'HOLD')
    def test_id_order(self):
        self.assertEqual(self.good.identity,Snapshot(self.rows[::-1],self.now).identity)
    def test_id_time(self):
        self.assertNotEqual(self.good.identity,Snapshot(self.rows,self.now-self.limit).identity)
    def test_id_duplicate(self):
        self.assertNotEqual(self.good.identity,Snapshot(self.rows+(self.rows[0],),self.now).identity)
    def test_wrong_snapshot(self):
        bad=Snapshot(self.rows[:1],self.now)
        self.assertEqual(gate(bad.identity,POLICY,evaluate(self.good,self.rows,self.now,self.limit))[0],'HOLD')
    def test_promotion(self):
        db=create_registry()
        self.addCleanup(db.close)
        bad=Snapshot(self.rows[:1],self.now)
        self.assertEqual(promote(db,'initial',bad.identity,POLICY,evaluate(bad,self.rows,self.now,self.limit))[0],'HOLD')
        self.assertEqual(promote(db,'initial',self.good.identity,POLICY,evaluate(self.good,self.rows,self.now,self.limit))[0],'RELEASE')
        self.assertEqual(db.execute('SELECT snapshot FROM current').fetchone()[0],self.good.identity)
    def test_invalid_row(self):
        with self.assertRaises(ValueError): Order(' ',2)
    def test_naive_time(self):
        with self.assertRaises(ValueError): Snapshot(self.rows,datetime(2026,1,1))
