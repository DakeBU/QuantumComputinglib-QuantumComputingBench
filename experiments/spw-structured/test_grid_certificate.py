"""Small independent rational enclosures and wide-grid regression checks."""
from fractions import Fraction as Q
from math import ceil, comb, factorial
import unittest

from grid_certificate import _radius, certified_axis


def pi_bounds():
    # 2 atan(1/3) + atan(1/7) is acute with tangent 1.
    # An even number of terms gives a lower bound. Add the first omitted
    # terms for an upper bound, then round outwards to control denominators.
    def term(i):
        return (-1)**i * sum(Q(w, (2*i+1)*q**(2*i+1)) for w, q in ((8, 3), (4, 7)))

    lower = sum(term(i) for i in range(64))
    scale = 1 << 128
    return Q(lower * scale // 1, scale), Q(ceil((lower + term(64)) * scale), scale)


PI_LO, PI_HI = pi_bounds()


def exp_bounds(x):
    """Enclose e^-x by reciprocating a positive series and its tail bound."""
    assert 0 <= x <= 8
    term = total = Q(1)
    for i in range(1, 65):
        term *= x / i
        total += term
    # The term ratios after degree 65 are below 1/2.
    return 1 / (total + 2*term*x/65), 1 / total


def sample_bounds(m, k, length, j):
    """Direct formula from README, using interval products on [0,1]."""
    scale = abs(Q(j, 1 << (m-1)) - 1) * length
    lo, hi = scale*PI_LO, scale*PI_HI
    if j >= 1 << (m-1) or lo > 1:
        return exp_bounds(hi)[0], exp_bounds(lo)[1]
    assert hi <= 1  # Fixtures avoid ambiguity in the independent enclosure.

    def poly(t):
        return sum(t**r * sum(Q(comb(k+r-s, k), factorial(s)) for s in range(r+1))
                   for r in range(k+1))

    e_lo, e_hi = exp_bounds(Q(1))
    return (e_lo*lo**(k+1)*poly(1-hi) + (1-hi)**(k+1)*poly(lo),
            e_hi*hi**(k+1)*poly(1-lo) + (1-lo)**(k+1)*poly(hi))


def contract(cores, j):
    row = [Q(1)]
    for pos, core in enumerate(cores):
        matrix = core[(j >> (len(cores)-1-pos)) & 1]
        row = [sum(a*b for a, b in zip(row, col, strict=True))
               for col in zip(*matrix, strict=True)]
    result, = row
    return result


class GridCertificateTests(unittest.TestCase):
    def check_train(self, m, k, length, bits):
        cores, allowance = certified_axis(m, k, length, bits)
        self.assertEqual(len(cores), m)
        self.assertIs(type(allowance), Q)
        self.assertTrue(0 < allowance <= Q(1, 1 << bits))
        rank = 1
        for core in cores:
            self.assertEqual(len(core), 2)
            width = len(core[0][0])
            self.assertTrue(1 <= width <= 2*k+5)
            for matrix in core:
                self.assertEqual(len(matrix), rank)
                for row in matrix:
                    self.assertEqual(len(row), width)
                    self.assertTrue(all(type(x) is Q for x in row))
            rank = width
        self.assertEqual(rank, 1)
        self.assertEqual(contract(cores, 1 << (m-1)), 1)
        return cores, allowance

    def check_small(self, m, k, length, bits):
        cores, allowance = self.check_train(m, k, length, bits)
        for j in range(1 << m):
            with self.subTest(j=j):
                lo, hi = sample_bounds(m, k, length, j)
                v = contract(cores, j)
                self.assertTrue(v - allowance <= lo <= hi <= v + allowance)

    def test_small_grids(self):
        for case in [(1, 0, Q(1, 8), 0), (1, 2, 2, 64), (2, 0, Q(1, 2), 20),
                     (4, 2, 1, 34), (5, 3, Q(5, 3), 60), (4, 5, Q(1, 11), 42)]:
            with self.subTest(case=case):
                self.check_small(*case)

    def test_cutoff_crossing_in_both_directions(self):
        # At m=1,k=0 the working precision is bits+2.
        inside = 1 / (PI_HI + Q(1, 1 << 120))
        outside = 1 / (PI_LO - Q(1, 1 << 120))
        self.assertTrue(PI_HI * inside < 1 < _radius(inside, 45))
        self.assertTrue(_radius(outside, 43) <= 1 < PI_LO * outside)
        self.check_small(1, 0, inside, 43)
        self.check_small(1, 0, outside, 41)

    def test_large_exponents(self):
        cores, allowance = self.check_train(4, 2, 1 << 1200, 40)
        # At every noncentral point |p| >= 2^1197. The zero approximation
        # has error <= 2^-41 because e > 2.
        self.assertGreaterEqual(allowance, Q(1, 1 << 41))
        for j in range(16):
            if j != 8:
                self.assertEqual(contract(cores, j), 0)

    def test_wide_without_table(self):
        m, k, length = 192, 1, Q(2, 3)
        cores, allowance = self.check_train(m, k, length, 22)
        for j in (0, 1 << 190, (1 << 192) - 1):
            lo, hi = sample_bounds(m, k, length, j)
            v = contract(cores, j)
            self.assertTrue(v - allowance <= lo <= hi <= v + allowance)

    def test_input_contract(self):
        for args in [(0, 2, 1, 6), (1, -1, 1, 8), (True, 2, 1, 6), (1, 2, 0, 8),
                     (1, 2, 1.0, 8), (2, 0, 1, -1), (1, 2, 1, False)]:
            with self.assertRaises(ValueError):
                certified_axis(*args)
