"""Small statevectors from independent direct-grid evaluation and primitive replay."""
from collections import Counter
from fractions import Fraction as F
import math
import unittest

import numpy as np

from structured import (Axis, Layout, core_error, coupled_tt, cz_gates, numeric_circuit,
                        numeric_stages, round_angles)


def samples(axis):
    """Evaluate the factored source directly, without TT cutoffs or subdivision."""
    k = axis.order
    n = 1 << axis.width
    values = []
    for j in range(n):
        p = math.pi*float(axis.length)*(2*j/n-1)
        if p < -1 or p > 0:
            values.append(math.exp(-abs(p)))
        else:
            def endpoint(t):
                return (1-t)**(k+1) * sum(
                    math.comb(k+r-m, k)*t**r/math.factorial(m)
                    for r in range(k+1) for m in range(r+1))
            values.append(math.exp(-1)*endpoint(1+p) + endpoint(-p))
    return np.array(values)


def direct(layout, errors=None):
    """Little-endian product with signs derived from local axis indices."""
    tables = [samples(a) for a in layout.axes]
    if errors is not None:
        tables = [v + e for v, e in zip(tables, errors)]
    entries = []
    for index in range(1 << layout.width):
        digits = []
        for a in layout.axes:
            digits.append(index % (1 << a.width))
            index >>= a.width
        value = math.prod(table[j] for table, j in zip(tables, digits))
        for i in layout.edges:
            if digits[i] >= len(tables[i])//2 and digits[i+1] % 2:
                value *= -1
        entries.append(value)
    return np.array(entries)/np.linalg.norm(entries)


def apply(vector, gates):
    wires = len(vector).bit_length()-1
    for kind, value, target in gates:
        if not 0 <= target < wires:
            raise ValueError("bad target")
        if kind == "ry":
            c, s = math.cos(value/2), math.sin(value/2)
            pairs = vector.reshape(-1, 2, 1 << target)
            vector = np.einsum("ij,ajk->aik", [[c, -s], [s, c]], pairs).reshape(-1)
        elif kind == "cx":
            if not 0 <= value < wires or value == target:
                raise ValueError("bad control")
            indices = np.arange(len(vector))
            vector = vector[indices ^ (((indices >> value) & 1) << target)]
        else:
            raise ValueError("bad gate")
    return vector


def initial(layout):
    state = np.zeros(1 << (layout.width + layout.symbolic()["clean_work"]))
    state[0] = 1
    return state


