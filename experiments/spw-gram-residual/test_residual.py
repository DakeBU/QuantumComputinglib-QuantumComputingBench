"""Small synthetic checks against exact rational sums and explicit TT paths."""
from fractions import Fraction as F
from itertools import product
from math import ceil, prod
import random
import unittest

from residual import approximate, audit


def scalar(a, b=0):
    return ([[a]], [[b]])


def contraction(core, env, q, i, j):
    """Direct entry of sum_t A^t E (A^t)^T in real units."""
    return sum((F(a[i][k], q) * F(z, q) * F(a[j][l], q)
                for a in core for k, row in enumerate(env) for l, z in enumerate(row)),
               F(0))


def path_mass(dims, cores, q):
    """Enumerate every physical word and bond path, independently of Gram updates."""
    mass = F(0)
    for word in product((0, 1), repeat=len(cores)):
        amplitude = F(0)
        for path in product(*(range(d) for d in dims)):
            amplitude += prod(F(core[t][path[j]][path[j+1]], q)
                              for j, (core, t) in enumerate(zip(cores, word)))
        mass += amplitude**2
    return mass


class ResidualTests(unittest.TestCase):
    def check_approximation(self, dims, cores, input_bits):
        q = 1 << input_bits
        envs = approximate(dims, cores, input_bits)
        self.assertEqual(len(envs), len(dims))
        for j, (d, matrix) in enumerate(zip(dims, envs)):
            self.assertEqual(len(matrix), d)
            for i, row in enumerate(matrix):
                self.assertEqual(len(row), d)
                for k, entry in enumerate(row):
                    self.assertIs(type(entry), int)
                    expected = (round(q * contraction(cores[j], envs[j+1], q, i, k))
                                if j < len(cores) else q)
                    self.assertEqual(entry, expected)
        return envs

    def check_certificate(self, dims, cores, envs, input_bits, bits):
        q, grid = 1 << input_bits, 1 << bits
        c = audit(dims, cores, envs, input_bits, bits)
        for sequence, n in ((c.eps, len(cores)), (c.transfer, len(cores)),
                            (c.bounds, len(dims))):
            self.assertIsInstance(sequence, tuple)
            self.assertEqual(len(sequence), n)
            for x in sequence:
                self.assertIsInstance(x, F)
                self.assertGreaterEqual(x, 0)
                self.assertEqual((x * grid).denominator, 1)
        self.assertEqual(c.bounds[-1], 0)
        for j, core in enumerate(cores):
            residual2 = sum((F(z, q) - contraction(core, envs[j+1], q, i, k))**2
                            for i, row in enumerate(envs[j]) for k, z in enumerate(row))
            # Characterize the least grid majorant without computing any square root.
            self.assertGreaterEqual(c.eps[j]**2, residual2)
            if c.eps[j]:
                self.assertLess((c.eps[j] - F(1, grid))**2, residual2)
            transfer = sum(F(z, q)**2 for matrix in core for row in matrix for z in row)
            self.assertEqual(c.transfer[j], F(ceil(transfer * grid), grid))
            carried = F(ceil(c.transfer[j] * c.bounds[j+1] * grid), grid)
            self.assertEqual(c.bounds[j], c.eps[j] + carried)

        center = F(envs[0][0][0], q)
        self.assertIsInstance(c.mass_lower, F)
        self.assertIsInstance(c.mass_upper, F)
        self.assertEqual(c.mass_lower, center - c.bounds[0])
        self.assertEqual(c.mass_upper, center + c.bounds[0])
        self.assertIs(c.can_normalize, c.mass_lower > 0)
        true_mass = path_mass(dims, cores, q)
        self.assertLessEqual(c.mass_lower, true_mass)
        self.assertLessEqual(true_mass, c.mass_upper)
        return c

    def test_empty_train(self):
        envs = self.check_approximation((1,), (), 5)
        c = self.check_certificate((1,), (), envs, 5, 0)
        self.assertEqual((c.mass_lower, c.mass_upper), (1, 1))
        with self.assertRaises(AttributeError):
            c.bounds = ()

    def test_preceding_transfer_prevents_false_positive(self):
        # The second core annihilates every word, despite a positive stored center.
        c = self.check_certificate((1, 1, 1), (scalar(7), scalar(0)),
                                   ([[49]], [[1]], [[1]]), 0, 3)
        self.assertEqual(c.eps, (0, 1))
        self.assertGreater(49 - sum(c.eps), 0)
        self.assertEqual(c.bounds, (49, 1, 0))
        self.assertEqual(c.mass_lower, 0)
        self.assertFalse(c.can_normalize)

    def test_nearest_even_and_single_rounding(self):
        # At scale 2 each slice contributes a half unit. The sum is one unit.
        envs = self.check_approximation((1, 1), (scalar(1, 1),), 1)
        self.assertEqual(envs[0][0][0], 1)
        cores = (([[1, -2, 0, 3]], [[0, 1, 0, 0]]),
                 ([[1], [3], [-3], [5]], [[0], [0], [0], [0]]))
        envs = self.check_approximation((1, 4, 1), cores, 1)
        self.assertEqual(list(envs[1][0]), [0, 2, -2, 2])
        self.check_certificate((1, 4, 1), cores, envs, 1, 9)

    def test_mass_margin_can_be_lost_to_rounding(self):
        args = ((1, 1), (scalar(3),), ([[2]], [[4]]), 2)
        coarse = self.check_certificate(*args, 0)
        fine = self.check_certificate(*args, 4)
        self.assertEqual(coarse.mass_lower, F(-1, 2))
        self.assertEqual(fine.mass_lower, F(7, 16))
        self.assertTrue(fine.can_normalize)

    def test_nonsymmetric_irrational_norm_and_large_cancellation(self):
        # A one-unit skew entry survives below binary64 precision at this scale.
        m = 1 << 80
        cores = (([[m, m]], [[0, 0]]), ([[m], [-m]], [[0], [0]]))
        dims = (1, 2, 1)
        exact = self.check_approximation(dims, cores, 0)
        c = self.check_certificate(dims, cores, exact, 0, 12)
        self.assertEqual(c.bounds, (0, 0, 0))
        perturbed = ([[0]], [[m*m+1, 1-m*m], [-m*m, m*m]], [[1]])
        c = self.check_certificate(dims, cores, perturbed, 0, 8)
        self.assertEqual(c.eps, (2*m*m, F(363, 256)))

    def test_random_dyadics_and_zero_bonds(self):
        rng = random.Random(370)

        def matrix(rows, cols):
            return [[rng.randint(-11, 11) for _ in range(cols)] for _ in range(rows)]

        for dims in ((1, 1), (1, 2, 3, 1), (1, 3, 2, 2, 1), (1, 0, 1),
                     (1, 2, 0, 0, 3, 1)):
            for ib, bits in ((0, 0), (1, 7), (3, 1), (5, 5), (8, 0), (3, 19)):
                with self.subTest(dims=dims, input_bits=ib, bits=bits):
                    cores = [(matrix(d, e), matrix(d, e)) for d, e in zip(dims, dims[1:])]
                    given = [matrix(d, d) for d in dims[:-1]] + [[[1 << ib]]]
                    rounded = self.check_approximation(dims, cores, ib)
                    for envs in (given, rounded):
                        c = self.check_certificate(dims, cores, envs, ib, bits)
                        if 0 in dims:
                            self.assertFalse(c.can_normalize)

    def test_grid_refinement_on_fixed_environments(self):
        dims = (1, 2, 1)
        cores = (([[2, 1]], [[-1, 3]]), ([[2], [1]], [[-5], [2]]))
        envs = ([[3]], [[4, 1], [-2, 0]], [[4]])
        reports = [audit(dims, cores, envs, 2, b) for b in range(25)]
        for previous, current in zip(reports, reports[1:]):
            for name in ("eps", "transfer", "bounds"):
                for old, new in zip(getattr(previous, name), getattr(current, name)):
                    self.assertLessEqual(new, old)
            self.assertLessEqual(previous.mass_lower, current.mass_lower)
            self.assertGreaterEqual(previous.mass_upper, current.mass_upper)
        self.assertGreater(reports[0].bounds[0], reports[-1].bounds[0])
        self.assertFalse(reports[-1].can_normalize)

    def test_word_budget_must_cover_intermediates(self):
        # Squaring the residual needs a positive signed word for 2^120.
        args = ((1, 1), (scalar(-(1 << 30)),), ([[0]], [[1]]), 0, 0)
        c = self.check_certificate(*args)
        self.assertEqual(c.peak_bits, 122)
        self.assertEqual(audit(*args, word_bits=c.peak_bits).bounds, c.bounds)
        with self.assertRaises(OverflowError):
            audit(*args, word_bits=c.peak_bits-1)
        for width in (0, -1, True):
            with self.subTest(width=width), self.assertRaises(ValueError):
                audit(*args, word_bits=width)

    def test_trace_counts_for_rectangular_and_zero_bonds(self):
        # Two slices, two passes from 1 to 2 and back. Each stage needs 12
        # multiply-adds for the contractions and 4 for the squared entries.
        # The two residual matrices together need 10 products and 10 sums
        # (including differences). Each stage adds four products and one sum
        # for the three roundings. Setup and decoding cost 5 products, 2 sums.
        dense = (([[1, 2]], [[3, 4]]), ([[1], [2]], [[3], [4]]))
        empty = (([[]], [[]]), ([], []))
        for dims, cores, expected in (((1,), (), (5, 2, 0, 0)),
                                      ((1, 2, 1), dense, (55, 46, 2, 6)),
                                      ((1, 0, 1), empty, (15, 6, 2, 6))):
            with self.subTest(dims=dims):
                envs = self.check_approximation(dims, cores, 3)
                c = self.check_certificate(dims, cores, envs, 3, 7)
                self.assertEqual((c.products, c.sums, c.roots, c.ceilings), expected)

    def test_reject_invalid_shapes_grids_and_terminal(self):
        args = ((1, 1), (scalar(1),), ([[1]], [[1]]), 0, 0)
        for index, bad in ((0, ()), (0, (2, 1)), (0, (1, 0)), (0, (1, -1, 1)),
                           (0, (1, True)), (1, ()), (1, (([[1]],),)),
                           (1, (([[1, 2]], [[0]]),)), (1, (scalar(1.0),)),
                           (2, ([[1]], [[0]])), (2, ([[1]],)), (2, ([[True]], [[1]])),
                           (2, ([[1], [2]], [[1]])), (3, -1), (4, False), (4, -1)):
            case = list(args)
            case[index] = bad
            with self.subTest(index=index, bad=bad), self.assertRaises(ValueError):
                audit(*case)
        with self.assertRaises(ValueError):
            approximate((1, 1), (scalar(True),), 0)


if __name__ == "__main__":
    unittest.main()
