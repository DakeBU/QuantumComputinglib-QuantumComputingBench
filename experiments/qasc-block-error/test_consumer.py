"""Exact witnesses, including nontrivial phases, singular pivots and equality."""
from fractions import Fraction as F
import unittest

from consumer import certify, guarantee, inward
from exact import (Q, ONE, ZERO, NormViolation, action, check_norm, difference, identity,
                   norm_sq, square, vector)

X = ((0, 1), (1, 0))
I = Q(0, 1)


class GlobalNorm(unittest.TestCase):
    def test_zero_pivot_cross_term(self):
        # The first column saturates the bound, but is not orthogonal to the second.
        d = square(((1, I), (0, 0)))
        with self.assertRaises(NormViolation) as ctx:
            check_norm(d, 1)
        w = ctx.exception.witness
        self.assertGreater(ctx.exception.excess, 0)
        self.assertEqual(ctx.exception.excess, norm_sq(action(d, w))-norm_sq(w))

    def test_coherent_error_missed_by_input_and_columns(self):
        # A−I has identical columns of length 1/2. Even the first input passes.
        a = ((F(3, 2), F(1, 2)), (0, 1))
        with self.assertRaises(NormViolation) as ctx:
            certify(identity(2), a, (1, 0), 1, F(1, 2))
        w = ctx.exception.witness
        self.assertGreater((w[0]+w[1]).weight(), norm_sq(w))
        check_norm(((F(1, 2), F(1, 2)), (0, 0)), F(3, 4))

    def test_eliminated_pivots_and_complex_witness(self):
        d = square(((1, 0, 0, 0), (0, F(3, 5), Q(0, F(9, 10)), 0),
                    (0, 0, 0, 0), (0, 0, 0, 0)))
        with self.assertRaises(NormViolation) as ctx:
            check_norm(d, 1)
        w = ctx.exception.witness
        self.assertEqual(w[0], ZERO)
        self.assertGreater(norm_sq(action(d, w)), norm_sq(w))
        check_norm(((F(3, 5), Q(0, F(4, 5))), (0, 0)), 1)

    def test_exact_threshold_beyond_float_precision(self):
        tiny = F(1, 10**200)
        check_norm(((1+tiny,),), 1+tiny)
        with self.assertRaises(NormViolation):
            check_norm(((1+tiny,),), 1)


