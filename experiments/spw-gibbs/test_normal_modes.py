"""Independent suffix norms, path eigenvectors and exterior-power amplitudes."""
from fractions import Fraction as F
from math import comb, sqrt
import unittest

import numpy as np
from numpy.testing import assert_allclose

from normal_modes import Gate, apply, compile_modes, inverse


def monic_norms(n, start):
    """Successive Schur complements of the suffix moment matrix, exactly."""
    size = n-start
    moments = [F(sum(comb(n-1, i)*i**k for i in range(start, n)))
               for k in range(2*size-1)]
    gram = [moments[k:k+size] for k in range(size)]
    for j in range(size):
        yield gram[j][j]
        for row in gram[j+1:]:
            factor = row[j]/gram[j][j]
            for k in range(j+1, size):
                row[k] -= factor*gram[j][k]


def krawtchouk(n):
    """Direct coefficients of (1-z)^i (1+z)^(N-i)."""
    degree = n-1
    modes = np.empty((n, n))
    for i in range(n):
        for j in range(n):
            coeff = sum((-1)**r * comb(i, r) * comb(degree-i, j-r)
                        for r in range(j+1))
            modes[i, j] = coeff*sqrt(comb(degree, i)/(2**degree*comb(degree, j)))
    return modes


class ModeTests(unittest.TestCase):
    def test_exact_weights(self):
        for n in range(1, 11):
            norms = [list(monic_norms(n, i)) for i in range(n)]
            elimination = iter(inverse(compile_modes(n)))
            for j in range(n-1):
                for i in reversed(range(n-j-1)):
                    g = next(elimination)
                    self.assertEqual((g.kind, g.wire), ('givens', i+j))
                    self.assertIsInstance(g.cosine_sq, F)
                    self.assertEqual(g.sine_sq, norms[i+1][j]/norms[i][j])
            self.assertEqual(list(elimination),
                             [Gate(k, 1, 0, 1) for k in reversed(range(1, n, 2))])

    def test_path_spectrum(self):
        for n in range(1, 10):
            trace = compile_modes(n)
            sites = 1 << np.arange(n)
            columns = []
            for k in sites:
                ket = np.zeros(1 << n)
                ket[k] = 1
                columns.append(apply(trace, ket)[sites])
            transform = np.column_stack(columns)
            assert_allclose(transform, krawtchouk(n), atol=2e-15, rtol=0)
            edges = [sqrt(j*(n-j)) for j in range(1, n)]
            hopping = np.diag(edges, 1) + np.diag(edges, -1)
            assert_allclose(hopping @ transform, transform*(n-1-2*np.arange(n)),
                            atol=2e-14, rtol=0)

    def test_all_fermionic_minors(self):
        for n in range(1, 7):
            trace = compile_modes(n)
            modes = krawtchouk(n)
            occupied = [[k for k in range(n) if bits >> k & 1] for bits in range(1 << n)]
            for source, cols in enumerate(occupied):
                ket = np.zeros(1 << n)
                ket[source] = 1
                expected = [np.linalg.det(modes[np.ix_(rows, cols)])
                            if len(rows) == len(cols) else 0 for rows in occupied]
                assert_allclose(apply(trace, ket), expected, atol=3e-15, rtol=0)

    def test_adjoint_on_complex_input(self):
        rng = np.random.default_rng(458)
        for n in (1, 3, 7, 9):
            trace = compile_modes(n)
            psi = rng.normal(size=1 << n) + 1j*rng.normal(size=1 << n)
            psi /= np.linalg.norm(psi)
            before = psi.copy()
            out = apply(trace, psi)
            np.testing.assert_array_equal(psi, before)
            self.assertAlmostEqual(np.linalg.norm(out), 1)
            assert_allclose(apply(inverse(trace), out), psi, atol=2e-15, rtol=0)
            self.assertEqual(inverse(inverse(trace)), trace)

    def test_local_convention(self):
        gate = Gate(0, 1, 1, F(9, 25))
        assert_allclose(apply((gate,), [2, 1, 1j, -1]), [2, .6+.8j, -.8+.6j, -1])
        assert_allclose(apply(compile_modes(2), [0, 0, 0, 1]), [0, 0, 0, -1])

    def test_compile_without_dense_state(self):
        n = 40
        trace = compile_modes(n)
        self.assertEqual(sum(g.kind == 'givens' for g in trace), n*(n-1)//2)
        self.assertEqual(sum(g.kind == 'z' for g in trace), n//2)
        self.assertGreater(max(g.cosine_sq.denominator.bit_length() for g in trace), 64)

    def test_invalid_inputs(self):
        for n in (0, -1, 1.5, True):
            with self.assertRaises(ValueError):
                compile_modes(n)
        for args in ((-1, 1, 0, 1), (0, 1, 1, 1), (0, 1, 1, .5),
                     (0, 0, 1, F(1, 2)), (0, -1, 0, 1), (0, 1, 2, F(1, 2))):
            with self.assertRaises(ValueError):
                Gate(*args)
        for ket in ([], [1], [1, 0, 0], [[0, 1]], [0, np.inf]):
            with self.assertRaises(ValueError):
                apply((), ket)
        for gate in (Gate(1, 1, 0, 1), Gate(0, 1, 1, F(1, 2)), None):
            with self.assertRaises(ValueError):
                apply((gate,), [1, 0])


if __name__ == '__main__':
    unittest.main()
