"""CH23–25: bounded incident and governance teaching examples."""
from collections import defaultdict, deque
from dataclasses import dataclass
from datetime import date

def downstream(origin, edges):
    """Edges contain immutable upstream and downstream snapshot IDs."""
    adjacent = defaultdict(set)
    for parent, child in edges:
        adjacent[parent].add(child)
    seen = {origin}
    todo = deque([origin])
    while todo:
        for child in sorted(adjacent[todo.popleft()]):
            if child not in seen:
                seen.add(child)
                todo.append(child)
    return sorted(seen - {origin})

def recovery_diff(expected, observed):
    """Compare (order ID, integer cents) rows in one fixed currency."""
    def index(rows):
        result = defaultdict(list)
        for key, cents in rows:
            if not isinstance(key, str) or not key or type(cents) is not int:
                raise ValueError("nonempty ID and integer cents required")
            result[key].append(cents)
        return result
    a,b = index(expected),index(observed)
    common = a.keys() & b.keys()
    duplicates = sorted(k for k in b if len(b[k]) != 1)
    reference_duplicates = sorted(k for k in a if len(a[k]) != 1)
    mismatch = sorted(k for k in common if len(a[k]) == len(b[k]) == 1
                      and a[k][0] != b[k][0])
    result = dict(missing=sorted(a.keys()-b.keys()),
                  unexpected=sorted(b.keys()-a.keys()),
                  duplicates=duplicates, reference_duplicates=reference_duplicates,
                  mismatch=mismatch)
    result["status"] = ("UNKNOWN" if reference_duplicates or not a else
                        "FAIL" if any(result.values()) else "PASS")
    return result

@dataclass(frozen=True)
class RuleTerm:
    rule: str
    version: str
    owner: str
    start: date
    end: date | None = None
    def __post_init__(self):
        if not all(isinstance(x,str) and x.strip()
                   for x in (self.rule,self.version,self.owner)):
            raise ValueError("rule, version and owner required")
        if type(self.start) is not date or (
            self.end is not None and
            (type(self.end) is not date or self.end <= self.start)):
            raise ValueError("invalid effective interval")

def effective_policy(terms, as_of):
    """Fail on overlapping active terms. End dates are exclusive."""
    if type(as_of) is not date:
        raise ValueError("date required")
    selected = {}
    for term in terms:
        if term.start <= as_of and (term.end is None or as_of < term.end):
            if term.rule in selected:
                raise ValueError("overlapping active terms: " + term.rule)
            selected[term.rule] = term.version
    if not selected:
        raise ValueError("empty effective policy")
    return selected
