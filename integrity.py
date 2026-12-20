"""Small, deterministic quality examples for Chapters 8–10."""
from collections import Counter
from fractions import Fraction

def key_of(row, fields):
    if not fields:
        raise ValueError("empty key definition")
    values = tuple(row.get(f) for f in fields)
    if any(not (type(v) is int or
                (type(v) is str and bool(v.strip()))) for v in values):
        return None
    return values

def key_report(rows, fields):
    counts=Counter()
    invalid=0
    for row in rows:
        k=key_of(row,fields)
        if k is None:
            invalid+=1
        else:
            counts[k]+=1
    return {"valid":sum(counts.values()),"invalid":invalid,
            "distinct":len(counts),"duplicate_groups":sum(n>1 for n in counts.values()),
            "duplicate_rows":sum(n for n in counts.values() if n>1),
            "excess":sum(n-1 for n in counts.values())}

def reference_report(children, parents, child_fields, parent_fields):
    if len(child_fields)!=len(parent_fields) or not child_fields:
        raise ValueError("key arity mismatch")
    counts=Counter(key_of(p,parent_fields) for p in parents)
    if None in counts or any(n>1 for n in counts.values()):
        raise ValueError("invalid or ambiguous parent reference")
    result=Counter(matched=0,missing=0,invalid=0)
    for c in children:
        k=key_of(c,child_fields)
        result["invalid" if k is None else "matched" if k in counts else "missing"]+=1
    return dict(result)

def order_issues(row, regions):
    issues=[]
    state=row.get("state")
    if type(state) is not str or state not in ("pending","dispatched","cancelled"):
        issues.append("state:domain")
    amount=row.get("amount_minor")
    if type(amount) is not int or amount<0:
        issues.append("amount:nonnegative-integer")
    if state=="dispatched":
        region=row.get("region")
        if type(region) is not str or region not in regions:
            issues.append("region:required-domain")
    return issues

def _index(rows):
    indexed={}
    for r in rows:
        k=key_of(r,("order_id",))
        amount=r.get("amount_minor")
        currency=r.get("currency")
        if k is None or k in indexed or type(amount) is not int or type(currency) is not str or not currency.strip():
            raise ValueError("invalid or ambiguous reconciliation input")
        indexed[k]=(currency,amount)
    return indexed

def reconcile(expected, observed):
    e,o=_index(expected),_index(observed)
    overlap=e.keys() & o.keys()
    matches=sum(e[k]==o[k] for k in overlap)
    total_e=Counter()
    total_o=Counter()
    for currency,amount in e.values(): total_e[currency]+=amount
    for currency,amount in o.values(): total_o[currency]+=amount
    delta={c: total_o[c]-total_e[c] for c in sorted(total_o.keys()|total_e.keys())}
    return {"expected":len(e),"observed":len(o),"matched_ids":len(overlap),
            "missing_ids":len(e.keys()-o.keys()),"unexpected_ids":len(o.keys()-e.keys()),
            "equal_values":matches,"different_values":len(overlap)-matches,
            "accuracy_on_matched":Fraction(matches,len(overlap)) if overlap else None,
            "coverage":Fraction(len(overlap),len(e)) if e else None,
            "delta_by_currency":delta}
