import unittest
from fractions import Fraction
from quality import Check, completeness, release

class QualityTests(unittest.TestCase):
    def test_clean(self):
        self.assertEqual(completeness([{"x": "A"}], "x", Fraction(1)).status, "PASS")

    def test_missing_null_blank(self):
        c = completeness([{}, {"x": None}, {"x": "  "}, {"x": "A"}], "x", Fraction(1))
        self.assertEqual((c.checked, c.passed, c.status), (4, 1, "FAIL"))

    def test_zero_and_false_are_present(self):
        c = completeness([{"x": 0}, {"x": False}], "x", Fraction(1))
        self.assertEqual((c.passed, c.status), (2, "PASS"))

    def test_equal_boundary(self):
        self.assertEqual(Check("x", 4, 3, Fraction(3, 4)).status, "PASS")

    def test_under_boundary(self):
        self.assertEqual(Check("x", 100, 94, Fraction(95, 100)).status, "FAIL")

    def test_empty_unknown(self):
        self.assertEqual(completeness([], "x", Fraction(0)).status, "UNKNOWN")

    def test_hold_unknown(self):
        self.assertEqual(release([Check("x", 0, 0, Fraction(1))]), "HOLD")

    def test_hold_fail(self):
        self.assertEqual(release([Check("x", 1, 1, Fraction(1)), Check("y", 1, 0, Fraction(1))]), "HOLD")

    def test_release_all_pass(self):
        self.assertEqual(release([Check("x", 1, 1, Fraction(1))]), "RELEASE")

    def test_no_evidence_hold(self):
        self.assertEqual(release([]), "HOLD")

    def test_invalid_counts(self):
        with self.assertRaises(ValueError):
            Check("x", 1, 2, Fraction(1))

    def test_invalid_threshold(self):
        with self.assertRaises(ValueError):
            Check("x", 1, 1, Fraction(2))

if __name__ == "__main__":
    unittest.main()
