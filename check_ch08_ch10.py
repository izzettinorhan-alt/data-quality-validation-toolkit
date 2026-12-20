import sqlite3,sys
from fractions import Fraction as F
from integrity import *
print(sys.version.split()[0], "SQLite",sqlite3.sqlite_version)
rows=[{"id":1},{"id":1},{"id":1},{"id":2},{}]
k=key_report(rows,("id",));print(k)
assert k=={"valid":4,"invalid":1,"distinct":2,"duplicate_groups":1,"duplicate_rows":3,"excess":2}
r=reference_report([{"id":1},{"id":2},{}],[{"id":1}],("id",),("id",))
print(r);assert r=={"matched":1,"missing":1,"invalid":1}
try:reference_report([], [{"id":1},{"id":1}],("id",),("id",))
except ValueError:print("ambiguous reference: rejected")
else:raise AssertionError
regions={"NORTH","SOUTH"}
for r,expected in [({"state":"pending","amount_minor":0},[]),({"state":"dispatched","amount_minor":150},["region:required-domain"]),({"state":"pending","amount_minor":-1},["amount:nonnegative-integer"])]:
 result=order_issues(r,regions);print(result);assert result==expected
db=sqlite3.connect(":memory:")
db.execute("CREATE TABLE t(amount INTEGER CHECK(amount >= 0))")
db.execute("INSERT INTO t VALUES (NULL)")
assert db.execute("SELECT COUNT(*) FROM t").fetchone()[0]==1
print("nullable CHECK row count:",1)
db.execute("CREATE TABLE u(amount INTEGER NOT NULL CHECK(amount >= 0))")
try:db.execute("INSERT INTO u VALUES (NULL)")
except sqlite3.IntegrityError:print("NOT NULL: rejected")
else:raise AssertionError
db.close()
def order(i,a,c="USD"):return {"order_id":i,"amount_minor":a,"currency":c}
e=[order(1,100),order(2,200)]
r=reconcile(e, [order(1,110),order(2,190)])
print(r["coverage"],r["accuracy_on_matched"]);print(r["delta_by_currency"])
assert (r["coverage"],r["accuracy_on_matched"],r["delta_by_currency"])==(1,0,{"USD":0})
r=reconcile(e,[order(1,100),order(9,200)])
assert (r["coverage"],r["accuracy_on_matched"],r["missing_ids"],r["unexpected_ids"])==(F(1,2),1,1,1)
assert reconcile([order(1,100)],[order(1,100,"EUR")])["delta_by_currency"]=={"EUR":100,"USD":-100}
assert F(180,200)==F(90,100) and F(171,180)==F(95,100) and F(171,200)==F(855,1000)
r=key_report([{"id":v} for v in ["A","A","B","C","C","C"]]+[{}],("id",))
assert (r["distinct"],r["duplicate_groups"],r["duplicate_rows"],r["excess"])==(3,2,5,3)
print("CH08–10 numeric and laboratory variants: PASS")
