"""Regression checks against the target vector and the fixed-label bound."""
import unittest
from fractions import Fraction as Q
from itertools import product

from envelope import Amplitude as Z, evaluate

ZERO, ONE, I = Z(0), Z(1), Z(0, 1)


class EnvelopeTest(unittest.TestCase):
    def test_complex_ratio_and_phase_fault(self):
        f = (ONE, I, ZERO, ZERO)
        g = (ONE, Z(1, -1), I, ZERO)
        result = evaluate(f, g, 1)
        self.assertEqual(result.ratios, (ONE, Z(Q(-1, 2), Q(1, 2)), ZERO, ZERO))
        self.assertEqual(result.accepted_times_g_norm, f)
        self.assertEqual(result.success, Q(1, 2))
        self.assertEqual(result.max_success, result.success)

        # Negating just r_1 preserves probabilities but gives <f,wrong> = 0.
        wrong = g[1] * (Z(-1) * result.ratios[1])
        self.assertEqual(wrong.weight(), I.weight())
        self.assertEqual(Z(0, -1) * wrong, Z(-1))
        bad = evaluate((ONE, Z(0, -1), ZERO, ZERO), g, 1)
        self.assertEqual(bad.ratios, (ONE, Z(-1) * result.ratios[1], ZERO, ZERO))
        # The flag is the high bit, so all four accept weights precede rejection.
        def distribution(run):
            good = [a.weight() / 4 for a in run.accepted_times_g_norm]
            reject = [a.weight() * (1 - r.weight()) / 4 for a, r in zip(g, run.ratios)]
            return good + reject
        self.assertEqual(distribution(result), [Q(1, 4), Q(1, 4), 0, 0, 0, Q(1, 4), Q(1, 4), 0])
        self.assertEqual(distribution(bad), distribution(result))

    def test_probability_one_requires_saturation_on_occupied_labels(self):
        g = (I, Z(0, -2), ZERO)
        exact = evaluate((Z(-2), Z(0, 4), ZERO), g, 2)
        self.assertEqual((exact.success, exact.failure), (1, 0))
        loose = evaluate((Z(-2), Z(0, 3), ZERO), g, 2)
        self.assertEqual(loose.success, Q(13, 20))
        self.assertEqual(loose.success, loose.max_success)

    def test_small_complex_tables(self):
        # At C=2 the pointwise bound holds for this alphabet on support.
        tables = list(product((ZERO, ONE, I, Z(-1, 1)), repeat=2))[1:]
        for f, g in product(tables, repeat=2):
            if any(a != ZERO and b == ZERO for a, b in zip(f, g)):
                with self.assertRaisesRegex(ValueError, "support"):
                    evaluate(f, g, 2)
                continue
            result = evaluate(f, g, 2)
            self.assertEqual(result.accepted_times_g_norm,
                             tuple(Z(a.real / 2, a.imag / 2) for a in f))
            p = sum(a.weight() for a in f) / (4 * sum(b.weight() for b in g))
            self.assertEqual(result.success, p)
            self.assertEqual(result.success + result.failure, 1)
            self.assertGreater(p, 0)
            self.assertLessEqual(p, result.max_success)
            self.assertLessEqual(result.max_success, 1)

    def test_pointwise_bound_even_when_average_fits(self):
        # ||f||^2/||g||^2 = 25/32, but |r_1| would exceed one.
        with self.assertRaisesRegex(ValueError, "pointwise bound fails at label 1"):
            evaluate((ZERO, Z(Q(5, 4))), (ONE, ONE), 1)

    def test_sharp_uniform_bound_and_slack_scale(self):
        for m in (1, 2, 5, 16):
            f, g = (ONE,) + (ZERO,) * (m - 1), (ONE,) * m
            tight = evaluate(f, g, 1)
            slack = evaluate(f, g, Q(3, 2))
            self.assertEqual(tight.success, Q(1, m))
            self.assertEqual(tight.max_success, tight.success)
            self.assertEqual(slack.max_success, tight.success)
            self.assertEqual(slack.success, Q(4, 9 * m))

    def test_invalid_normalizers_and_dimensions(self):
        for f, g, c in (((), (), 1), ((ZERO,), (ONE,), 1), ((ONE,), (ZERO,), 1),
                        ((ONE,), (ONE, I), 1), ((I,), (I,), 0), ((I,), (I,), -1)):
            with self.assertRaises(ValueError):
                evaluate(f, g, c)
        with self.assertRaises(TypeError):
            evaluate((ONE,), (ONE,), 1.0)
        with self.assertRaises(TypeError):
            Z(0.5)
