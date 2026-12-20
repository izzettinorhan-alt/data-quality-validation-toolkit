"""Versioned, auditable local multi-partition drill; synthetic inputs only."""
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta, timezone
from collections import Counter
from pathlib import Path
import hashlib
import json
import sys
from contracts import Evidence, gate
from incident import recovery_diff, downstream
from monitoring import instant, robust_signal
from operations import create_registry, promote
from platform_lab import Order, bounded_summary

def digest(value):
    raw=json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False)
    return hashlib.sha256(raw.encode('utf-8')).hexdigest()

@dataclass(frozen=True)
class Partition:
    name: str
    rows: tuple
    def __post_init__(self):
        if not isinstance(self.name,str) or not self.name.strip():
            raise ValueError('partition name required')
        if type(self.rows) is not tuple or any(type(r) is not Order for r in self.rows):
            raise ValueError('tuple of Order required')

@dataclass(frozen=True)
class Candidate:
    parts: tuple
    as_of: datetime
    def __post_init__(self):
        if type(self.parts) is not tuple or any(type(p) is not Partition for p in self.parts):
            raise ValueError('tuple of Partition required')
        instant(self.as_of)
    @property
    def payload(self):
        # Sorting preserves duplicates and makes irrelevant ordering independent.
        return {'as_of':instant(self.as_of).isoformat(),
                'parts':sorted((p.name,sorted((r.key,r.cents) for r in p.rows))
                               for p in self.parts)}
    @property
    def identity(self):return digest(self.payload)

POLICY={'keys':'1','reconciliation':'1','freshness':'1','partitions':'1'}
OWNER='orders-product-team'
LIMIT=3600

def inspect(candidate, reference, now):
    """Reference is an independently supplied Candidate for the same scope."""
    actual=Counter(p.name for p in candidate.parts)
    expected=Counter(p.name for p in reference.parts)
    expected_keys=[r.key for p in reference.parts for r in p.rows]
    valid_reference=(bool(expected) and all(v==1 for v in expected.values())
                     and bool(expected_keys) and len(expected_keys)==len(set(expected_keys)))
    partition_status=('UNKNOWN' if not valid_reference else
                      'PASS' if actual==expected else 'FAIL')
    keys=[r.key for p in candidate.parts for r in p.rows]
    key_status='UNKNOWN' if not keys else 'PASS' if len(keys)==len(set(keys)) else 'FAIL'
    # Composite partition/key comparison distinguishes a misplaced record.
    # JSON labels avoid collisions between arbitrary names and order IDs.
    def rows(x):
        return [(json.dumps([p.name,r.key],separators=(',',':')),r.cents)
                for p in x.parts for r in p.rows]
    diff=recovery_diff(rows(reference),rows(candidate))
    rec_status=diff['status'] if valid_reference else 'UNKNOWN'
    age=(instant(now)-instant(candidate.as_of)).total_seconds()
    fresh='PASS' if 0<=age<=LIMIT else 'FAIL'
    verdicts={'keys':key_status,'reconciliation':rec_status,
              'freshness':fresh,'partitions':partition_status}
    reports=[Evidence(rule,POLICY[rule],candidate.identity,status)
             for rule,status in verdicts.items()]
    detail={'candidate':candidate.identity,'candidate_payload':candidate.payload,
            'reference':reference.identity,'reference_payload':reference.payload,
            'evaluated_at':instant(now).isoformat(),
            'policy':{'versions':POLICY.copy(),'owner':OWNER,'max_age_seconds':LIMIT},
            'partition_counts':{'expected':dict(expected),'actual':dict(actual)},
            'age_seconds':age,'reconciliation':diff,
            'volume_signal':robust_signal([4]*5,len(keys))['status'],
            'summary':bounded_summary('keys',len(keys)-len(set(keys)),len(keys)),
            'reports':[asdict(r) for r in reports]}
    return reports,detail

def record(folder,name,data):
    """Refuse overwrite. Names in this demonstration are fixed by the drill."""
    with (folder/(name+'.json')).open('x',encoding='utf-8') as f:
        json.dump(data,f,ensure_ascii=False,indent=2,sort_keys=True)
        f.write('\n')

def fixture():
    now=datetime(2026,12,20,12,tzinfo=timezone.utc)
    north=Partition('NORTH',(Order('A',200),Order('B',300)))
    south=Partition('SOUTH',(Order('C',400),Order('D',500)))
    good=Candidate((north,south),now)
    swapped=Candidate((Partition('NORTH',(Order('A',300),Order('B',200))),south),now)
    missing=Candidate((north,),now)
    duplicate=Candidate((Partition('NORTH',north.rows+(north.rows[0],)),south),now)
    stale=Candidate(good.parts,now-timedelta(hours=3))
    misplaced=Candidate((Partition('NORTH',(Order('A',200),Order('C',400))),
                         Partition('SOUTH',(Order('B',300),Order('D',500)))),now)
    return now,good,swapped,missing,duplicate,stale,misplaced

def run(folder):
    folder=Path(folder)
    folder.mkdir(parents=True,exist_ok=False)
    now,good,swapped,missing,duplicate,stale,misplaced=fixture()
    db=create_registry(folder/'registry.sqlite')
    results={}
    try:
        def attempt(name,candidate,expected,transform=lambda x:x):
            reports,detail=inspect(candidate,good,now)
            supplied=transform(reports)
            decision,issues=promote(db,expected,candidate.identity,POLICY,supplied)
            current=db.execute('SELECT snapshot FROM current').fetchone()[0]
            detail.update(attempt=name,expected_pointer=expected,
                          supplied=[asdict(r) for r in supplied],
                          decision=decision,issues=issues,current=current)
            record(folder,name,detail)
            results[name]=decision
            print(name,decision)
            return current
        for name,candidate in [('missing',missing),('duplicate',duplicate),
                               ('swapped',swapped),('stale',stale),('misplaced',misplaced)]:
            assert attempt(name,candidate,'initial')=='initial'
        assert attempt('missing-evidence',good,'initial',lambda r:r[:-1])=='initial'
        wrong,_=inspect(good,good,now)
        assert attempt('wrong-snapshot',swapped,'initial',lambda r:wrong)=='initial'
        assert attempt('old-version',good,'initial',lambda r:[
            Evidence(x.rule,'0',x.snapshot,x.status) if x.rule=='keys' else x for x in r])=='initial'
        assert attempt('corrected',good,'initial')==good.identity
        newer=Candidate(good.parts,now-timedelta(seconds=1))
        assert attempt('stale-writer',newer,'initial')==good.identity
        # Hypothetical exposure: version graph is explicitly synthetic, not actual publication.
        edges=[(swapped.identity,'finance@demo'),('finance@demo','report@demo')]
        record(folder,'incident',{'scope':swapped.identity,
               'recorded_potential_dependencies':downstream(swapped.identity,edges),
               'consumer_impact':'UNRESOLVED (hypothetical graph; candidate held)',
               'recovery_candidate':good.identity,'verified_current':good.identity,
               'follow_up':{'owner':OWNER,'criterion':'record-level reconciliation remains required'}})
        record(folder,'summary',{'decisions':results,'accepted':good.identity})
    finally:db.close()
    return results

if __name__=='__main__':
    if len(sys.argv)!=2:raise SystemExit('usage: python3 capstone.py NEW_OUTPUT_DIRECTORY')
    run(sys.argv[1])
