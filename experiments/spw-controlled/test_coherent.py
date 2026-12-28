"""Independent little-endian simulation of the literal emitted gate stream."""
from collections import Counter
from fractions import Fraction as F
import math
import unittest

import numpy as np

from coherent import (Axis, action_bound, compile_family, inverse, resources,
                      ripple, suffix)


def simulate(state, gates):
    a = np.array(state, dtype=complex, copy=True)
    indices = np.arange(len(a))
    for kind, operand, target in gates:
        if kind == "cx":
            a = a[indices ^ (((indices >> operand) & 1) << target)]
            continue
        if kind == "ry":
            t = float(operand)/2
            c, s = math.cos(t), math.sin(t)
            matrix = np.array([[c, -s], [s, c]])
        elif kind == "h":
            matrix = np.array([[1, 1], [1, -1]])/math.sqrt(2)
        elif kind in ("t", "tdg"):
            matrix = np.diag([1, np.exp((1 if kind == "t" else -1)*1j*math.pi/4)])
        else:
            raise ValueError("unexpected primitive")
        a = np.einsum("ij,ajk->aik", matrix, a.reshape(-1, 2, 1 << target)).reshape(-1)
    return a


def direct(axis):
    n = 1 << axis.width
    k = axis.order

    def bridge(t):
        return (1-t)**(k+1)*sum(math.comb(k+i-j, k)*t**i/math.factorial(j)
                                for i in range(k+1) for j in range(i+1))

    values = []
    for i in range(n):
        x = math.pi*float(axis.length)*(2*i/n-1)
        values.append(math.exp(-abs(x)) if x < -1 or x > 0 else
                      bridge(1+x)/math.e+bridge(-x))
    return np.array(values)/np.linalg.norm(values)


def sign(a, j):
    return (-1)**((a & j).bit_count())


class ShiftTests(unittest.TestCase):
    def test_ripple_exact_and_clean(self):
        for m in range(1, 7):
            n = 1 << m
            gates = tuple(ripple(m))
            for x in range(n):
                for a in range(n):
                    word = a*n + x
                    for _, *controls, target in gates:
                        if all((word >> i) & 1 for i in controls):
                            word ^= 1 << target
                    self.assertEqual(word, a*n + (a+x) % n)

    def test_primitive_relative_phases(self):
        for m in range(1, 5):
            n = 1 << m
            initial = np.zeros(2*n*n, complex)
            initial[:n*n] = np.arange(1, n*n+1) + 1j*np.arange(n*n)
            initial /= np.linalg.norm(initial)
            expected = np.zeros_like(initial)
            for a in range(n):
                for j in range(n):
                    expected[a*n+j] = sign(a, j)*initial[a*n + (j-a) % n]
            actual = simulate(initial, suffix(m))
            self.assertLess(np.linalg.norm(actual-expected), 1e-13)

    def test_superpositions_and_inverse(self):
        for m in range(1, 5):
            axis = Axis(m, 1, F(2, 3))
            n = 1 << m
            initial = np.zeros(1 << (2*m + resources(axis)["clean_work"]), complex)
            coeff = np.arange(n) + 1j*np.arange(n, 0, -1)
            coeff /= np.linalg.norm(coeff)
            initial[np.arange(n)*n] = coeff
            expected = np.zeros_like(initial)
            profile = direct(axis)
            for a in range(n):
                for j in range(n):
                    expected[a*n+j] = coeff[a]*sign(a, j)*profile[(j-a) % n]
            gates = compile_family(axis, 17)
            bound = action_bound(axis, gates, bits=56)
            actual = simulate(initial, gates)
            self.assertLessEqual(np.linalg.norm(actual-expected), float(bound.total)+2e-13)
            self.assertLess(bound.total, F(1, 100))
            self.assertLess(np.linalg.norm(simulate(actual, inverse(gates))-initial), 3e-13)

    def test_operator_norm_over_all_labels(self):
        axis = Axis(3, 0, F(1, 4))
        n = 1 << axis.width
        gates = compile_family(axis, 10)
        error_columns = []
        f = direct(axis)
        for a in range(n):
            initial = np.zeros(n*n << resources(axis)["clean_work"])
            initial[a*n] = 1
            err = simulate(initial, gates)
            for j in range(n):
                err[a*n+j] -= sign(a, j)*f[(j-a) % n]
            error_columns.append(err)
        values = np.linalg.svd(np.stack(error_columns, axis=1), compute_uv=False)
        self.assertLess(values[0]-values[-1], 1e-13)
        self.assertLessEqual(values[0], float(action_bound(axis, gates).total)+1e-13)

    def test_reject_wrong_sign_or_parameter_use(self):
        axis = Axis(2, 0, 1)
        gates = compile_family(axis)
        for prefix in (("ry", 1, 2), ("cx", 3, 0), ("cx", 0, 2), ("h", 0, 0)):
            with self.assertRaises(ValueError):
                action_bound(axis, (prefix,)+gates)
        with self.assertRaises(ValueError):
            action_bound(axis, gates[:-3])
        with self.assertRaises(ValueError):
            action_bound(axis, gates[:-2]+(("cx", 2, 1), gates[-1]))
        # Return a loose bound rather than accepting a false good column.
        self.assertGreater(action_bound(axis, suffix(2)).total, F(1, 2))

    def test_counts_and_width(self):
        for m in (1, 2, 3, 5, 192):
            axis = Axis(m, 1, 1)
            plan = resources(axis)
            self.assertEqual(Counter(g[0] for g in suffix(m)), Counter(plan["suffix"]))
            self.assertEqual(plan["clean_work"], 3)
            for gate in ripple(m):
                self.assertEqual(len(set(gate[1:])), len(gate)-1)
                self.assertLessEqual(max(gate[1:]), 2*m)
        for m in (0, -1, 2.5, True):
            with self.assertRaises(ValueError):
                list(ripple(m))
