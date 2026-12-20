"""Deterministic temporal and monitoring examples for CH17–19."""
from collections import Counter
from datetime import datetime, timezone, timedelta
from fractions import Fraction as F
from statistics import median

def instant(value):
    if not isinstance(value, datetime) or value.utcoffset() is None:
        raise ValueError("timezone-aware datetime required")
    return value.astimezone(timezone.utc)

def arrival_report(records, start, end, deadline, as_of):
    """Each row is an event observation, not a unique ID or expected event."""
    start,end,deadline,as_of=map(instant,(start,end,deadline,as_of))
    if not start < end or deadline < end:
        raise ValueError("invalid window/deadline")
    counts=Counter(on_time=0,late=0,not_yet_observed=0,outside=0,invalid=0)
    for event,arrival in records:
        try:
            e,a=instant(event),instant(arrival)
        except ValueError:
            counts["invalid"]+=1;continue
        if a<e:counts["invalid"]+=1
        elif not start<=e<end:counts["outside"]+=1
        elif a>as_of:counts["not_yet_observed"]+=1
        elif a<=deadline:counts["on_time"]+=1
        else:counts["late"]+=1
    return dict(counts)

def distribution_distance(reference, candidate):
    """Total variation distance over aligned category union."""
    a,b=Counter(reference),Counter(candidate)
    n,m=sum(a.values()),sum(b.values())
    if not n or not m:return None
    return sum((abs(F(a[k],n)-F(b[k],m)) for k in a.keys()|b.keys()),F(0))/2

def volume_change(reference, candidate):
    if type(reference) is not int or type(candidate) is not int or min(reference,candidate)<0:
        raise ValueError("nonnegative integer counts required")
    return F(candidate-reference,reference) if reference else None

def robust_signal(history, value, threshold=F(7,2), floor=F(1), minimum_history=5):
    """Modified Z screen using exact rational counts; zero-MAD fallback."""
    h=list(history)
    if any(type(x) is not int or x<0 for x in h+[value]):
        raise ValueError("nonnegative integer observations required")
    if threshold<=0 or floor<0 or minimum_history<1:
        raise ValueError("invalid policy")
    if len(h)<minimum_history:
        return {"status":"UNKNOWN","median":None,"mad":None,"score":None,"method":"insufficient-history"}
    # Fractions retain exact even-length median and deviations.
    center=median([F(x) for x in h])
    mad=median([abs(F(x)-center) for x in h])
    if mad==0:
        return {"status":"ALERT" if abs(value-center)>floor else "NORMAL",
                "median":center,"mad":mad,"score":None,"method":"absolute-fallback"}
    score=F(6745,10000)*(value-center)/mad
    return {"status":"ALERT" if abs(score)>threshold else "NORMAL",
            "median":center,"mad":mad,"score":score,"method":"modified-z"}
