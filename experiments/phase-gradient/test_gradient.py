"""Exercise full-register kickback, cleanup, and accounting on emitted gates."""
from cmath import exp
from fractions import Fraction as F
from math import sqrt, tau
import unittest

from gates import tally
from gradient import adder, bits_for, build


def example(m):
    # Q stores x and W retains a second copy until the actual supplier inverse.
    supplier = (("cx", 0, 1+m), ("cx", 1+m, 1)) if m else ()
    return build(1, m, 1, supplier, bits=6 if m > 3 else 0)


def simulate(trace):
    """Sparse complex amplitudes indexed by the entire physical basis word."""
    state = {0: 0.6, 1: 0.8j}
    phases = dict(z=-1, s=1j, sdg=-1j, t=exp(1j*tau/8), tdg=exp(-1j*tau/8))
    h = 1/sqrt(2)
    for op, *wires in trace:
        bit = 1 << wires[-1]
        mask = sum(1 << w for w in wires[:-1])
        if op in ("x", "cx", "ccx"):
            state = {i ^ bit if i & mask == mask else i: a for i, a in state.items()}
        elif op in ("h", "ch"):
            out = {}
            for i, a in state.items():
                if i & mask != mask:
                    out[i] = a
                else:
                    lo, hi = i & ~bit, i | bit
                    out[lo] = out.get(lo, 0)+h*a
                    out[hi] = out.get(hi, 0)+(-h if i & bit else h)*a
            state = out
        else:
            phase = phases[op]
            state = {i: a*phase if i & bit else a for i, a in state.items()}
    return state


def ideal(m, reset):
    size = 1 << m
    a, b = 0.6, 0.8j
    # D H D H D on the data, including the zero-width identity extension.
    for j in range(3):
        b *= exp(-1j*tau/size)
        if j < 2:
            a, b = (a+b)/sqrt(2), (a-b)/sqrt(2)
    if reset:
        return {0: a, 1: b}
    return {x | (y << (2+m)): amp*exp(1j*tau*y/size)/sqrt(size)
            for x, amp in enumerate((a, b)) for y in range(size)}


def distance2(a, b):
    return sum(abs(a.get(i, 0)-b.get(i, 0))**2 for i in a.keys() | b.keys())


