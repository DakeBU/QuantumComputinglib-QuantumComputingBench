"""Small independent matrix checks of both projected blocks and discarded sectors."""
from fractions import Fraction as F
import math
import unittest

import numpy as np
from numpy.testing import assert_allclose

from selector import Chain, adjoint


def replay(gates, input_columns):
    """Apply each gate on the indicated little-endian basis pairs."""
    v = input_columns.copy()
    x = np.arange(len(v))
    for gate in gates:
        op, *args, target = gate
        bit = 1 << target
        if op in ("x", "cx", "ccx", "cz"):
            selected = np.ones(len(v), dtype=bool)
            for wire in args:
                selected &= (x >> wire) & 1 == 1
            if op == "cz":
                v[selected & (x & bit != 0)] *= -1
            else:
                v[selected] = v[x[selected] ^ bit]
        else:
            lo = x[x & bit == 0]
            hi = lo + bit
            if op == "h":
                a = b = c = math.sqrt(.5)
                d = -a
            elif op == "ry":
                p, sign = args
                half = sign*math.asin(math.sqrt(p))/2
                a = d = math.cos(half)
                c = math.sin(half)
                b = -c
            else:
                raise AssertionError(op)
            v[lo], v[hi] = a*v[lo]+b*v[hi], c*v[lo]+d*v[hi]
    return v


def local_terms(chain):
    """Build K, P, R and PQ from their actions on ordinary data indices."""
    n = chain.n
    x = np.arange(1 << n)
    identity = np.eye(len(x))
    z = [np.diag(1-2*((x >> j) & 1)) for j in range(n)]
    p = []
    for j in range(n):
        k = identity[x ^ (1 << j)]
        for neighbor in (j-1, j+1):
            if 0 <= neighbor < n:
                k = k @ z[neighbor]
        p.append((identity-k)/2)
    r = [(identity-axis)/2 for axis in z]
    pairs = [p[j] @ (identity-r[j+1]) for j in range(n-1)]
    return p, pairs, r


def expected(chain, tilted, hamiltonian):
    """Reference for *all* rows, including label garbage, on clean input."""
    p, pairs, fields = local_terms(chain)
    identity = np.eye(1 << chain.n)
    original = list(zip(chain.weights, p)) + list(zip(chain.pairs, pairs))
    original.extend(zip(chain.fields, fields))
    h = sum(float(w)*op for w, op in original)
    if tilted:
        terms = []
        for j, (w, g) in enumerate(zip(chain.weights, chain.fields)):
            radius = math.hypot(w, g)
            shift = (float(w+g)-radius)/2
            h -= shift*identity
            terms.append((radius, (float(w)*p[j]+float(g)*fields[j]-shift*identity)/radius))
        terms.extend(zip(chain.pairs, pairs))
    else:
        terms = original
    terms = [(float(w), op) for w, op in terms if w]
    total = sum(w for w, _ in terms)
    d = len(terms)
    state = np.zeros((2, 1 << d, *identity.shape))
    for j, (w, op) in enumerate(terms):
        state[:, 1 << j] = math.sqrt(w/total)*np.stack([identity-op, op])

    # Apply the reverse *two-wire* mixers without referring to the gate list.
    # Undo the final transfer, then rotate by the negative tail angle.
    x = np.arange(1 << d)
    for j in reversed(range(d-1)):
        state = state[:, x ^ ((x >> (j+1) & 1) << j)]
        weight = terms[j][0]
        rest = sum(w for w, _ in terms[j+1:])
        c, s = math.sqrt(weight/(weight+rest)), math.sqrt(rest/(weight+rest))
        lo = x[(x >> j) & 3 == 1]
        hi = lo + (2 << j)
        a, b = state[:, lo], state[:, hi]
        state[:, lo], state[:, hi] = c*a+s*b, c*b-s*a
    state = state[:, x ^ 1]
    if hamiltonian:
        state = state[::-1]
    block = h/total if hamiltonian else identity-h/total
    assert_allclose(state[0, 0], block, atol=2e-14, rtol=0)
    rows = state.reshape((-1, len(identity)))
    return np.vstack([rows, np.zeros_like(rows)]) if any(chain.pairs) else rows


