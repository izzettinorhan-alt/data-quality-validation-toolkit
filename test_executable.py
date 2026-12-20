import unittest
from executable import *

class ExecutableTests(unittest.TestCase):
    def test_region(self):
        with fixture_db() as db:self.assertEqual(db.execute(REGION_SQL).fetchall(),[(2,),(4,)])
    def test_state(self):
        with fixture_db() as db:self.assertEqual(db.execute(STATE_SQL).fetchall(),[(5,)])
    def test_duplicate(self):
        with fixture_db() as db:self.assertEqual(db.execute(DUPLICATE_SQL).fetchall(),[(102,2)])
    def test_orphan(self):
        with fixture_db() as db:self.assertEqual(db.execute(ORPHAN_SQL).fetchall(),[(4,)])
    def test_null_not_in(self):
        with fixture_db() as db:
            self.assertEqual(db.execute("SELECT row_id FROM candidate WHERE region NOT IN ('NORTH','SOUTH')").fetchall(),[(4,)])
    def test_clean_sql(self):
        with fixture_db([(1,101,"dispatched","NORTH")]) as db:
            for q in (REGION_SQL,STATE_SQL,DUPLICATE_SQL,ORPHAN_SQL):
                self.assertEqual(db.execute(q).fetchall(),[])
    def test_empty_sql(self):
        with fixture_db([]) as db:self.assertEqual(db.execute(REGION_SQL).fetchall(),[])
    def test_pass(self):
        self.assertEqual(evaluate(Rule("r","1",lambda r:True),[1]).status,"PASS")
    def test_fail(self):
        r=evaluate(Rule("r","1",lambda r:r),[True,False,None])
        self.assertEqual((r.checked,r.good,r.bad,r.unknown,r.status),(3,1,1,1,"FAIL"))
    def test_unknown(self):
        self.assertEqual(evaluate(Rule("r","1",lambda _:None),[1]).status,"UNKNOWN")
    def test_empty(self):
        self.assertEqual(evaluate(Rule("r","1",lambda _:True),[]).status,"UNKNOWN")
    def test_bad_type(self):
        with self.assertRaises(TypeError):evaluate(Rule("r","1",lambda _:1),[1])
    def test_error(self):
        def broken(_):raise RuntimeError("fixture error")
        result=execute_rules([Rule("broken","1",broken),Rule("good","1",lambda _:True)],[1])
        self.assertEqual([r.status for r in result],["ERROR","PASS"])
    def test_generator(self):
        rules=[Rule("a","1",lambda _:True),Rule("b","1",lambda _:True)]
        self.assertEqual([r.checked for r in execute_rules(rules,(x for x in range(3)))],[3,3])
    def test_duplicate_id(self):
        rule=Rule("a","1",lambda _:True)
        with self.assertRaises(ValueError):execute_rules([rule,rule],[1])
    def test_generator_rules(self):
        rules=(Rule(str(i),"1",lambda _:True) for i in range(2))
        self.assertEqual([r.status for r in execute_rules(rules,[1])],["PASS","PASS"])
