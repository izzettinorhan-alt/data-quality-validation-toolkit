"""SQL diagnostics and isolated Python rule execution."""
from dataclasses import dataclass
from typing import Callable
import sqlite3

REGION_SQL = """
SELECT row_id FROM candidate
WHERE state = 'dispatched'
  AND (region IS NULL OR region NOT IN ('NORTH','SOUTH'))
ORDER BY row_id
"""
STATE_SQL = """
SELECT row_id FROM candidate
WHERE state IS NULL OR state NOT IN ('pending','dispatched','cancelled')
ORDER BY row_id
"""
DUPLICATE_SQL = """
SELECT order_id, COUNT(*) AS occurrences
FROM candidate WHERE order_id IS NOT NULL
GROUP BY order_id HAVING COUNT(*) > 1
ORDER BY order_id
"""
ORPHAN_SQL = """
SELECT c.row_id FROM candidate AS c
WHERE c.order_id IS NOT NULL AND NOT EXISTS (
    SELECT 1 FROM expected AS e WHERE e.order_id = c.order_id
)
ORDER BY c.row_id
"""
FIXTURE = [(1,101,"dispatched","NORTH"),(2,102,"dispatched",None),
           (3,102,"pending",None),(4,999,"dispatched","WEST"),
           (5,None,None,None)]

def fixture_db(rows=FIXTURE):
    db=sqlite3.connect(":memory:")
    db.execute("CREATE TABLE candidate(row_id INTEGER PRIMARY KEY, order_id INTEGER, state TEXT, region TEXT)")
    db.execute("CREATE TABLE expected(order_id INTEGER PRIMARY KEY)")
    db.executemany("INSERT INTO expected VALUES (?)",[(101,),(102,)])
    db.executemany("INSERT INTO candidate VALUES (?,?,?,?)",rows)
    return db

@dataclass(frozen=True)
class Rule:
    name: str
    version: str
    predicate: Callable

@dataclass(frozen=True)
class RuleResult:
    rule: str
    version: str
    checked: int
    good: int
    bad: int
    unknown: int
    status: str

def evaluate(rule, rows):
    good=bad=unknown=0
    for row in rows:
        result=rule.predicate(row)
        if result is True: good+=1
        elif result is False: bad+=1
        elif result is None: unknown+=1
        else: raise TypeError("predicate must return True, False or None")
    checked=good+bad+unknown
    status="FAIL" if bad else "UNKNOWN" if unknown or not checked else "PASS"
    return RuleResult(rule.name,rule.version,checked,good,bad,unknown,status)

def execute_rules(rules, rows):
    """Separate failed execution from an evaluated failed predicate."""
    rows=tuple(rows)
    rules=tuple(rules)
    output=[]
    pairs=[(r.name,r.version) for r in rules]
    if len(set(pairs))!=len(pairs):
        raise ValueError("duplicate rule identity")
    for rule in rules:
        try:
            output.append(evaluate(rule,rows))
        except Exception:
            output.append(RuleResult(rule.name,rule.version,0,0,0,0,"ERROR"))
    return output
