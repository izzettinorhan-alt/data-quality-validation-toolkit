"""CH26–30: local, synthetic, standard-library teaching components."""
from dataclasses import dataclass
from fractions import Fraction as F
from datetime import datetime
from collections import Counter
import hashlib
import json
from contracts import Evidence,gate
from incident import recovery_diff
from monitoring import instant
from operations import create_registry,promote

@dataclass(frozen=True)
class PartitionCount:
    partition: str
    good: int
    total: int
    def __post_init__(self):
        if not isinstance(self.partition,str) or not self.partition:
            raise ValueError("partition required")
        if type(self.good) is not int or type(self.total) is not int or not 0<=self.good<=self.total:
            raise ValueError("invalid count")

def combined_ratio(expected, counts):
    """Assumes disjoint populations, one measurement definition and snapshot."""
    expected=set(expected);counts=list(counts)
    seen=Counter(c.partition for c in counts)
    if not expected or set(seen)!=expected or any(v!=1 for v in seen.values()):
        return None
    n=sum(c.total for c in counts)
    return F(sum(c.good for c in counts),n) if n else None

def bounded_summary(rule, count, total, minimum=10):
    """Allowlisted aggregate only; suppression is not anonymization."""
    if rule not in ("keys","reconciliation","freshness"):
        raise ValueError("unrecognized public rule")
    if any(type(x) is not int for x in (count,total,minimum)) or not 0<=count<=total or minimum<1:
        raise ValueError("invalid summary")
    # Suppress if a small positive cell or complement could be exposed.
    suppress=total<minimum or 0<count<minimum or 0<total-count<minimum
    return {"rule":rule,"count":None if suppress else count,
            "total":None if suppress else total,"suppressed":suppress}

@dataclass(frozen=True)
class Order:
    key: str
    cents: int
    def __post_init__(self):
        if not isinstance(self.key,str) or not self.key or not self.key.strip() or type(self.cents) is not int:
            raise ValueError("invalid order")

@dataclass(frozen=True)
class Snapshot:
    rows: tuple
    as_of: datetime
    def __post_init__(self):
        if not isinstance(self.rows,tuple) or any(type(r) is not Order for r in self.rows):
            raise ValueError("tuple of Order required")
        instant(self.as_of)
    @property
    def identity(self):
        # Row order does not affect this defined order-multiset identity.
        payload={"rows":sorted((r.key,r.cents) for r in self.rows),
                 "as_of":instant(self.as_of).isoformat()}
        return hashlib.sha256(json.dumps(payload,sort_keys=True,
            separators=(',',':'),ensure_ascii=False).encode()).hexdigest()

POLICY={"keys":"1","reconciliation":"1","freshness":"1"}

def evaluate(snapshot, reference, now, max_age):
    if max_age.total_seconds()<0:
        raise ValueError("negative age limit")
    age=instant(now)-instant(snapshot.as_of)
    fresh="PASS" if 0<=age.total_seconds() and age<=max_age else "FAIL"
    keys=[r.key for r in snapshot.rows]
    key_status="UNKNOWN" if not keys else "PASS" if len(keys)==len(set(keys)) else "FAIL"
    diff=recovery_diff([(r.key,r.cents) for r in reference],
                       [(r.key,r.cents) for r in snapshot.rows])
    return [Evidence(rule,POLICY[rule],snapshot.identity,status)
            for rule,status in [("keys",key_status),("reconciliation",diff["status"]),("freshness",fresh)]]

def demo():
    from datetime import timezone,timedelta
    now=datetime(2026,12,20,12,tzinfo=timezone.utc)
    rows=(Order("A",200),Order("B",300))
    bad=Snapshot((Order("A",300),Order("B",200)),now)
    good=Snapshot(rows,now)
    stale=Snapshot(rows,now-timedelta(hours=3))
    db=create_registry()
    try:
        for name,snapshot in (("bad",bad),("stale",stale),("good",good)):
            evidence=evaluate(snapshot,rows,now,timedelta(hours=1))
            verdict,_=promote(db,"initial",snapshot.identity,POLICY,evidence)
            print(name,verdict,','.join(e.status for e in evidence))
        print("accepted",db.execute("SELECT snapshot FROM current").fetchone()[0]==good.identity)
        print("wrong snapshot",gate(bad.identity,POLICY,evaluate(good,rows,now,timedelta(hours=1)))[0])
    finally:db.close()

if __name__=="__main__":
    demo()
