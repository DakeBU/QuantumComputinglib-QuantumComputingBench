"""Compare the carry contraction to exact sums over physical basis states."""
from fractions import Fraction as F
import unittest

from correlation import accepted
from gradient import build
from test_gates import ZERO, phase, simulate


def prepared(m, bits):
    plan = build(0, m, 0, (), bits=bits)
    # Omit only Q, untouched during preparation. Retain Y, padding and scratch.
    trace = ((op, *(w-m for w in wires)) for op, *wires in plan.preparation)
    return simulate(plan.width-m, trace, 0)


def brute(state, m, k):
    # Amplitudes are coefficients of powers 0..3 of w = exp(i pi/4).
    mask = (1 << m)-1
    a = b = F(0)
    for i, z in enumerate(state):
        if z == ZERO:
            continue
        out = (i & ~mask) | ((i+k) & mask)
        for power, coeff in enumerate(state[out]):
            if coeff:
                _, u, v, w = phase(z, (-power) % 8)  # conjugate the bra
                a -= coeff*v
                b -= F(coeff*(u+w), 2)
    return a, b


class CorrelationTests(unittest.TestCase):
    def test_exact_angles_and_wrap(self):
        for m in (2, 3, 6):
            bits = 0 if m <= 3 else 5
            quarter = 1 << (m-2)
            for k in range(-5, 6):
                self.assertEqual(accepted(m, bits, k*quarter), ((0, 1, 0, -1)[k % 4], 0))
        self.assertEqual(accepted(3, 0, 1), (0, F(1, 2)))
        self.assertEqual(accepted(3, 8, -1), (0, F(-1, 2)))

    def test_padding_contribution(self):
        # The flip numerator is (5*(5-2i) + 1*1 + 2*2) at denominator 64.
        self.assertEqual(accepted(4, 3, 1), (F(5, 32), F(5, 32)))

    def test_full_padded_states(self):
        for m, bits in ((4, 1), (4, 3), (5, 3)):
            state = prepared(m, bits)
            for k in range(-(1 << (m-1)), 1 << (m-1)):
                with self.subTest(m=m, bits=bits, k=k):
                    self.assertEqual(accepted(m, bits, k), brute(state, m, k))

    def test_wide_signed_increment(self):
        k = 2**47 + 765
        a, b = accepted(56, 23, k)
        self.assertIsInstance(a, F)
        self.assertIsInstance(b, F)
        self.assertNotEqual((a, b), (0, 0))
        self.assertEqual(accepted(56, 23, -k), (-a, -b))
        self.assertEqual(accepted(56, 23, k+2**200), (a, b))

    def test_invalid_inputs(self):
        for args in [(1, 0, 0), (4, 0, 1), (2, -1, 1), (2.0, 0, 0),
                     (3, False, 1), (4, 1, True), (4, 1, 0.5)]:
            with self.assertRaises(ValueError):
                accepted(*args)
