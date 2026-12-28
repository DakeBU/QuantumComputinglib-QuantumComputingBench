"""Check dyadic angles independently and compare outputs with unrounded grid data."""
import cmath
from fractions import Fraction as F
import math
import unittest

from precision import _acos, _double_atan, compile_dyadic
from test_boundary import apply, norm, tables


def cos_interval(x):
    # On [0,2] the tail after any positive index decreases in magnitude.
    # Consecutive odd and even truncations enclose cos(x).
    term = total = F(1)
    for j in range(1, 41):
        term *= -x*x / ((2*j-1)*(2*j))
        total += term
    return total - term, total


class PrecisionTests(unittest.TestCase):
    def check_angle(self, angle, cosine, tolerance):
        # Use monotonicity of cos on [0,2], independently of the atan code.
        left, right = max(F(0), angle - tolerance), angle + tolerance
        self.assertLess(right, 2)
        self.assertGreaterEqual(cos_interval(left)[0], cosine)
        self.assertLessEqual(cos_interval(right)[1], cosine)

    def test_dyadic_angles_by_exact_cosine_enclosures(self):
        for bits in (8, 27, 64):
            u = F(1, 1 << bits)
            for x in (F(0), F(1, 2) - u, F(1, 2), F(1, 2) + u, 1 - u, F(1)):
                self.check_angle(_double_atan(x, bits), (1 - x*x)/(1 + x*x), 2*u)
                self.check_angle(_acos(x, bits), x, 4*u)
            for c in (1 - u*u, 1 - u**3, F(1, 3)):
                self.check_angle(_acos(c, bits), c, 4*u)

    def test_joint_state_including_ideal_global_phase(self):
        cases = [
            ([(1, 1)], (0,), 0, -4),
            ([(1, 1)], (0,), 1, 4),
            ([(2, F(1, 3)), (2, F(9, 10))], (3, 0, 2), F(2, 3), F(-2, 7)),
            ([(3, F(1, 1 << 55))], (0, 1), F(1, 3), F(5, 9)),
            ([(4, 1 - F(1, 1 << 39))], (2, 0), 0, 1),
        ]
        for axes, subset, lam, phase in cases:
            g, f = tables(axes, subset, lam, phase)
            p = norm(f)**2 / norm(g)**2
            z = cmath.exp(1j * math.acos(1 - 1/(2*p)))
            desired = [(z-1)*v/norm(g) for v in f]
            for bits in (1, 9, 21):
                plan = compile_dyadic(axes, subset, lam, phase, bits)
                w = plan.circuit
                self.assertIsInstance(w.probability, F)
                self.assertLess(plan.joint_error_bound, F(1, 1 << bits))
                gates = w.amplified()
                self.assertEqual(len(gates), 7*w.n + 6*len(subset) + 15)
                for gate in gates:
                    if gate.name in ("Ry", "P"):
                        self.assertIsInstance(gate.angle, F)
                        self.assertEqual((1 << plan.fractional_bits) % gate.angle.denominator, 0)
                output = apply(2*w.n + 1, gates)
                error = norm([v - (desired[i] if i < len(f) else 0)
                              for i, v in enumerate(output)])
                self.assertLessEqual(error, plan.joint_error_bound)

    def test_wide_axis_does_not_expand_the_grid(self):
        # Binary64 would round this q to 1 before repeated squaring.
        plan = compile_dyadic([(80, 1 - F(1, 1 << 80))], [79], 0, 0, 25)
        self.assertGreater(plan.circuit.probability, F(7, 10))
        self.assertLess(plan.circuit.probability, F(3, 4))
        self.assertLess(plan.joint_error_bound, F(1, 1 << 25))
        self.assertEqual(len(plan.circuit.amplified()), 7*80 + 6 + 15)

    def test_invalid_precision_or_nonexact_data(self):
        for i, x in ((0, [(1, 0.8)]), (0, []), (1, [0, 0]), (2, 0.5), (2, 2),
                     (3, F(-41, 10)), (3, 0.1), (4, 0), (4, True), (4, 1.5)):
            args = [[(1, 1)], [0], 1, 0, 12]
            args[i] = x
            with self.assertRaises((TypeError, ValueError)):
                compile_dyadic(*args)


if __name__ == "__main__":
    unittest.main()
