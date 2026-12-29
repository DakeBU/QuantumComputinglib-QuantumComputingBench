"""Standard-library checks independent of midpoint bisection and floating point."""

import unittest
from fractions import Fraction
from math import isqrt

from angles import sin_bounds, word


def compare_sine(x, k, q):
    """Return a value with sign(x - sin(k*pi/(2*q))) for small power-of-two q."""
    if k < 0:
        return -compare_sine(-x, -k, q)
    if k == 0:
        return x
    if k == q:
        return x - 1
    if x <= 0:
        return -1
    # On [0,1], 1 - 2*x**2 reverses order and maps sin(t) to sin(pi/2 - 2*t).
    return -compare_sine(1 - 2 * x * x, q // 2 - k, q // 2)


class TestAngles(unittest.TestCase):
    def test_sine_enclosures(self):
        for m in range(2, 10):
            q = 1 << (m - 2)
            for k in range(-q, q + 1):
                low, high = sin_bounds(k, m)
                self.assertIsInstance(low, Fraction)
                self.assertIsInstance(high, Fraction)
                self.assertLessEqual(compare_sine(low, k, q), 0)
                self.assertGreaterEqual(compare_sine(high, k, q), 0)
                self.assertLess(high - low, Fraction(1, 1 << (2 * m + 4)))
                self.assertEqual(sin_bounds(-k, m), (-high, -low))

    def test_angle_error_by_exact_order(self):
        for m in range(2, 9):
            q = 1 << (m - 2)
            for n in range(258):
                x = Fraction(n, 257)
                k = word(x, m)
                self.assertIs(type(k), int)
                self.assertTrue(0 <= k <= q)
                self.assertEqual(word(-x, m), -k)
                if k > 0:
                    self.assertGreater(compare_sine(x, 8 * k - 5, 8 * q), 0)
                if k < q:
                    self.assertLess(compare_sine(x, 8 * k + 5, 8 * q), 0)

    def test_ambiguous_half_step(self):
        # Approach the m=2 rounding threshold sqrt(1/2) from both sides.
        d = 1 << 1000
        n = isqrt(d * d // 2)
        for x in (Fraction(n, d), Fraction(n + 1, d)):
            self.assertEqual(word(x, 2), 0)
            self.assertEqual(word(-x, 2), 0)
            self.assertEqual(word(x, 3), 1)
        self.assertEqual(word(Fraction(71, 100), 2), 1)

    def test_extremes_and_high_precision(self):
        tiny = Fraction(1, 1 << 8192)
        for m in (2, 3, 23, 128, 513):
            q = 1 << (m - 2)
            for n in (-1, 0, 1):
                self.assertEqual(word(n, m), n * q)
                self.assertEqual(sin_bounds(n * q, m), (n, n))
            for s in (-1, 1):
                self.assertEqual(word(s * tiny, m), 0)
                self.assertEqual(word(s * (1 - tiny), m), s * q)
                self.assertEqual(word(Fraction(s, 2), m), round(Fraction(s * q, 3)))
            if m > 2:
                lo, hi = sin_bounds(q // 2, m)
                self.assertTrue(2 * lo * lo < 1 < 2 * hi * hi)

    def test_domain(self):
        for invalid in (False, True, 0.0, "0", None):
            for f in (word, sin_bounds):
                with self.assertRaises(TypeError):
                    f(invalid, 3)
                with self.assertRaises(TypeError):
                    f(0, invalid)
        for f in (word, sin_bounds):
            with self.assertRaises(ValueError):
                f(0, 1)
            with self.assertRaises(TypeError):
                f(0, Fraction(3))
        with self.assertRaises(TypeError):
            sin_bounds(Fraction(1), 3)
        for s in (-1, 1):
            with self.assertRaises(ValueError):
                word(Fraction(s * 8, 7), 10)
            with self.assertRaises(ValueError):
                sin_bounds(s * 3, 3)


if __name__ == "__main__":
    unittest.main()