class GradientTests(unittest.TestCase):
    def test_adder_truth_tables_and_cost(self):
        for m in range(7):
            size, scratch = 1 << m, max(0, m-2)
            trace = adder(range(m), range(m, 2*m), range(2*m, 2*m+scratch))
            cost = tally(2*m+scratch, trace)
            ccx = m*(m-1)*(2*m-1)//6
            self.assertEqual(cost["gates"], m+ccx)
            self.assertEqual(cost["counts"].get("cx", 0), m)
            self.assertEqual(cost["counts"].get("ccx", 0), ccx)
            flips = [(sum(1 << w for w in g[1:-1]), 1 << g[-1]) for g in trace]
            for q in range(size):
                for y in range(size):
                    word = q | (y << m)
                    for controls, target in flips:
                        if word & controls == controls:
                            word ^= target
                    self.assertEqual(word, q | (((y+q) % size) << m))

    def test_three_bit_lean_wire_order(self):
        # QuantumBlockEncoding/ModularAdder3.lean, modularAdd3ReversibleProgram.
        self.assertEqual(adder((3, 4, 5), (0, 1, 2), (6,)), (
            ("ccx", 3, 0, 6), ("ccx", 6, 1, 2), ("ccx", 3, 0, 6),
            ("ccx", 3, 0, 1), ("cx", 3, 0), ("ccx", 4, 1, 2),
            ("cx", 4, 1), ("cx", 5, 2)))

    def test_three_coherent_uses_with_supplier_garbage(self):
        for m in range(5):
            g = example(m)
            # The approximate state may leave residual Y and padding amplitudes.
            # Q, W, and the shared scratch still have to be clean in either mode.
            clean = ((1 << (m+2))-2) | sum(1 << j for j in g.scratch)
            for reset in (False, True):
                expected = ideal(m, reset)
                for topology in ("logical", "all", "line"):
                    with self.subTest(m=m, reset=reset, topology=topology):
                        state = simulate(g.circuit(3, between=[("h", 0)], reset=reset, topology=topology))
                        self.assertAlmostEqual(sum(abs(a)**2 for a in state.values()), 1, places=10)
                        self.assertLess(sum(abs(a)**2 for i, a in state.items() if i & clean), 1e-20)
                        error = distance2(state, expected)
                        self.assertLessEqual(error, float(g.error2(reset))+1e-20)
                        if m <= 3:
                            self.assertLess(error, 1e-20)
                        else:
                            self.assertGreater(error, 1e-8)
                        if topology == "logical":
                            reference = state
                        else:
                            self.assertLess(distance2(state, reference), 1e-20)

    def test_costs_vs_expansion(self):
        for m in (0, 3, 4):
            g = example(m)
            for topology in ("logical", "all", "line"):
                for reps, reset in ((1, False), (3, True)):
                    options = dict(between=(("h", 0),), reset=reset, topology=topology)
                    costs = g.costs(reps, **options)
                    actual = tally(g.width, g.circuit(reps, **options))
                    for name in ("counts", "gates", "t_count"):
                        self.assertEqual(costs[name], actual[name])
                    self.assertGreaterEqual(costs["depth_upper"], actual["depth"])
                    self.assertEqual(costs["squared_error_upper"], g.error2(reset))
                    self.assertEqual(costs["width"], sum(costs[k] for k in
                                     ("data", "phase_word", "supplier_work", "catalyst",
                                      "padding", "scratch")))
                    self.assertEqual("reset" in costs["parts"], reset)
                    self.assertEqual("between" in costs["parts"], reps > 1)

    def test_large_repetitions(self):
        g = example(4)
        n = 10**30
        costs = g.costs(n, between=[("h", 0)], topology="logical")
        self.assertEqual(costs["gates"], 2*len(g.preparation)+n*len(g.use)+n-1)
        self.assertEqual(costs["squared_error_upper"], F(24, 64))
        self.assertEqual(g.error2(False), F(6, 64))
        self.assertEqual(costs["parts"]["use"]["repeats"], n)

    def test_precision(self):
        for m in (0, 1, 2, 3, 4, 6, 31, 100):
            for eps in (1, F(1, 3), F(1, 10**30)):
                p = bits_for(m, eps)
                if m <= 3:
                    self.assertEqual(p, 0)
                else:
                    self.assertLessEqual(24*(m-3), eps**2*(1 << p))
                    self.assertGreater(24*(m-3), eps**2*(1 << (p-1)))
        self.assertEqual(build(0, 4, 0, (), bits=1).error2(), 4)
        self.assertEqual(example(0).error2(), 0)

    def test_invalid_arguments(self):
        for q, y, scratch in [([0], [], []), ([0], [0], []), ([0], [1], [1]),
                              ([0, 1, 2], [3, 4, 5], []), ([-1], [0], []), ([0], [True], [])]:
            with self.assertRaises(ValueError):
                adder(q, y, scratch)
        for m, eps in [(-1, 1), (True, 1), (4, 0), (3, 2), (4, True), (4, 0.5)]:
            with self.assertRaises(ValueError):
                bits_for(m, eps)
        for n, m, work, p in [(-1, 1, 1, 1), (0, False, 0, 0), (0, 0, -1, 0),
                              (0, 4, 0, 0), (1, 1, 0, 0.0)]:
            with self.assertRaises(ValueError):
                build(n, m, work, (), bits=p)
        for op in [("h", 0), ("z", 1), ("cx", 1, 2), ("cx", 0, 0)]:
            with self.assertRaises(ValueError):
                build(1, 1, 0, [op], bits=0)
        g = example(3)
        for kwargs in [dict(repetitions=0), dict(repetitions=True), dict(reset=1),
                       dict(topology="bad"), dict(between=[("cx", 0, 1)])]:
            with self.assertRaises(ValueError):
                g.costs(**kwargs)
            with self.assertRaises(ValueError):
                tuple(g.circuit(**kwargs))
        with self.assertRaises(ValueError):
            g.error2(reset=1)
