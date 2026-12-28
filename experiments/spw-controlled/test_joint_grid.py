"""Direct modular-index tests for the paired Hermite cores."""
from fractions import Fraction as Q
import unittest

from joint_grid import certified_axis, joint_axis


def contract(cores, j, a=0):
    row = [Q(1)]
    for pos, block in enumerate(cores):
        shift = len(cores) - 1 - pos
        pair = 2*((a >> shift) & 1) + ((j >> shift) & 1)
        row = [sum(x*y for x, y in zip(row, col, strict=True) if x and y)
               for col in zip(*block[pair], strict=True)]
    value, = row
    return value


class JointGridTests(unittest.TestCase):
    def check_cores(self, m, k, length, bits):
        cores, error = joint_axis(m, k, length, bits)
        base, original_error = certified_axis(m, k, length, bits)
        self.assertEqual(error, original_error)
        self.assertTrue(0 < error <= Q(1, 1 << bits))
        self.assertEqual(len(cores), m)
        rank = 1
        for i, core in enumerate(cores):
            self.assertEqual(len(core), 4)
            next_rank = (1 if i == m-1 else 2)*len(base[i][0][0])
            self.assertTrue(1 <= next_rank <= 2*(2*k+5))
            for matrix in core:
                self.assertEqual(len(matrix), rank)
                for row in matrix:
                    self.assertEqual(len(row), next_rank)
                    self.assertTrue(all(type(x) is Q for x in row))
            rank = next_rank
        self.assertEqual(rank, 1)
        return cores, base

    def test_one_site_both_boundaries(self):
        cores, base = self.check_cores(1, 2, Q(1, 2), 35)
        v = base[0][0][0][0]
        self.assertGreater(v, 0)
        self.assertEqual([matrix[0][0] for matrix in cores[0]], [v, 1, 1, -v])

    def test_all_pairs_and_row_norms(self):
        for m, k, length in [(2, 0, 1), (3, 3, Q(1, 10)), (4, 2, Q(4, 3))]:
            with self.subTest(m=m):
                cores, base = self.check_cores(m, k, length, 37)
                n = 1 << m
                samples = [contract(base, t) for t in range(n)]
                norm2 = sum(v*v for v in samples)
                for a in range(n):
                    row = [contract(cores, j, a) for j in range(n)]
                    self.assertEqual(row, [(-1)**((a & j).bit_count()) * samples[(j-a) % n]
                                           for j in range(n)])
                    self.assertEqual(sum(x*x for x in row), norm2)

    def test_separated_cut_dominance(self):
        m = 4
        half = 1 << (m-1)
        cores, _ = self.check_cores(m, 1, half, 40)
        for a in range(2*half):
            row = [contract(cores, j, a) for j in range(2*half)]
            center = row.pop(a ^ half)
            self.assertEqual(center, (-1)**((a % half).bit_count()))
            self.assertLess(sum(map(abs, row)), 1)

    def test_fixed_length_walsh_estimate(self):
        m = 4
        n = 1 << m
        cores, allowance = joint_axis(m, 0, Q(1, 32), 34)
        for a in range(n):
            squared = sum((contract(cores, j, a) - (-1)**((a & j).bit_count()))**2
                          for j in range(n))
            self.assertLessEqual(squared, n*(Q(1, 8) + allowance)**2)

    def test_wide_borrow_and_wrap(self):
        m = 192
        half = 1 << (m-1)
        cores, base = self.check_cores(m, 0, Q(1, 4), 26)
        self.assertEqual(contract(cores, 0, 1), contract(base, 2*half-1))
        self.assertEqual(contract(cores, half, 1), contract(base, half-1))
        self.assertEqual(contract(cores, 1, half+1), -1)
        self.assertEqual(contract(cores, 3, half+3), 1)

    def test_invalid_input(self):
        for args in [(0, 1, 1, 1), (1, -1, 1, 1), (3, 2, 0.5, 1), (2, 0, 1, -1)]:
            with self.assertRaises(ValueError):
                joint_axis(*args)
