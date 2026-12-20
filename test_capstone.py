import unittest,tempfile,json
from pathlib import Path
from capstone import *
from contracts import gate

class CapstoneTests(unittest.TestCase):
    def setUp(self):
        self.now,self.good,self.bad,self.missing,self.dup,self.stale,self.misplaced=fixture()
    def checks(self,x,ref=None):
        return {e.rule:e.status for e in inspect(x,ref or self.good,self.now)[0]}
    def test_good(self):self.assertTrue(all(v=='PASS' for v in self.checks(self.good).values()))
    def test_missing(self):self.assertEqual(self.checks(self.missing)['partitions'],'FAIL')
    def test_duplicate(self):self.assertEqual(self.checks(self.dup)['keys'],'FAIL')
    def test_swap(self):self.assertEqual(self.checks(self.bad)['reconciliation'],'FAIL')
    def test_stale(self):self.assertEqual(self.checks(self.stale)['freshness'],'FAIL')
    def test_misplaced(self):self.assertEqual(self.checks(self.misplaced)['reconciliation'],'FAIL')
    def test_partition_identity(self):self.assertNotEqual(self.good.identity,self.misplaced.identity)
    def test_permutation(self):self.assertEqual(self.good.identity,Candidate(self.good.parts[::-1],self.now).identity)
    def test_duplicate_reference(self):
        ref=Candidate(self.good.parts+(self.good.parts[0],),self.now)
        self.assertEqual(self.checks(self.good,ref)['reconciliation'],'UNKNOWN')
    def test_empty_reference(self):
        self.assertEqual(self.checks(self.good,Candidate((),self.now))['partitions'],'UNKNOWN')
    def test_same_volume_bad(self):
        _,d=inspect(self.bad,self.good,self.now)
        self.assertEqual(d['volume_signal'],'NORMAL');self.assertEqual(d['reconciliation']['status'],'FAIL')
    def test_record_exclusive(self):
        with tempfile.TemporaryDirectory() as d:
            record(Path(d),'one',{'a':1})
            with self.assertRaises(FileExistsError):record(Path(d),'one',{'a':2})
    def test_drill(self):
        from contextlib import redirect_stdout
        import io
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'run'
            with redirect_stdout(io.StringIO()):r=run(p)
            self.assertEqual(list(r.values()).count('HOLD'),8)
            self.assertEqual(r['corrected'],'RELEASE')
            self.assertEqual(r['stale-writer'],'CONFLICT')
            self.assertEqual(json.loads((p/'summary.json').read_text())['accepted'],self.good.identity)
            with self.assertRaises(FileExistsError):run(p)
