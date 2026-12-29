"""Check exact residual and probability enclosures, including degenerate blocks."""
from fractions import Fraction as F
from itertools import product
import unittest

from certificate import certify
from examples import TERMS, WEIGHTS, decimal_bound
from lcu import build
from test_trace import column, LAYOUTS, ONE, ZERO, inner


def clean_matrix(plan):
    cols = [column(plan.circuit("logical"), j) for j in (0, 1)]
    return [cols[j].get(i, ZERO) for i in (0, 1) for j in (0, 1)]


class CertificateTests(unittest.TestCase):
    def test_return_row_and_full_block(self):
        for mode, placement in LAYOUTS:
            for flip in (None, 0, 3):
                p = build((1, 2), TERMS[1:3], 1, mode=mode, placement=placement, flip_address=flip)
                # Omit SELECT to test the implemented return rather than block success.
                trace = (*p._prepare(), *p._align(), *p._unprepare())
                returned = column(trace, 0)
                returned[0] = tuple(a-b for a, b in zip(returned.get(0, ZERO), ONE))
                self.assertEqual(inner(returned, returned), (p.errors()["return_squared"], 0, 0, 0))
                c = certify(p)
                n = c["denominator"]
                expected = [(F(x, n), 0, F(y, n), 0) for x, y in c["numerator"]]
                self.assertEqual(clean_matrix(p), expected)

    def test_display_rounds_outwards(self):
        for x in (F(0), F(1), F(157, 512), F(1, 1024), F(2, 7), F(19, 2)):
            lo, hi = (F(decimal_bound(x, up)) for up in (False, True))
            self.assertLessEqual(lo, x)
            self.assertGreaterEqual(hi, x)
            self.assertLessEqual(hi-lo, F(1, 10**7))

    def test_matched_example(self):
        for mode in ("table", "alias", "direct"):
            p = build(WEIGHTS, TERMS, 3, mode=mode)
            self.assertEqual(p.errors()["normalized_upper"], F(3, 80))
            c = certify(p, bits=64)
            for key in ("min_success", "max_success"):
                self.assertEqual(c[key], (F(157, 512),)*2)
            for key, scale in (("normalized_error", 1), ("scaled_error", 10)):
                lo, hi = c[key]
                self.assertLess(lo**2, F(scale*scale, 2560))
                self.assertGreater(hi**2, F(scale*scale, 2560))
                self.assertEqual(hi-lo, F(1, 2**64))

    def test_rank_loss_and_cancellation(self):
        for phase in (0, 2):
            p = build((1, 1), [(0, 0, 0), (0, 1, phase)], 0)
            c = certify(p)
            self.assertEqual(c["min_success"], (0, 0))
            self.assertEqual(c["max_success"], (1, 1))
        for terms in ([(0, 0, 0), (0, 0, 2)], [(1, 1, 1), (1, 1, 3)]):
            c = certify(build((1, 1), terms, 0))
            self.assertEqual(c["min_success"], (0, 0))
            self.assertEqual(c["max_success"], (0, 0))
        p = build((1, 5), [(0, 0, 0), (0, 0, 0)], 1)
        self.assertGreater(p.table.error_l1, 0)
        self.assertEqual(certify(p)["scaled_error"], (0, 0))

    def test_nonscalar_probability_interval(self):
        # (2I + X + Z)/4 has success eigenvalues (3 ± 2 sqrt(2))/8.
        p = build((2, 1, 1, 0), [(0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 0)], 0)
        for bits in (0, 1, 32, 120):
            c = certify(p, bits)
            lo, hi = c["min_success"]
            self.assertGreater((3-8*lo)**2, 8)
            self.assertLess((3-8*hi)**2, 8)
            self.assertEqual(c["max_success"], (F(3, 4)-hi, F(3, 4)-lo))
            self.assertLessEqual(hi-lo, F(1, 2**bits))

    def test_exact_dyadic_residuals(self):
        for x, z, phase in product(range(2), range(2), range(4)):
            p = build((7,), [(x, z, phase)], 3, flip_address=4)
            self.assertEqual(certify(p, bits=2)["normalized_error"], (F(1, 4),)*2)
            self.assertEqual(certify(p, bits=2)["scaled_error"], (F(7, 4),)*2)
            self.assertEqual(p.errors()["return_squared"], F(1, 2))

    def test_large_alias_and_invalid_inputs(self):
        p = build((1, 2), TERMS[:2], 64)
        self.assertLess(p.costs("logical")["gates"], 100000)
        self.assertLessEqual(certify(p, 80)["normalized_error"][1], F(1, 2**64))
        for v in (True, 0.5, -1):
            with self.assertRaises(ValueError):
                certify(p, v)
        for kwargs in (dict(mode="bad"), dict(placement="other"),
                       dict(mode="direct", placement="swap"), dict(flip_address=4),
                       dict(flip_address=False)):
            with self.assertRaises(ValueError):
                build((1, 2), TERMS[:2], 1, **kwargs)
        for bad in (None, [], [(0, 1, 4)], [(1, False, 0)], [(0, 1)], [(2, 1, 3)]):
            with self.assertRaises(ValueError):
                build((1,), bad, 0)
        with self.assertRaises(ValueError):
            p.costs("unknown")