class SelectorTests(unittest.TestCase):
    def test_all_ancilla_rows(self):
        rng = np.random.default_rng(3927)
        for a in (Chain([2], [], [0]), Chain([F(3, 5)], [], [F(4, 5)]),
                  Chain([5, 3], [0], [12, 0]), Chain([1, 3], [F(5, 7)], [0, 4]),
                  Chain([3, 12, 8], [1, 2], [4, 5, 15])):
            d = 1 << a.n
            for tilted in (False, True):
                for ham in (False, True):
                    resource = a.resources(ham, tilted)
                    ref = expected(a, tilted, ham)
                    self.assertEqual(ref.shape, (1 << resource["width"], d))
                    inputs = np.eye(len(ref), d)
                    stream = a.block(ham, tilted)
                    output = replay(stream, inputs)
                    assert_allclose(output, ref, atol=1e-14, rtol=0)
                    z = rng.normal(size=d) + 1j*rng.normal(size=d)
                    z /= np.linalg.norm(z)
                    assert_allclose(replay(stream, inputs @ z), ref @ z, atol=1e-14, rtol=0)

    def test_projection_needs_the_labels(self):
        a = Chain([1], [], [1])
        out = replay(a.block(), np.eye(1 << a.width, 1)).ravel()
        self.assertAlmostEqual(out[:2] @ out[:2], 5/8)
        flag_zero = out[:1 << a.flag]
        self.assertAlmostEqual(flag_zero @ flag_zero, 3/4)

    def test_full_inverse_including_unused_labels(self):
        a = Chain([3, 3], [1], [4, 0])
        for tilted in (False, True):
            for hamiltonian in (False, True):
                gates = a.block(hamiltonian, tilted)
                eye = np.eye(1 << a.resources(hamiltonian, tilted)["width"])
                output = replay(gates, eye)
                assert_allclose(replay(adjoint(gates), output), eye, atol=1e-14, rtol=0)
                # With several active labels, noncommuting predicates can run
                # in sequence even though the compressed block is Hermitian.
                self.assertGreater(np.max(abs(output-output.T)), .1)
        self.assertRaises(ValueError, adjoint, [("s", 0)])

    def test_trial_column(self):
        for a in (Chain([1], [], [0]), Chain([3, 1, 5, 12], [2, 0, 1], [4, 0, 12, 5])):
            d = 1 << a.n
            for tilt in (False, True):
                v = replay(a.trial(tilt), np.eye(d, 1)).ravel()
                expected_column = []
                for x in range(d):
                    sign = (-1)**(x & (x >> 1)).bit_count()
                    value = sign
                    for j, (w, g) in enumerate(zip(a.weights, a.fields)):
                        z = g/math.hypot(w, g) if tilt else 0
                        value *= math.sqrt((1 + (-1)**(x >> j & 1)*z)/2)
                    expected_column.append(value)
                assert_allclose(v, expected_column, atol=2e-15, rtol=0)

    def test_layout_and_counts(self):
        for n in (1, 2, 4, 32):
            for pairs in ([0]*(n-1), [j % 2 for j in range(1, n)]):
                a = Chain([3]*n, pairs, [4*(j % 2) for j in range(n)])
                b = sum(pairs)
                for tilted in (False, True):
                    d = n+b+(0 if tilted else n//2)
                    degrees = 2*(n-1)+sum((1+(j > 0))*x for j, x in enumerate(pairs))
                    for ham in (False, True):
                        costs = a.resources(ham, tilted)
                        self.assertEqual(costs["block"], dict(
                            h=2*b if tilted else 2*(n+b), x=2+2*b+int(ham),
                            cx=6*(d-1), cz=2*degrees, ccx=d+2*b,
                            ry=4*(d-1)+2*n*int(tilted)))
                        self.assertEqual(sum(costs["trial"].values()), 2*n-1)
                        self.assertEqual(costs["width"], n+d+1+int(b > 0))
                        self.assertEqual(costs["flag"], n+d)
                        self.assertEqual(costs["ancillas"], costs["width"]-n)
                        if not tilted:
                            self.assertEqual((a.width, a.flag, a.ancillas),
                                             (costs["width"], costs["flag"], costs["ancillas"]))
                        for op, *args in a.block(ham, tilted):
                            if op == "ry":
                                p, sign, *args = args
                                self.assertIs(type(p), F)
                                self.assertTrue(0 < p <= 1 and sign in (-1, 1))
                            self.assertEqual(len(args), len(set(args)))
                            self.assertTrue(all(0 <= i < costs["width"] for i in args))

    def test_fraction_arithmetic(self):
        w = F(np.int64(3*10**9), np.int64(7))
        values = [w]
        a = Chain(values, [], [F(4*10**9, 7)])
        values[0] = 0
        self.assertEqual(a.total, 10**9)
        self.assertEqual(a.radii, (F(5*10**9, 7),))
        self.assertEqual(a.shifted_total, a.radii[0])
        self.assertEqual(a.trial(True), (("ry", F(9, 25), 1, 0),))
        large = 1 << 2000
        b = Chain([large, 1], [0], [0, 0])
        self.assertEqual(b.block()[1], ("ry", F(1, large+1), 1, 3))

    def test_invalid_domains(self):
        for args in (([], [], []), ([1], [0], [1]), ([1], [], []),
                     ([1, 2], [-1], [0, 0]), ([1], [], [-1])):
            self.assertRaises(ValueError, Chain, *args)
        for bad in (0, -1, True, 1., np.int64(1), float("nan")):
            self.assertRaises(ValueError, Chain, [bad], [], [0])
        a = Chain([1], [], [1])
        self.assertRaises(ValueError, a.block, hamiltonian=1)
        for method in (a.trial, a.block, a.resources):
            self.assertRaises(ValueError, method, tilted=1)
            self.assertRaisesRegex(ValueError, "rational", method, tilted=True)


if __name__ == "__main__":
    unittest.main()
