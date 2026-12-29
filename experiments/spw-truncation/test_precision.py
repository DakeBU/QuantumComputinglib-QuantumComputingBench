"""Check precision allocation, guarded arithmetic and analytical non-dense fixtures."""
from fractions import Fraction as F
import unittest

from compress import truncate
from examples import pairs, signed_chain


class PrecisionTests(unittest.TestCase):
    def test_sufficient_budget(self):
        for data in (pairs(3, F(1, 3)), signed_chain(5, F(1, 4))):
            for cap in (1, 2):
                p = truncate(*data, cap=cap)
                for radius in (F(1, 2), F(1, 500), F(1, 2**80)):
                    b = p.bits_for(radius)
                    self.assertLessEqual(p.roundoff_bound(b), radius)
                    self.assertGreater(p.roundoff_bound(b-1), radius)
                    r = p.rounded(b)
                    self.assertGreater(r.mass, 0)
                    self.assertLessEqual((1-radius)**2, r.mass)
                    self.assertLessEqual(r.mass, (1+radius)**2)
                    if not p.infidelity:
                        self.assertLessEqual(r.infidelity, radius**2)
                        self.assertTrue(r.within_distance2(4*radius**2))
        empty = truncate((1,), ())
        self.assertEqual(empty.bits_for(F(1, 8)), 0)
        for radius in (0, -1, 1, True, 0.5):
            with self.assertRaises(ValueError):
                empty.bits_for(radius)
        zero = truncate(*pairs(1, 1), cap=0)
        with self.assertRaises(ValueError):
            zero.roundoff_bound(5)

    def test_repeated_pairs(self):
        d, a = pairs(64, F(1, 16))
        p = truncate(d, a, cap=1)
        self.assertEqual(p.mass, F(257, 256)**64)
        self.assertEqual(p.kept, 1)
        self.assertEqual(p.infidelity, 1-F(256, 257)**64)
        self.assertEqual(p.losses[::2], (0,)*64)
        self.assertEqual(p.losses[1::2], tuple(F(257, 256)**k/256 for k in range(64)))
        self.assertEqual(p.rounded(0).infidelity, p.infidelity)
        self.assertEqual(truncate(d, a, cap=2).infidelity, 0)

    def test_rank_one_growth_and_guard(self):
        c = F(1)
        for n in range(2, 10):
            c = (256-c*c)/(256+c*c)
            data = signed_chain(n, F(1, 16))
            p = truncate(*data, cap=1, factor_bits=None)
            self.assertEqual(p.rows[0], ((1, c/16),))
            self.assertEqual(p.mass, F(257, 256)**n)
            self.assertGreaterEqual(c.denominator.bit_length(), 8*(2**(n-1)-1)+1)
        long = signed_chain(16, F(1, 16))
        with self.assertRaises(OverflowError):
            truncate(*long, cap=1)
        self.assertEqual(truncate(*long, cap=2).infidelity, 0)
        for value in (0, True, -1, F(10)):
            with self.assertRaises(ValueError):
                truncate(*data, factor_bits=value)
