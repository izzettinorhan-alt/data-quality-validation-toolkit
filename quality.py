"""Educational validation core: exact counts and explicit release decisions."""
from dataclasses import dataclass
from fractions import Fraction
from typing import Iterable, Mapping

@dataclass(frozen=True)
class Check:
    rule: str
    checked: int
    passed: int
    minimum: Fraction

    def __post_init__(self):
        if not 0 <= self.passed <= self.checked:
            raise ValueError("invalid counts")
        if not 0 <= self.minimum <= 1:
            raise ValueError("invalid threshold")

    @property
    def status(self) -> str:
        if self.checked == 0:
            return "UNKNOWN"
        return ("PASS" if Fraction(self.passed, self.checked)
                >= self.minimum else "FAIL")

def completeness(rows: Iterable[Mapping], field: str,
                 minimum: Fraction) -> Check:
    checked = passed = 0
    for row in rows:
        checked += 1
        value = row.get(field)
        if value is not None and (
            not isinstance(value, str) or value.strip()
        ):
            passed += 1
    return Check(f"present:{field}", checked, passed, minimum)

def release(checks: Iterable[Check]) -> str:
    reports = list(checks)
    if not reports or any(c.status != "PASS" for c in reports):
        return "HOLD"
    return "RELEASE"

if __name__ == "__main__":
    orders = [{"order_id": 1, "region": "NORTH"},
              {"order_id": 2, "region": "SOUTH"},
              {"order_id": 3, "region": " "},
              {"order_id": 4}]
    result = completeness(orders, "region", Fraction(3, 4))
    print(result.rule, result.passed, result.checked,
          result.status, release([result]))
