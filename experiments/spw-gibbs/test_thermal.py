"""Dense witnesses against site Hamiltonians and independent qubit Kraus maps."""
from fractions import Fraction as F
from functools import reduce
from itertools import product
from math import comb, exp, isqrt, sqrt
import unittest

import numpy as np
from numpy.testing import assert_allclose

from dense import conjugate, replay, replace
from normal_modes import Gate, compile_modes, inverse
from thermal import Program, XX, plan, rational_gate, thermal_coin


def local(n, j, a):
    return reduce(np.kron, [a if l == j else np.eye(2) for l in reversed(range(n))])


def site_h(c):
    n = c.n
    h = sum(float(c.field)*local(n, j, np.diag([0, 1])) for j in range(n)).astype(complex)
    for j in range(1, n):
        for a in (np.array([[0, 1], [1, 0]]), np.array([[0, -1j], [1j, 0]])):
            h -= float(c.coupling)*sqrt(j*(n-j))/(2*n)*local(n, j-1, a)@local(n, j, a)
    return h


def gibbs(c):
    vals, u = np.linalg.eigh(site_h(c))
    weights = np.exp(-float(c.beta)*(vals-vals.min()))
    return (u * (weights/weights.sum())) @ u.conj().T


def trace_norm(x):
    return sum(np.linalg.svd(x, compute_uv=False))


def random_rho(n):
    rng = np.random.default_rng(71+n)
    psi = rng.normal(size=2**n)+1j*rng.normal(size=2**n)
    return np.outer(psi, psi.conj()) / np.vdot(psi, psi)


def kraus(n, j, p):
    for a, b in product(range(2), repeat=2):
        k = np.zeros((2, 2))
        k[a, b] = sqrt(p if a else 1-p)
        yield local(n, j, k)


