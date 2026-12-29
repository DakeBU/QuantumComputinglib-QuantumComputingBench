"""Small exact column checks of the primitive trace, retaining global phases."""
from fractions import Fraction as F
from itertools import permutations
import unittest

from gates import inverse, line, lower, mcx, tally

# Coefficients of 1, w, w², w³ for w = exp(i pi/4), so w⁴ = -1.
ONE = (1, 0, 0, 0)
ZERO = (0, 0, 0, 0)
PHASE = {"z": 4, "s": 2, "sdg": 6, "t": 1, "tdg": 7}


def phase(v, exponent):
    for _ in range(exponent):
        v = (-v[3], v[0], v[1], v[2])
    return v


def add(a, b, sign=1):
    return tuple(x+sign*y for x, y in zip(a, b))


def half_root(v):
    # 1/sqrt(2) = (w - w³)/2.
    return tuple(F(x, 2) for x in add(phase(v, 1), phase(v, 3), -1))


def simulate(width, gates, basis):
    state = [ZERO]*(1 << width)
    state[basis] = ONE
    for op, *wires in gates:
        bit = 1 << wires[-1]
        for i in range(len(state)):
            if i & bit or any(not (i >> w & 1) for w in wires[:-1]):
                continue
            j = i | bit
            a, b = state[i], state[j]
            if op in ("x", "cx", "ccx"):
                state[i], state[j] = b, a
            elif op in ("h", "ch"):
                state[i], state[j] = half_root(add(a, b)), half_root(add(a, b, -1))
            else:
                state[j] = phase(b, PHASE[op])
    return state


class GateTests(unittest.TestCase):
    def test_every_column_including_spectators(self):
        for op, size in (("ch", 2), ("ccx", 3)):
            for wires in permutations(range(3), size):
                original = [(op, *wires)]
                primitive = tuple(lower(original))
                routed = tuple(line(primitive))
                self.assertTrue(all(g[0] != "cx" or abs(g[1]-g[2]) == 1 for g in routed))
                self.assertTrue(all(g[0] in {*PHASE, "cx", "h"} for g in primitive))
                for basis in range(8):
                    expected = simulate(3, original, basis)
                    self.assertEqual(simulate(3, primitive, basis), expected)
                    self.assertEqual(simulate(3, routed, basis), expected)

    def test_primitive_costs(self):
        c = tally(3, lower([("ccx", 0, 1, 2)]))
        h = tally(2, lower([("ch", 0, 1)]))
        self.assertEqual(c["counts"], dict(cx=6, h=2, t=4, tdg=3))
        self.assertEqual(h["counts"], dict(cx=1, h=4, t=1, tdg=1, s=2, sdg=2))
        self.assertEqual((c["t_count"], h["t_count"]), (7, 2))
        for a, b in permutations(range(5), 2):
            g = [("cx", a, b)]
            routed = tuple(line(g))
            self.assertEqual(len(routed), 6*(abs(a-b)-1)+1)
            for basis in range(32):
                self.assertEqual(simulate(5, routed, basis), simulate(5, g, basis))

    def test_adjoint_and_parallel_depth(self):
        trace = (("tdg", 0), ("s", 2), ("h", 1), ("ccx", 0, 1, 2), ("ch", 2, 0),
                 ("x", 2), ("z", 1), ("sdg", 1), ("cx", 0, 1), ("t", 0))
        self.assertEqual(inverse(inverse(iter(trace))), trace)
        rev = tuple(line(lower(trace+inverse(trace))))
        for i in range(8):
            self.assertEqual(simulate(3, rev, i), simulate(3, (), i))
        self.assertEqual(tally(0, ()), dict(gates=0, depth=0, t_count=0, counts={}))
        costs = tally(5, [("x", 1), ("x", 2), ("cx", 2, 3), ("cx", 1, 4), ("ch", 4, 3)])
        self.assertEqual((costs["gates"], costs["depth"]), (5, 3))

    def test_multi_control_and_clean_ladder(self):
        for n in range(9):
            k = max(0, n-2)
            trace = mcx(range(n), n, range(n+1, n+1+k))
            if n < 2:
                self.assertEqual(trace, ((("x", 0),) if n == 0 else (("cx", 0, 1),)))
            else:
                self.assertEqual(tally(n+1+k, trace)["counts"], dict(ccx=2*n-3))
            mask = (1 << n)-1
            for basis in range(1 << (n+1)):
                state = basis
                for _, *controls, target in trace:
                    if all(state >> c & 1 for c in controls):
                        state ^= 1 << target
                # Includes equality of every scratch bit with its clean input.
                self.assertEqual(state, basis ^ ((1 << n) if basis & mask == mask else 0))

    def test_rejected_operands(self):
        for bad in [(), ("no", 1), ("t",), ("h", 0, 1), ("ch", -1, 0),
                    ("x", 0.0), ("cx", 1, 1), ("ccx", 0, 1, 0), ("s", True), ([], 0)]:
            for transform in (inverse, lower, line):
                with self.assertRaises(ValueError):
                    tuple(transform([bad]))
            with self.assertRaises(ValueError):
                tally(3, [bad])
        for bad in (("ch", 1, 0), ("ccx", 0, 1, 2)):
            with self.assertRaises(ValueError):
                tuple(line([bad]))
        for width in (-1, 1.0, False):
            with self.assertRaises(ValueError):
                tally(width, [])
        with self.assertRaises(ValueError):
            tally(2, [("cx", 2, 1)])
        for args in (([0, 1, 2], 3, []), ([0, 1, 2], 3, [1]), ([0, 0], 2, []),
                     ([0], 0, []), ([0], 1, [2, 2]), ([1], -1, [])):
            with self.assertRaises(ValueError):
                mcx(*args)
