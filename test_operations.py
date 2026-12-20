import unittest
from fractions import Fraction as F
from tempfile import TemporaryDirectory
from pathlib import Path
from operations import (seasonal_signal, alert_metrics, evidence_digest,
                        create_registry, promote)
from contracts import Evidence

class OperationsTests(unittest.TestCase):
    def test_seasonal_normal(self):
        h=[('weekday',100)]*5+[('weekend',40)]*5
        self.assertEqual(seasonal_signal(h,'weekend',40)['status'],'NORMAL')
    def test_seasonal_alert(self):
        self.assertEqual(seasonal_signal([('w',40)]*5,'w',35)['status'],'ALERT')
    def test_seasonal_unknown(self):
        self.assertEqual(seasonal_signal([('w',40)]*5,'x',35)['status'],'UNKNOWN')
    def test_sparse(self):
        self.assertEqual(seasonal_signal([('w',40)]*4,'w',40)['status'],'UNKNOWN')
    def test_metrics(self):
        r=alert_metrics([('ALERT',True)]*8+[('ALERT',False)]*2+
                        [('NORMAL',True)]*2+[('NORMAL',False)]*88)
        self.assertEqual((r['precision'],r['recall'],r['coverage']),(F(4,5),F(4,5),F(1)))
    def test_unknowns(self):
        r=alert_metrics([('ALERT',True),('UNKNOWN',True),('NORMAL',None)])
        self.assertEqual((r['unknown'],r['coverage']),(2,F(1,3)))
    def test_no_denominator(self):
        r=alert_metrics([])
        self.assertIsNone(r['precision']); self.assertIsNone(r['recall'])
        self.assertIsNone(r['coverage'])
    def test_invalid_status(self):
        with self.assertRaises(ValueError): alert_metrics([('PASS',True)])
    def test_invalid_label(self):
        with self.assertRaises(ValueError): alert_metrics([('NORMAL',1)])
    def test_digest_repeatable(self):
        a=Evidence('r','1','a','PASS')
        self.assertEqual(evidence_digest(a),evidence_digest(a))
        self.assertEqual(len(evidence_digest(a)),64)
    def test_digest_status(self):
        self.assertNotEqual(evidence_digest(Evidence('r','1','a','PASS')),
                            evidence_digest(Evidence('r','1','a','FAIL')))
    def test_digest_snapshot(self):
        self.assertNotEqual(evidence_digest(Evidence('r','1','a','PASS')),
                            evidence_digest(Evidence('r','1','b','PASS')))
    def setUp(self):
        self.db=create_registry()
        self.addCleanup(self.db.close)
        self.rules={'r':'1'}
        self.report=[Evidence('r','1','a','PASS')]
    def current(self):
        return self.db.execute('SELECT snapshot FROM current').fetchone()[0]
    def test_release(self):
        self.assertEqual(promote(self.db,'initial','a',self.rules,self.report)[0],'RELEASE')
        self.assertEqual(self.current(),'a')
    def test_hold_missing(self):
        self.assertEqual(promote(self.db,'initial','a',self.rules,[])[0],'HOLD')
        self.assertEqual(self.current(),'initial')
    def test_hold_fail(self):
        self.assertEqual(promote(self.db,'initial','a',self.rules,[Evidence('r','1','a','FAIL')])[0],'HOLD')
    def test_hold_wrong_snapshot(self):
        self.assertEqual(promote(self.db,'initial','b',self.rules,self.report)[0],'HOLD')
    def test_hold_duplicate(self):
        self.assertEqual(promote(self.db,'initial','a',self.rules,self.report*2)[0],'HOLD')
    def test_conflict(self):
        promote(self.db,'initial','a',self.rules,self.report)
        self.assertEqual(promote(self.db,'initial','b',self.rules,[Evidence('r','1','b','PASS')])[0],'CONFLICT')
        self.assertEqual(self.current(),'a')
    def test_same_candidate(self):
        with self.assertRaises(ValueError): promote(self.db,'initial','initial',self.rules,[])
    def test_two_connections(self):
        with TemporaryDirectory() as d:
            path=Path(d)/'registry.db'
            a,b=create_registry(path),create_registry(path)
            try:
                self.assertEqual(promote(a,'initial','a',self.rules,self.report)[0],'RELEASE')
                self.assertEqual(promote(b,'initial','b',self.rules,[Evidence('r','1','b','PASS')])[0],'CONFLICT')
                self.assertEqual(b.execute('SELECT snapshot FROM current').fetchone()[0],'a')
            finally:
                a.close(); b.close()