class BranchChecks(unittest.TestCase):
    def test_nontrivial_clean_and_rejected_maps(self):
        # Controlled exchange between system wires and a signal rotation.
        c, s = F(3, 5), F(4, 5)
        u = ((0, c, 0, -s), (c, 0, -s, 0), (0, s, 0, c), (s, 0, c, 0))
        b = (c, Q(0, s))
        out = certify(u, X, b, F(5, 3), 0)
        self.assertEqual(out.probability, c*c)
        self.assertEqual(out.rejection_probability, s*s)
        self.assertEqual(out.accepted, (Q(0, c*s), Q(c*c)))
        self.assertEqual(out.rejected, (Q(0, s*s), Q(c*s)))
        self.assertEqual(out.distance_sq, (0, 0))
        self.assertEqual(out.fidelity, 1)
        self.assertEqual(out.expected_trials, F(25, 9))

    def test_saturation_of_both_conditional_bounds(self):
        a, b = F(4, 5), F(3, 5)
        u = ((a, 0, -b, 0), (b, 0, a, 0), (0, 0, 0, 1), (0, 1, 0, 0))
        out = certify(u, ((5, 0), (0, 0)), (1, 0), 4, 3)
        self.assertEqual(out.probability, 1)
        self.assertEqual(out.fidelity, F(16, 25))
        self.assertEqual(out.prior.fidelity_floor, out.fidelity)
        self.assertEqual(out.observed_fidelity_floor, out.fidelity)
        self.assertLessEqual(out.distance_sq[0], F(2, 5))
        self.assertGreaterEqual(out.distance_sq[1], F(2, 5))
        self.assertEqual(out.prior.probability_interval, (F(1, 4), 1))
        self.assertGreater(out.target_sq/16, 1)

    def test_strict_cap_and_tiny_margin(self):
        # α below the unconstrained tangency radius of 4.
        bound = guarantee(25, 3, 3)
        self.assertEqual(bound.fidelity_floor, F(25, 36))
        tiny = F(1, 10**100)
        bound = guarantee((1+tiny)**2, 1, 1, bits=3)
        self.assertTrue(bound.strict_margin)
        self.assertTrue(0 < bound.probability_interval[0] <= tiny**2)
        self.assertGreaterEqual(bound.attempts_cap, 1/tiny**2)

    def test_invariance_under_change_of_units(self):
        for a in (F(1, 10**100), F(10**100)):
            self.assertEqual(guarantee(a*a, 2*a, 0, bits=2).probability_interval,
                             (F(1, 4), F(1, 4)))
            self.assertEqual(guarantee(2*a*a, 3*a, a, bits=7),
                             guarantee(2, 3, 1, bits=7))
        # The upper endpoint is clipped at one only after rationalizing.
        self.assertEqual(guarantee(25, 3, 3).probability_interval, (F(4, 9), 1))
        self.assertEqual(guarantee(0, 1, 0).probability_interval, (0, 0))

    def test_phase_and_scalar_cases(self):
        for z, err, dist in ((I, 2, 2), (Q(-1), 2, 4), (ONE, 0, 0)):
            result = certify(((z,),), ((1,),), (I,), 1, err)
            self.assertEqual(result.probability, 1)
            self.assertEqual(result.rejected, ())
            self.assertEqual(result.fidelity, 1)
            self.assertEqual(result.distance_sq, (dist, dist))

    def test_no_normalization_of_zero(self):
        for a in (0, 1):
            out = certify(X, ((a,),), (1,), 1, a)
            self.assertEqual(out.probability, 0)
            self.assertIsNone(out.expected_trials)
            self.assertIsNone(out.distance_sq)
            self.assertIsNone(out.fidelity)
            self.assertFalse(out.prior.strict_margin)
        out = certify(((1,),), ((0,),), (1,), 1, 1)
        self.assertIsNone(out.fidelity)
        self.assertEqual(out.expected_trials, 1)

    def test_reject_bad_physical_inputs(self):
        valid = (identity(2), identity(2), (1, 0), 1, 0)
        for idx, bad in [(0, ((1, 0), (0, 0))), (0, identity(3)), (0, identity(1)),
                         (1, ((1, 0),)), (2, (1, 1)), (2, (1.0, 0)), (2, (True, 0)),
                         (3, 0), (3, -1), (4, -1)]:
            with self.subTest(index=idx, invalid=bad), self.assertRaises(ValueError):
                certify(*(valid[:idx]+(bad,)+valid[idx+1:]))
        with self.assertRaises(ValueError):
            guarantee(10, 1, 2)


class FixedTarget(unittest.TestCase):
    def test_naive_single_column_replacement_fails(self):
        target = ((Q(3, -2), Q(-3, -2)), (Q(1, 4), Q(-1, 1)))
        y = (Q(-3, -2), Q(1, 4))
        naive = tuple((y[i], row[1]) for i, row in enumerate(target))
        with self.assertRaises(NormViolation):
            check_norm(naive, 6)
        c = inward(target, (1, 0), y, 6, 6)
        self.assertEqual(c[1][1], Q(F(7, 23), F(-61, 23)))
        self.assertEqual(action(c, vector((1, 0))), y)
        check_norm(c, 6)
        check_norm(difference(c, target), 6)

    def test_complex_input_and_singular_case(self):
        b = (Q(0, F(3, 5)), Q(F(4, 5)))
        for y in (b, (ZERO, ZERO), (I, ZERO), (Q(F(1, 2)), Q(0, F(-1, 2)))):
            c = inward(identity(2), b, y, 1, 2)
            self.assertEqual(action(c, b), y)
        with self.assertRaises(ValueError):
            inward(identity(2), b, (2, 0), 1, 2)
        with self.assertRaises(ValueError):
            inward(identity(2), b, (0, 0), 1, F(1, 2))


if __name__ == "__main__":
    unittest.main()
