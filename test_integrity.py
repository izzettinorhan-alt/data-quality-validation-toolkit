import unittest,sqlite3
from fractions import Fraction as F
from integrity import key_of,key_report,reference_report,order_issues,reconcile

def order(i,amount,currency="USD"):
    return {"order_id":i,"amount_minor":amount,"currency":currency}

class IntegrityTests(unittest.TestCase):
    def test_composite(self):
        self.assertEqual(key_of({"a":"X","b":1},("a","b")),("X",1))
    def test_missing(self):
        self.assertIsNone(key_of({"a":"X"},("a","b")))
    def test_wrong_type(self):
        for v in [True,[],None," "]:
            self.assertIsNone(key_of({"a":v},("a",)))
    def test_empty_definition(self):
        with self.assertRaises(ValueError):key_of({},())
    def test_key_counts(self):
        r=key_report([{"id":1},{"id":1},{"id":1},{"id":2},{}],("id",))
        self.assertEqual(r,{"valid":4,"invalid":1,"distinct":2,"duplicate_groups":1,"duplicate_rows":3,"excess":2})
    def test_empty_keys(self):
        self.assertEqual(key_report([],("id",))["distinct"],0)
    def test_reference(self):
        r=reference_report([{"id":1},{"id":2},{}],[{"id":1}],("id",),("id",))
        self.assertEqual(r,{"matched":1,"missing":1,"invalid":1})
    def test_reference_ambiguous(self):
        with self.assertRaises(ValueError):reference_report([], [{"id":1},{"id":1}],("id",),("id",))
    def test_reference_invalid_parent(self):
        with self.assertRaises(ValueError):reference_report([], [{}],("id",),("id",))
    def test_reference_arity(self):
        with self.assertRaises(ValueError):reference_report([], [],("id",),("id","x"))
    def test_dispatched(self):
        self.assertEqual(order_issues({"state":"dispatched","amount_minor":0,"region":"NORTH"},{"NORTH"}),[])
    def test_pending(self):
        self.assertEqual(order_issues({"state":"pending","amount_minor":1},{"NORTH"}),[])
    def test_dispatched_missing_region(self):
        self.assertEqual(order_issues({"state":"dispatched","amount_minor":1},{"NORTH"}),["region:required-domain"])
    def test_invalid_boolean_amount(self):
        self.assertEqual(order_issues({"state":"pending","amount_minor":True},set()),["amount:nonnegative-integer"])
    def test_negative(self):
        self.assertEqual(order_issues({"state":"pending","amount_minor":-1},set()),["amount:nonnegative-integer"])
    def test_unknown_state(self):
        self.assertEqual(order_issues({"state":[],"amount_minor":1},set()),["state:domain"])
    def test_reconcile_offsetting(self):
        r=reconcile([order(1,100),order(2,200)], [order(1,110),order(2,190)])
        self.assertEqual((r["equal_values"],r["different_values"],r["delta_by_currency"]),(0,2,{"USD":0}))
    def test_reconcile_population(self):
        r=reconcile([order(1,100),order(2,200)],[order(1,100),order(9,200)])
        self.assertEqual((r["coverage"],r["accuracy_on_matched"],r["missing_ids"],r["unexpected_ids"]),(F(1,2),F(1),1,1))
    def test_reconcile_currency(self):
        self.assertEqual(reconcile([order(1,100)],[order(1,100,"EUR")])["delta_by_currency"],{"EUR":100,"USD":-100})
    def test_reconcile_duplicate(self):
        with self.assertRaises(ValueError):reconcile([order(1,1),order(1,1)],[])
    def test_reconcile_invalid(self):
        with self.assertRaises(ValueError):reconcile([order(1,True)],[])
    def test_empty(self):
        r=reconcile([],[])
        self.assertIsNone(r["coverage"]);self.assertIsNone(r["accuracy_on_matched"])
    def test_sqlite_null_fk(self):
        with sqlite3.connect(":memory:") as c:
            c.execute("PRAGMA foreign_keys=ON")
            self.assertEqual(c.execute("PRAGMA foreign_keys").fetchone()[0],1)
            c.execute("CREATE TABLE p(id INTEGER PRIMARY KEY)")
            c.execute("CREATE TABLE q(parent_id INTEGER REFERENCES p(id))")
            c.execute("INSERT INTO q VALUES (NULL)")
            with self.assertRaises(sqlite3.IntegrityError):c.execute("INSERT INTO q VALUES (99)")
    def test_sqlite_check_null(self):
        with sqlite3.connect(":memory:") as c:
            c.execute("CREATE TABLE t(amount INTEGER CHECK(amount>=0))")
            c.execute("INSERT INTO t VALUES (NULL)")
            with self.assertRaises(sqlite3.IntegrityError):c.execute("INSERT INTO t VALUES (-1)")

if __name__=="__main__":unittest.main()
