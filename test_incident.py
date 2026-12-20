import unittest
from datetime import date
from incident import downstream, recovery_diff, RuleTerm, effective_policy

class IncidentTests(unittest.TestCase):
    def test_chain(self):
        self.assertEqual(downstream('a',[('a','b'),('b','c')]),['b','c'])
    def test_branch(self):
        self.assertEqual(downstream('a',[('a','c'),('a','b'),('b','d')]),['b','c','d'])
    def test_cycle(self):
        self.assertEqual(downstream('a',[('a','b'),('b','a'),('b','b')]),['b'])
    def test_duplicate_edge(self):
        self.assertEqual(downstream('a',[('a','b')]*2),['b'])
    def test_unrelated(self):
        self.assertEqual(downstream('a',[('x','y')]),[])
    def test_versions(self):
        self.assertEqual(downstream('a@1',[('a@1','b@1'),('a@2','b@2')]),['b@1'])
    def test_clean(self):
        self.assertEqual(recovery_diff([('a',2)],[('a',2)])['status'],'PASS')
    def test_missing(self):
        r=recovery_diff([('a',2),('b',3)],[('a',2)])
        self.assertEqual((r['status'],r['missing']),('FAIL',['b']))
    def test_unexpected(self):
        self.assertEqual(recovery_diff([('a',2)],[('a',2),('b',0)])['unexpected'],['b'])
    def test_duplicate(self):
        r=recovery_diff([('a',2)],[('a',1),('a',1)])
        self.assertEqual((r['status'],r['duplicates']),('FAIL',['a']))
    def test_reference_duplicate(self):
        self.assertEqual(recovery_diff([('a',2),('a',2)],[('a',2)])['status'],'UNKNOWN')
    def test_no_reference(self):
        self.assertEqual(recovery_diff([],[])['status'],'UNKNOWN')
    def test_equal_totals(self):
        r=recovery_diff([('a',200),('b',300)],[('a',300),('b',200)])
        self.assertEqual(r['mismatch'],['a','b'])
        self.assertEqual(r['status'],'FAIL')
    def test_invalid_cents(self):
        with self.assertRaises(ValueError): recovery_diff([('a',True)],[('a',1)])
    def test_invalid_key(self):
        with self.assertRaises(ValueError): recovery_diff([('',2)],[])
    def setUp(self):
        self.a=date(2026,1,1);self.b=date(2026,2,1)
        self.t1=RuleTerm('key','1','orders',self.a,self.b)
        self.t2=RuleTerm('key','2','orders',self.b)
    def test_old(self):
        self.assertEqual(effective_policy([self.t1,self.t2],self.a),{'key':'1'})
    def test_boundary(self):
        self.assertEqual(effective_policy([self.t1,self.t2],self.b),{'key':'2'})
    def test_overlap(self):
        with self.assertRaises(ValueError):
            effective_policy([self.t2,self.t2],self.b)
    def test_no_active(self):
        with self.assertRaises(ValueError): effective_policy([self.t1],self.b)
    def test_invalid_interval(self):
        with self.assertRaises(ValueError): RuleTerm('key','1','owner',self.b,self.a)
    def test_no_owner(self):
        with self.assertRaises(ValueError): RuleTerm('key','1','',self.a)
    def test_multiple_rules(self):
        other=RuleTerm('freshness','3','orders',self.a)
        self.assertEqual(effective_policy([self.t1,other],self.a),{'key':'1','freshness':'3'})
    def test_invalid_date(self):
        with self.assertRaises(ValueError): effective_policy([self.t1],'2026-01-01')