class StructuredTests(unittest.TestCase):
    def check_state(self, layout):
        target = direct(layout)
        tt = coupled_tt(layout)
        self.assertLessEqual(tt.max_bond, layout.symbolic()["rank_at_most"])
        self.assertLessEqual(tt.scalar_count, layout.symbolic()["coupled_core_storage_at_most"])
        self.assertAlmostEqual(tt.squared_norm(), 1)
        self.assertLess(np.linalg.norm(tt.small_dense_diagnostic() - target), 2e-12)
        circuit = list(numeric_circuit(layout))
        state = apply(initial(layout), circuit)
        self.assertLess(np.linalg.norm(state[:len(target)] - target), 2e-12)
        self.assertLess(np.linalg.norm(state[len(target):]), 2e-12)
        reverse = [(kind, -v if kind == "ry" else v, t) for kind, v, t in reversed(circuit)]
        self.assertLess(np.linalg.norm(apply(state, reverse) - initial(layout)), 3e-12)

    def test_one_wire_and_edge_overlap(self):
        a = Axis(1, 0, F(1, 10))
        self.check_state(Layout([a]))
        self.check_state(Layout([a, Axis(1, 1, 1), a], [0, 1]))
        self.check_state(Layout([Axis(2, 1, 1), a, Axis(3, 0, F(1, 2))], [0, 1]))

    def test_product_and_three_piece_hermite_profile(self):
        axes = [Axis(4, 2, 1), Axis(2, 1, F(2, 5))]
        self.check_state(Layout(axes))
        self.check_state(Layout(axes, [0]))

    def test_exact_rank_witness_across_join(self):
        axes = [Axis(3, 2, 1), Axis(2, 0, 2), Axis(1, 1, 1)]
        tt = coupled_tt(Layout(axes, [0]))
        full = tt.small_dense_diagnostic()
        for offset, desired in [(3, 2), (5, 1)]:
            self.assertEqual(tt.cores[tt.n-offset-1].shape[2], desired)
            self.assertEqual(np.linalg.matrix_rank(full.reshape(-1, 1 << offset)), desired)

    def test_controlled_sign_on_all_columns(self):
        matrix = np.array([apply(e, cz_gates(0, 1)) for e in np.eye(4)]).T
        np.testing.assert_allclose(matrix, np.diag([1, 1, 1, -1]), atol=1e-15)

    def test_reuse_after_each_stage_and_gate_accounting(self):
        layout = Layout([Axis(3, 0, 1), Axis(2, 2, F(1, 2)), Axis(2, 0, 2)], [1])
        state = initial(layout)
        total = Counter()
        for i, (work, counts, sequence) in enumerate(numeric_stages(layout)):
            gates = list(sequence)
            self.assertGreater(work, 0)
            self.assertEqual(counts["ancillas"], work)
            observed = Counter(g[0] for g in gates)
            self.assertEqual((observed["ry"], observed["cx"]), (counts["ry"], counts["cx"]))
            total += observed
            state = apply(state, gates)
            target = direct(Layout(layout.axes[:i+1]))
            self.assertLess(np.linalg.norm(state[:len(target)]-target), 2e-12)
            self.assertLess(np.linalg.norm(state[len(target):]), 2e-12)
        total.update({"ry": 2, "cx": 1})
        self.assertEqual(Counter(g[0] for g in numeric_circuit(layout)), total)
        spec = layout.symbolic()
        self.assertEqual(spec["clean_work"], 4)
        self.assertEqual(spec["work_start"], 7)
        self.assertEqual(spec["cz"], ((4, 5),))
        self.assertEqual(spec["gates_at_most"], 48*(5*6**3+2*10**3)+3)
        self.assertEqual([a["n"] for a in spec["prepare"]], [2, 1, 1])

    def test_precision_on_full_data_and_work(self):
        layout = Layout([Axis(3, 2, 1), Axis(2, 1, 1)], [0])
        gates = tuple(numeric_circuit(layout))
        original = apply(initial(layout), gates)
        rounded, bound = round_angles(gates, 13)
        delta = np.linalg.norm(apply(initial(layout), rounded) - original)
        self.assertGreater(delta, 0)
        self.assertLess(delta, float(bound))
        self.assertLessEqual(bound, F(sum(g[0]=="ry" for g in gates), 1 << 15))

    def test_uniform_source_bound_and_tiny_axis(self):
        layout = Layout([Axis(5, 1, F(1, 16)), Axis(1, 0, 7)], [0])
        e = F(1, 5)
        bound = layout.source_error_sq([e, e])
        self.assertEqual(bound, F(6, 47) + F(2, 24))
        changes = [float(e)*(-1.)**np.arange(1 << a.width) for a in layout.axes]
        self.assertLess(np.linalg.norm(direct(layout, changes)-direct(layout))**2, float(bound))
        self.assertEqual(layout.source_error_sq([0, 0]), 0)
        with self.assertRaises(ValueError):
            layout.source_error_sq([1, 0])

    def test_rational_core_budget(self):
        axis = Axis(2, 0, 1)
        # Scalar cores at the same extremal word saturate the row bound.
        e = F(1, 100)
        error = core_error(axis, [2, 1], [e, 2*e])
        self.assertEqual(error, (2+e)*(1+2*e)-2)
        self.assertLess(Layout([axis]).source_error_sq([error]), F(1, 80))
        self.assertEqual(core_error(axis, [0, 1], [e, 0]), e)
        with self.assertRaises(ValueError):
            core_error(axis, [1], [1, 2])
        with self.assertRaises(ValueError):
            core_error(axis, [1, 1], [e, -1])

    def test_many_axes_without_a_dense_grid(self):
        layout = Layout([Axis(16, j % 3, 1) for j in range(12)], range(11))
        tt = coupled_tt(layout)
        self.assertEqual(tt.n, 192)
        self.assertLessEqual(tt.max_bond, 10)
        self.assertLessEqual(tt.scalar_count, 2*192*10**2)
        self.assertAlmostEqual(tt.squared_norm(), 1)
        self.assertEqual(layout.symbolic()["clean_work"], 4)
        self.assertGreater(tt.amplitude(sum(1 << (15+16*j) for j in range(12))), 0)

    def test_invalid_dimensions_and_budgets(self):
        for args in ((0, 2, 1), (1, -1, 1), (1, 0, 0), (1, 0, 1.0), (True, 0, 1)):
            with self.assertRaises(ValueError):
                Axis(*args)
        a = Axis(1, 0, 1)
        for edges in ([0, 0], [1], [-1], [True]):
            with self.assertRaises(ValueError):
                Layout([a, a], edges)
        with self.assertRaises(ValueError):
            Layout([])
        for errors in ([], [-1], [0.0]):
            with self.assertRaises(ValueError):
                Layout([a]).source_error_sq(errors)
        with self.assertRaises(ValueError):
            round_angles([], -1)