class ThermalTests(unittest.TestCase):
    def test_coin_endpoints_and_absurd_exponents(self):
        for b in (1, 2, 5, 17):
            for x in [F(0), F(1, 10**200), F(5, 7), F(16), F(10**500)]:
                count, e = thermal_coin(x, b)
                self.assertEqual(thermal_coin(-x, b), (2**b-count, e))
                self.assertTrue(1 <= count <= 2**(b-1))
                self.assertTrue(0 <= e <= F(1, 2**b))
                p = 0 if x > 700 else 1/(1+exp(float(x)))
                self.assertLessEqual(abs(p-count/2**b), float(e)+2e-16)
        self.assertEqual(thermal_coin(0, 27), (2**26, 0))

    def test_rational_givens(self):
        for b in (1, 3, 17):
            for g in (*compile_modes(11), Gate(0, -1, 1, F(10**80-1, 10**80)),
                      Gate(0, 1, -1, F(1, 10**80))):
                u = rational_gate(g, b)
                if u.kind == "z":
                    self.assertEqual(g, u)
                    continue
                for v in [u.cosine_sq, u.sine_sq]:
                    for x in (v.numerator, v.denominator):
                        self.assertEqual(isqrt(x)**2, x)
                self.assertEqual((u.cosine_sign, u.sine_sign), (g.cosine_sign, g.sine_sign))
                self.assertLessEqual(abs(complex(sqrt(u.cosine_sq), sqrt(u.sine_sq)) -
                                         complex(sqrt(g.cosine_sq), sqrt(g.sine_sq))), 2/2**b)

    def test_replacement_is_qubit_channel(self):
        assert_allclose(replace(np.diag([1, 0]), 0, 0.5), np.eye(2)/2)
        rho = random_rho(3)
        for j in range(3):
            ref = sum(k @ rho @ k.T for k in kraus(3, j, 0.4))
            assert_allclose(replace(rho, j, 0.4), ref, atol=1e-15)
        # A parity string on jumps would dephase the spectator.
        plus = np.ones((2, 2))/2
        state = np.kron(np.diag([0, 1]), plus)
        assert_allclose(replace(state, 1, 0.4), np.kron(np.diag([0.6, 0.4]), plus))

    def test_dense_physical_gibbs_with_reference(self):
        for c in [XX(1, -2, 1, 7), XX(3, 1, 0, 2), XX(3, 0, 1, 6),
                  XX(4, 0, 1, 60), XX(4, -1, 3, F(3, 2)), XX(3, 0, 3, 0)]:
            rho = random_rho(c.n+1)
            ref = np.trace(rho.reshape(2, 2**c.n, 2, 2**c.n), axis1=1, axis2=3)
            target = np.kron(ref, gibbs(c))
            for direct in (True, False):
                p = plan(c, F(1, 500), direct=direct)
                actual = replay(p, rho)
                self.assertLessEqual(trace_norm(actual-target), float(sum(p.errors().values()))+1e-13)
                assert_allclose(np.trace(actual), 1, atol=1e-13)
                self.assertGreaterEqual(np.linalg.eigvalsh(actual).min(), -1e-13)

    def test_finite_evolution_vs_unrounded_program(self):
        for c in (XX(3, -1, 1, 3), XX(3, 1, 0, 1), XX(3, 1, 2, 0)):
            trace = compile_modes(c.n) if c.coupling else ()
            rho = random_rho(c.n)
            exact = conjugate(inverse(trace), rho)
            for j, d in enumerate(c.energies):
                ks = kraus(c.n, j, 1/(1+exp(float(d*c.beta))))
                exact = (exact + sum(k @ exact @ k.T for k in ks))/2
            p = Program(c, 22, 1)
            delta = trace_norm(replay(p, rho)-conjugate(trace, exact))
            e = p.errors()
            self.assertLessEqual(delta, float(e["thermal"]+e["rotations"])+1e-14)
            self.assertEqual(bool(p.encode), bool(c.coupling))

    def test_kms_and_generator_spectrum(self):
        # Row-major state matrix S. Heisenberg adjoint S* is KMS symmetric.
        c = XX(3, -1, 2, 2)
        L = np.zeros((64, 64))
        roots = []
        for j, d in enumerate(c.energies):
            p = 1/(1+exp(float(c.beta*d)))
            roots.append(np.diag(np.sqrt([1-p, p])))
            L += sum(np.kron(k, k) for k in kraus(c.n, j, p)) - np.eye(64)
        root = reduce(np.kron, roots[::-1])
        w = np.kron(root, root)
        assert_allclose(L@w, w@L.T, atol=1e-14)
        self.assertGreater(np.max(abs(L.T@w-w@L)), 0.01)
        assert_allclose(L@(root@root).reshape(-1), 0, atol=1e-14)
        spectrum = [-k for k in reversed(range(4)) for _ in range(comb(3, k)*3**k)]
        assert_allclose(np.sort(np.linalg.eigvals(L)), spectrum, atol=1e-12)

    def test_tight_low_temperature(self):
        c = XX(4, 0, 1, 60)
        trace = compile_modes(4)
        # Positive modes start occupied, negative modes empty.
        rho = conjugate(trace, np.diag([int(i == 12) for i in range(16)]))
        p = Program(c, 32, 2)
        self.assertLess(abs(trace_norm(replay(p, rho)-gibbs(c))-float(p.errors()["mixing"])), 3e-6)

    def test_exact_sampling_thresholds(self):
        p = Program(XX(1, 1, 1, 1), 3, 2)
        events = []
        for i, j in product(range(4), range(8)):
            words = iter([(2, i), (3, j)])

            def bits(size):
                expected, value = next(words)
                self.assertEqual(size, expected)
                return value

            events.append(p.draw(bits)[0])
        self.assertEqual(events.count(None), 8)
        self.assertEqual(events.count(1), 3*p.thresholds[0])
        zero = Program(XX(2, 0, 1, 0), 5, 0)
        self.assertEqual(zero.draw(None), (None, None))
        self.assertFalse(any(zero.cost.values()))
        self.assertEqual(zero.errors()["mixing"], 2)
        assert_allclose(replay(zero, random_rho(2)), random_rho(2), atol=0)

    def test_budget_and_gate_counts(self):
        for n, direct in product((1, 2, 5, 9), (True, False)):
            p = plan(XX(n, 2, 3, F(1, 4)), F(1, 2000), direct=direct)
            self.assertLessEqual(sum(p.errors().values()), F(1, 2000))
            passes = 1 if direct else 2
            self.assertEqual(p.cost["givens"], passes*n*(n-1)//2)
            self.assertEqual(p.cost["z"], passes*(n//2))
            self.assertEqual(p.cost["fair_bits"], n*(p.bits+(p.k or 0)))
            self.assertEqual(p.errors(gate_op=1, reset_diamond=1)["hardware"],
                             n+2*passes*len(p.encode))
        p = Program(XX(8, 1, 1, 0), 1)
        self.assertEqual(p.encode, ())
        self.assertEqual(sum(p.errors().values()), 0)

    def test_reject_malformed(self):
        c = XX(1, -1, 0, 1)
        for f in (lambda: XX(0, 0, 0, 0), lambda: XX(True, 1, 0, 0), lambda: XX(1, 0., 0, 1),
                  lambda: XX(1, 1, -1, 1), lambda: XX(1, 1, 1, -1), lambda: Program(c, 1, -1),
                  lambda: Program(c, True), lambda: Program(c, 3).draw(lambda b: 2**b),
                  lambda: Program(c, 1).errors(gate_op=-1), lambda: plan(c, 0),
                  lambda: plan(c, 2), lambda: thermal_coin(1, 0)):
            with self.assertRaises(ValueError):
                f()


if __name__ == "__main__":
    unittest.main()
