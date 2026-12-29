"""Check Gaussian synthesis on the full register, including supposedly clean wires."""
from fractions import Fraction as F
from itertools import combinations
from math import cos, sin, sqrt, tau
import unittest

from gates import line, lower
from synthesis import digits, pair_map, synthesize
from test_gates import ONE, ZERO, simulate


def physical(label, data):
    return sum(((label >> j) & 1) << wire for j, wire in enumerate(data))


class SynthesisTests(unittest.TestCase):
    def test_ordered_pair_columns(self):
        # exp(-i pi/4)/sqrt(2) = (1-i)/2. The same scalar on spectators is an error.
        factor = (F(1, 2), 0, F(-1, 2), 0)
        for data, scratch in [((1,), (0,)), ((2, 0), (1,)), ((3, 1, 4), (2, 0))]:
            width = len(data)+len(scratch)
            labels = range(1 << len(data))
            for a, b in combinations(labels, 2):
                trace = tuple(pair_map(a, b, data, scratch))
                if len(data) == 2:
                    trace = tuple(line(lower(trace)))
                for col in labels:
                    with self.subTest(data=data, a=a, b=b, col=col):
                        initial = physical(col, data)
                        expected = [ZERO]*(1 << width)
                        if col in (a, b):
                            expected[physical(a, data)] = factor
                            expected[physical(b, data)] = factor if col == a else tuple(-v for v in factor)
                        else:
                            expected[initial] = ONE
                        self.assertEqual(simulate(width, trace, initial), expected)

    def check_vector(self, vector, bits, data, scratch, route=False):
        trace = synthesize(vector, bits, data, scratch)
        width = max(data+scratch)+1
        expected = [ZERO]*(1 << width)
        for i, (x, y) in enumerate(vector):
            expected[physical(i, data)] = (F(x, 1 << bits), 0, F(y, 1 << bits), 0)
        self.assertEqual(simulate(width, trace, 0), expected)
        if route:
            self.assertEqual(simulate(width, line(lower(trace)), 0), expected)

    def test_units_and_redundant_denominators(self):
        for bits in (0, 1, 2, 3, 4, 17, 100):
            for x, y in ((1, 0), (0, 1), (-1, 0), (0, -1)):
                z = (x << bits, y << bits)
                for vector in ((z, (0, 0)), ((0, 0), z)):
                    self.check_vector(vector, bits, (1,), (0,))

    def test_signed_gaussian_vectors(self):
        for bits, vector in [
            (1, [(1, 0), (0, -1), (-1, 0), (0, 1)]),
            (2, [(3, 1), (1, -2), (0, 0), (-1, 0)]),
            (3, [(7, -2), (-3, -1), (1, 0), (0, 0)]),
        ]:
            self.check_vector(vector, bits, (2, 0), (1,), route=True)

    def test_digits_and_padding(self):
        for k in (4, 5, 9, 40):
            for bits in (1, 2, 3, 4, 6, 12, 33, 100):
                vector = digits(k, bits)
                (a, imag), (b, c) = vector[:2]
                scale = 1 << bits
                self.assertEqual(imag, 0)
                self.assertEqual(sum(x*x+y*y for x, y in vector), scale**2)
                # Compare with direct trig only while the digit grid exceeds float roundoff.
                if bits <= 33:
                    target = (1, cos(tau/2**k), sin(tau/2**k))
                    for x, y in zip((a, b, c), target):
                        self.assertTrue(0 <= x <= scale*y/sqrt(2) <= x+2)
                deficit = scale**2-a*a-b*b-c*c
                tail = [(1 << j, 0) for j in range(bits+1)
                        for _ in range((deficit >> (2*j)) & 3)]
                size = 1 << (1+len(tail)).bit_length()
                self.assertEqual(len(vector), size)
                self.assertEqual(list(vector[2:]), tail+[(0, 0)]*(size-2-len(tail)))
                if bits <= 4:
                    n = size.bit_length()-1
                    self.check_vector(vector, bits, tuple(range(n)), tuple(range(n, 2*n-1)))

    def test_invalid_registers_and_indices(self):
        for data, scratch in [((), (0,)), ((0,), ()), ((0, 1, 2), (3,)), ((0, 0), (1,)),
                              ((0, 1), (1,)), ((0,), (1, 1)), ((-1,), (0,)), ((0,), (-1,)),
                              ((True,), (0,)), ((0,), (1.0,))]:
            vector = [(1, 0)]+[(0, 0)]*((1 << len(data))-1)
            with self.assertRaises(ValueError):
                synthesize(vector, 0, data, scratch)
            with self.assertRaises(ValueError):
                tuple(pair_map(0, 1, data, scratch))
        for a, b in [(-1, 0), (0, 0), (1, 0), (0, 4), (0.0, 2), (0, True)]:
            with self.assertRaises(ValueError):
                tuple(pair_map(a, b, (0, 1), (2,)))

    def test_invalid_precision_and_vectors(self):
        for k, bits in [(3, 1), (4, 0), (4, -1), (4.0, 1), (4, True)]:
            with self.assertRaises(ValueError):
                digits(k, bits)
        for bits in (-1, False, 0.0):
            with self.assertRaises(ValueError):
                synthesize([(1, 0), (0, 0)], bits, (0,), (1,))
        for v in [[(1, 0)], [(1, 0), (1, 0)], [(0, 0), (0, 0)], [(True, 0), (0, 0)],
                  [(1, 0), (0,)], [(1, 0), 0], [(0, 1.0), (0, 0)]]:
            with self.assertRaises(ValueError):
                synthesize(v, 0, (0,), (1,))
