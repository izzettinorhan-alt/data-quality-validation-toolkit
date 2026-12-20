"""Exact, bounded measurement and budget examples for Chapters 2–4."""
from collections import Counter
from fractions import Fraction
from math import isfinite, sqrt
from statistics import median

def coverage(expected, observed):
    """Return distinct expected, observed, matched, missing, unexpected."""
    e, o = set(expected), set(observed)
    return {"expected": len(e), "observed": len(o),
            "matched": len(e & o), "missing": len(e - o),
            "unexpected": len(o - e),
            "coverage": Fraction(len(e & o), len(e)) if e else None}

def wilson(good, total, z=1.959963984540054):
    if not 0 <= good <= total or total <= 0:
        raise ValueError("require 0 <= good <= total and total > 0")
    if not isfinite(z) or z <= 0:
        raise ValueError("z must be positive and finite")
    p = good / total
    a = z*z
    center = (p + a/(2*total))/(1 + a/total)
    half = z*sqrt(p*(1-p)/total + a/(4*total*total))/(1 + a/total)
    return max(0., center-half), min(1., center+half)

def numeric_profile(values):
    """Accept integer/float (not bool); preserve rejected counts."""
    result = Counter(missing=0, invalid=0, valid=0)
    valid = []
    for x in values:
        if x is None or (isinstance(x, str) and not x.strip()):
            result["missing"] += 1
        elif isinstance(x, bool) or not isinstance(x, (int, float)) or (
            isinstance(x, float) and not isfinite(x)
        ):
            result["invalid"] += 1
        else:
            result["valid"] += 1
            valid.append(x)
    m = median(valid) if valid else None
    return {**result, "total": sum(result.values()),
            "min": min(valid) if valid else None,
            "max": max(valid) if valid else None, "median": m,
            "mad": median(abs(x-m) for x in valid) if valid else None}

def budget(good, bad, unknown, target):
    """Conservative event-based accounting: unknown counts as not good."""
    if min(good,bad,unknown) < 0 or not all(type(x) is int for x in (good,bad,unknown)):
        raise ValueError("nonnegative integer counts required")
    if not isinstance(target, Fraction) or not 0 <= target <= 1:
        raise ValueError("target must be Fraction in [0,1]")
    n = good+bad+unknown
    allowance = (1-target)*n
    consumed = bad+unknown
    return {"total":n, "sli":Fraction(good,n) if n else None,
            "allowance": allowance, "consumed": consumed,
            "remaining": allowance-consumed,
            "status": "UNKNOWN" if not n else
                ("PASS" if Fraction(good,n)>=target else "FAIL")}
