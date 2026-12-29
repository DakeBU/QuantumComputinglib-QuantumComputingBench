"""Consumer checks from rational populations and independently known short blocks."""
from fractions import Fraction as F
import unittest

from diagonal import compile_filter, design
from metrics import certify, interval, uniform_retries


class MetricsTests(unittest.TestCase):
    def test_zero_table_or_kernel(self):
        for table in ([0], [0, 0], [0, -2]):
            plan = compile_filter(table, 3, 0, alpha=7)
            self.assertEqual(plan.scale, 14 if any(table) else 1)
            result = certify(plan, [1]+[0]*(len(table)-1))
            self.assertEqual(result["success"], (0, 0))
            self.assertIsNone(result["infidelity"])
            self.assertIsNone(result["expected_attempts"])
        # A nonzero ideal output can round entirely to zero.
        self.assertGreater(certify(plan)["ideal_success"], 0)
        with self.assertRaisesRegex(ValueError, "cannot succeed"):
            uniform_retries(plan, F(1, 2))

    def test_scaled_signed_vector(self):
        plan = compile_filter([1, -1, 0, 0], 3, 0, alpha=2)
        r = certify(plan)
        self.assertEqual(r["ideal_success"], F(1, 8))
        self.assertEqual(r["success"], (F(1, 4),)*2)
        self.assertEqual(r["infidelity"], (0, 0))
        self.assertEqual(r["expected_attempts"], (4, 4))
        self.assertEqual(r["scaled_error"], tuple(2*x for x in r["normalized_error"]))
        # Window contains sqrt(2)-1.
        lo, hi = r["scaled_error"]
        self.assertTrue((1+lo)**2 < 2 < (1+hi)**2)

    def test_nonuniform_input_and_roundoff_loss(self):
        p = compile_filter([-1, 2], 2, 0)
        r = certify(p, [F(4, 5), F(1, 5)])
        self.assertEqual(r["ideal_success"], F(2, 5))
        self.assertEqual(r["success"], (F(1, 5),)*2)
        self.assertEqual(r["infidelity"], (F(1, 2),)*2)
        self.assertEqual(r["scaled_error"], (1, 1))

    def test_cancellation_at_low_display_precision(self):
        t = F(1, 10**60)
        p = compile_filter([1, 0], 4, 3, alpha=2)
        r = certify(p, [t, 1-t], places=4)
        self.assertEqual(r["success"][0], 75*t/1024)
        # p=t*25*(3+2 sqrt(2))/1024, so 1/p=1024*(3-2 sqrt(2))/(25t).
        lo, hi = r["expected_attempts"]
        self.assertTrue(0 < lo < hi)
        self.assertLessEqual(hi-lo, F(1, 16))
        self.assertGreater((3-lo*25*t/1024)**2, 8)
        self.assertLess((3-hi*25*t/1024)**2, 8)
        self.assertEqual(r["infidelity"], (0, 0))

    def test_bounds_sign_and_width(self):
        for a in range(-2, 3):
            for b in (F(-3, 5), F(0), F(1, 7)):
                lo, hi = interval((F(a), b), 10)
                self.assertLessEqual(hi-lo, F(1, 1024))
                if b:
                    u, v = sorted(((lo-a)/b, (hi-a)/b))
                    self.assertTrue(0 < u and u*u < 2 < v*v)
                else:
                    self.assertEqual((lo, hi), (a, a))

    def test_prospective_precision_bounds(self):
        for error in (F(1), F(1, 3), F(1, 12)):
            d = [-1, F(1, 10), F(-1, 7), 0]
            col = design(d, error)
            block = design(d, error, scope="block")
            self.assertLessEqual(block.phase.bits, col.phase.bits)
            self.assertLessEqual(col.clean_column_error2(), error**2)
            self.assertLessEqual(block.block_error_bound(), error)
            for plan in (col, block):
                r = certify(plan)
                self.assertLessEqual(r["normalized_error"][1], error)
                self.assertLessEqual(r["normalized_error"][0], plan.block_error_bound())

    def test_actual_padded_block(self):
        d = (1, -2, 0, 2)
        plan = compile_filter(d, 4, 3)
        r = certify(plan)
        self.assertEqual(r["block"][0], (F(5, 32), F(5, 32)))
        self.assertEqual(r["ideal_success"], F(9, 16))
        self.assertTrue(F(535, 1000) < r["success"][0] <= r["success"][1] < F(536, 1000))
        self.assertTrue(F(6, 1000) < r["infidelity"][0] <= r["infidelity"][1] < F(7, 1000))

    def test_budget_includes_uniform_preparation(self):
        p = compile_filter([1, 0, 0, 0], 2, 0)
        r = uniform_retries(p, F(1, 100))
        self.assertEqual(r["per_attempt"]["gates"], p.costs()["gates"]+2)
        self.assertEqual(r["attempt_limit"], 28)
        self.assertLess(F(3, 4)**r["attempt_limit"], F(1, 100))
        self.assertEqual(r["expected_wire_tests_upper"], 4*(p.width-p.n))
        self.assertEqual(r["expected_gates_upper"], 4*r["per_attempt"]["gates"])
        self.assertEqual(r["capped_gates"], 28*r["per_attempt"]["gates"])
        unit = compile_filter([-1], 2, 0)
        self.assertEqual(uniform_retries(unit, F(1, 2**1000))["attempt_limit"], 1)

    def test_reject_malformed_populations_and_costs(self):
        p = compile_filter([1], 2, 0)
        for weights in ([], [0], [F(-1)], [0, 1], [1.0], [True]):
            with self.assertRaises(ValueError):
                certify(p, weights)
        for failure in (-1, 0, 0.1, 1, True):
            with self.assertRaises(ValueError):
                uniform_retries(p, failure)
        for tol in (-1, 0, F(3, 2), False):
            with self.assertRaises(ValueError):
                design([1], tol)
        with self.assertRaises(ValueError):
            certify(p, places=0)


if __name__ == "__main__":
    unittest.main()
