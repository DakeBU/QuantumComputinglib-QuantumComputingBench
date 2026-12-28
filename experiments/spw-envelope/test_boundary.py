"""Small statevector replay, independent of the analytic probability calculation."""
import cmath
from collections import Counter
from dataclasses import replace
import math
import unittest

from boundary import compile_boundary


def apply(width, gates):
    state = [0j] * (1 << width)
    state[0] = 1
    for gate in gates:
        if len(set(gate.wires)) != len(gate.wires) or not all(0 <= j < width for j in gate.wires):
            raise ValueError("bad wires")
        mask = 1 << gate.wires[-1]
        controls = sum(1 << j for j in gate.wires[:-1])
        for i in range(len(state)):
            if i & mask or (i & controls) != controls:
                continue
            j = i | mask
            x, y = state[i], state[j]
            if gate.name == "Ry":
                c, s = math.cos(gate.angle/2), math.sin(gate.angle/2)
                state[i], state[j] = c*x - s*y, s*x + c*y
            elif gate.name == "P":
                state[j] = cmath.exp(1j * gate.angle) * y
            elif gate.name in ("X", "CX", "CCX"):
                state[i], state[j] = y, x
            else:
                raise ValueError(gate.name)
    return state


def tables(axes, subset, lam, phase):
    # Direct grid definition, independent of the bit-factorization and the XOR circuit.
    reference, target = [], []
    for word in range(1 << sum(m for m, _ in axes)):
        x, g = word, 1
        for width, q in axes:
            g *= q ** (x % (1 << width))
            x >>= width
        odd = sum((word >> j) & 1 for j in subset) % 2
        reference.append(g)
        target.append(g * (lam * cmath.exp(1j * phase) if odd else 1))
    return reference, target


def norm(v):
    return math.sqrt(sum(abs(z)**2 for z in v))


class BoundaryTests(unittest.TestCase):
    def check_circuit(self, axes, subset, lam, phase):
        result = compile_boundary(axes, subset, lam, phase)
        g, f = tables(axes, subset, lam, phase)
        n, k = result.n, len(subset)
        attempt = apply(n + 1, result.attempt)
        self.assertAlmostEqual(result.probability, norm(f)**2 / norm(g)**2)
        self.assertGreaterEqual(result.probability, 0.5)
        self.assertAlmostEqual(norm(attempt), 1)
        for actual, desired in zip(attempt[:1 << n], f):
            self.assertLess(abs(actual - desired / norm(g)), 1e-12)
        for word, actual in enumerate(attempt[1 << n:]):
            odd = sum((word >> j) & 1 for j in subset) % 2
            rejected = g[word] * cmath.exp(1j * phase) * math.sqrt(1 - lam**2) if odd else 0
            self.assertLess(abs(actual - rejected / norm(g)), 1e-12)
        self.assertEqual(Counter(q.name for q in result.attempt), dict(Ry=n+2, CX=2*k, P=1))
        gates = result.amplified()
        self.assertEqual(Counter(q.name for q in gates),
                         dict(Ry=3*(n+2), CX=6*k, P=5, X=2*n+4, CCX=2*n))
        output = apply(2*n + 1, gates)
        multiplier = cmath.exp(1j * result.matched_angle) - 1
        for actual, desired in zip(output[:1 << n], f):
            self.assertLess(abs(actual - multiplier * desired / norm(g)), 1e-12)
        self.assertAlmostEqual(norm(output[:1 << n]), 1)
        self.assertLess(norm(output[1 << n:]), 1e-12)  # flag and ALL dirty work sectors

    def test_success_endpoints_and_phases(self):
        for attenuation in [0, 0.5, 1]:
            for phi in [0, math.pi/2, -math.pi]:
                self.check_circuit([(1, 1.0)], [0], attenuation, phi)

    def test_anisotropic_mixed_radix_and_parity_orders(self):
        for subset in [(2,), (3, 0), (1, 3, 2), (3, 2, 1, 0)]:
            self.check_circuit([(2, 0.25), (1, 1), (1, 0.75)], subset, 0.35, -1.2)
        self.check_circuit([(3, 0.9), (2, 0.5)], (4, 2, 0), 0, math.pi/3)

    def test_rotation_error_bound(self):
        result = compile_boundary([(3, 0.65)], [2, 1], 0.5, 0.3)
        gates = result.amplified()
        delta = 0.0001
        actual = [replace(q, angle=q.angle + delta) if q.name in ("Ry", "P") else q for q in gates]
        dist = norm([a-b for a, b in zip(apply(7, gates), apply(7, actual))])
        self.assertGreater(dist, 0)
        self.assertLessEqual(dist, (3*(result.n+2)/2 + 5) * delta)

    def test_large_grid_emits_only_linear_gate_list(self):
        result = compile_boundary([(32, 0.98)] * 4, [0, 32, 64, 96], 0.2, 0.5)
        self.assertEqual(result.n, 128)
        self.assertEqual(len(result.amplified()), 7*128 + 6*4 + 15)

    def test_invalid_promises(self):
        for args in [([], [0], 1, 0), ([(0, 1)], [0], 1, 0), ([(1, 1.1)], [0], 1, 0),
                     ([(2, 0)], [0], 1, 0), ([(1, 1)], [], 1, 0), ([(1, 1)], [1], 1, 0),
                     ([(2, 1)], [1, 1], 1, 0), ([(2, 1)], [0], -0.1, 0), ([(1, 1)], [0], 1, math.nan)]:
            with self.assertRaises(ValueError):
                compile_boundary(*args)
