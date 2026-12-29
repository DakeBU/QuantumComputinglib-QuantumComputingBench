"""Finite, phase-sensitive checks of entire LCU columns, including leakage."""
from collections import Counter
from fractions import Fraction
from itertools import product
import unittest

from lcu import build


# A vector (a,b,c,d) denotes a + b*w + c*w**2 + d*w**3, w = exp(i*pi/4).
ZERO = (0, 0, 0, 0)
ONE = (1, 0, 0, 0)
PHASE = {"z": 4, "s": 2, "sdg": 6, "t": 1, "tdg": 7}
ADJOINT = {"s": "sdg", "sdg": "s", "t": "tdg", "tdg": "t"}
ARITY = {**dict.fromkeys(PHASE, 1), "x": 1, "h": 1, "cx": 2, "ccx": 3}
LAYOUTS = (*product(("alias", "table"), ("shared", "disjoint", "swap")),
           ("direct", "shared"))
TERMS = ((1, 1, 1), (0, 1, 3), (1, 0, 2), (0, 0, 0))


def rotate(v, exponent):
    for _ in range(exponent):
        v = (-v[3], v[0], v[1], v[2])
    return v


def root_two(v):
    # Multiply by w - w**3.
    a, b, c, d = v
    return b-d, a+c, b+d, c-a


def column(trace, basis):
    """Sparse, exact simulation. Factor out a common 1/sqrt(2) per Hadamard."""
    state, h = {basis: ONE}, 0
    for op, *wires in trace:
        target = 1 << wires[-1]
        if op in ("x", "cx", "ccx"):
            mask = sum(1 << w for w in wires[:-1])
            state = {i ^ target if i & mask == mask else i: v for i, v in state.items()}
        elif op == "h":
            h += 1
            out = {}
            for lo in {i & ~target for i in state}:
                hi = lo | target
                a, b = state.get(lo, ZERO), state.get(hi, ZERO)
                plus = tuple(x+y for x, y in zip(a, b))
                minus = tuple(x-y for x, y in zip(a, b))
                if plus != ZERO:
                    out[lo] = plus
                if minus != ZERO:
                    out[hi] = minus
            state = out
        else:
            exponent = PHASE[op]
            state = {i: rotate(v, exponent) if i & target else v for i, v in state.items()}
    scale = 1 << ((h+1)//2)
    return {i: tuple(Fraction(x, scale) for x in (root_two(v) if h % 2 else v))
            for i, v in state.items()}


def inner(left, right):
    """Compute <left|right> with conjugation w -> w**(-1)."""
    total = ZERO
    for i in left.keys() & right.keys():
        v = right[i]
        for coefficient in left[i]:
            if coefficient:
                total = tuple(x + coefficient*y for x, y in zip(total, v))
            v = v[1], v[2], v[3], -v[0]
    return total


def scatter(word, wires):
    return sum(((word >> j) & 1) << w for j, w in enumerate(wires))


def expected(plan, terms, labels, data, disjoint, flip, adjoint=False):
    """Sum paths analytically, without executing a PREPARE or SELECT gate."""
    source, destination = (plan.left, plan.right) if adjoint else (plan.right, plan.left)
    out = {}
    for a, label in enumerate(labels):
        x, z, turns = terms[label]
        row = (data ^ x) << plan.data
        # The adjoint applies X before Z and conjugates the scalar.
        if adjoint:
            turns = (-turns) % 4
        z_input = data ^ x if adjoint else data
        # In reverse the phase fault still acts on the physical right address.
        phase_address = 0 if adjoint and disjoint else a
        if disjoint:
            # Unpreparation sees address zero and the source address survives.
            row |= scatter(a, source) | scatter(label ^ labels[0], plan.label)
        for b in range(len(labels)):
            walsh = 0 if disjoint else (a & b).bit_count()
            sign = (-1)**(z*z_input + (phase_address == flip) + walsh)
            i = row | scatter(b, destination)
            v = out.setdefault(i, [0, 0, 0, 0])
            v[2*(turns % 2)] += sign * (-1)**(turns // 2)
    return {i: tuple(Fraction(x, len(labels)) for x in v) for i, v in out.items() if any(v)}


class TraceTests(unittest.TestCase):
    def traces(self, plan):
        traces = {}
        for topology in ("logical", "all", "line"):
            trace = traces[topology] = tuple(plan.circuit(topology=topology))
            ready = [0]*plan.width
            for op, *wires in trace:
                self.assertEqual(len(wires), ARITY[op])
                self.assertEqual(len(set(wires)), len(wires))
                self.assertTrue(all(type(w) is int and 0 <= w < plan.width for w in wires))
                if topology != "logical":
                    self.assertNotEqual(op, "ccx")
                if topology == "line" and op == "cx":
                    self.assertEqual(abs(wires[0] - wires[1]), 1)
                finish = 1 + max(ready[w] for w in wires)
                for w in wires:
                    ready[w] = finish
            costs = plan.costs(topology=topology)
            counts = Counter(g[0] for g in trace)
            self.assertEqual(costs["width"], plan.width)
            self.assertEqual(costs["counts"], dict(counts))
            self.assertEqual(costs["gates"], len(trace))
            self.assertEqual(costs["t_count"], counts["t"] + counts["tdg"])
            self.assertLessEqual(max(ready), costs["depth_upper"])
            self.assertLessEqual(costs["depth_upper"], len(trace))
        logical = Counter(g[0] for g in traces["logical"])
        self.assertEqual(len(traces["all"]), len(traces["logical"]) + 14*logical["ccx"])
        routing = sum(6*(abs(g[1]-g[2])-1) for g in traces["all"] if g[0] == "cx")
        self.assertEqual(len(traces["line"]), len(traces["all"]) + routing)
        return traces

    def check_clean(self, weights, terms, bits, labels, flip=None):
        for mode, placement in LAYOUTS:
            with self.subTest(mode=mode, placement=placement, weights=weights,
                              terms=terms, bits=bits, flip=flip):
                plan = build(weights, terms, bits, mode=mode, placement=placement,
                             flip_address=flip)
                self.assertEqual(len(labels), len(weights) << bits)
                self.assertEqual(tuple(map(plan.table.sample, range(len(labels)))), labels)
                self.assertEqual(plan.data, 0)
                if placement == "shared":
                    self.assertEqual(plan.left, plan.right)
                else:
                    self.assertTrue(set(plan.left).isdisjoint(plan.right))
                self.assertEqual(len(plan.left), len(plan.right))
                self.assertEqual(1 << len(plan.right), len(labels))
                nlabel = 0 if mode == "direct" else len(weights).bit_length()-1
                self.assertEqual(len(plan.label), nlabel)
                address = plan.right + (() if placement == "shared" else plan.left)
                wires = (plan.data,) + address + plan.label + (plan.flag,) + plan.scratch
                self.assertEqual(sorted(wires), list(range(plan.width)))
                # Contract the two uniform addresses independently, retaining signs.
                counts = [0]*len(weights)
                for a, j in enumerate(labels):
                    if placement != "disjoint" or a == 0:
                        counts[j] += -1 if a == flip else 1
                self.assertEqual(plan.coefficients(), tuple(Fraction(c, len(labels)) for c in counts))
                traces = self.traces(plan)
                reverse = tuple((ADJOINT.get(op, op), *w) for op, *w in reversed(traces["logical"]))
                for b in (0, 1):
                    args = (plan, terms, labels, b, placement == "disjoint", flip)
                    target = expected(*args)
                    for topology, trace in traces.items():
                        self.assertEqual(column(trace, b), target, (topology, b))
                    self.assertEqual(column(reverse, b), expected(*args, adjoint=True))

    def test_no_address(self):
        for term in product(range(2), range(2), range(4)):
            self.check_clean((7,), (term,), 0, (0,))
        self.check_clean((1,), ((0, 0, 0),), 0, (0,), flip=0)
        self.check_clean((1,), ((0, 0, 0),), 1, (0, 0), flip=1)

    def test_rounded_blocks_and_leakage(self):
        # Fixed address maps in row-low, coin-high order.
        self.check_clean((1, 3), TERMS[:2], 0, (0, 1))  # tied remainders
        self.check_clean((0, 5), TERMS[:2], 0, (1, 1))  # zero keep
        self.check_clean((1, 2), TERMS[:2], 2, (0, 1, 0, 1, 0, 1, 1, 1))
        self.check_clean((0, 1, 2, 3), TERMS, 1, (3, 1, 2, 3, 3, 3, 2, 2))
        # Complete destructive interference in the shared and aligned blocks.
        self.check_clean((1, 1), ((1, 0, 0), (1, 0, 2)), 0, (0, 1))

    def test_single_address_phase(self):
        # Only a flip of address zero changes the disjoint block.
        for flip in (0, 2):
            self.check_clean((1, 3), TERMS[:2], 1, (0, 1, 1, 1), flip)

    def test_unitarity_and_dirty_spectators(self):
        for mode, placement in LAYOUTS:
            # Exhaust all columns, including nonzero flags, addresses and labels.
            bits = 1 if placement == "shared" else 0
            plan = build((1, 3), TERMS[:2], bits, mode=mode, placement=placement)
            with self.subTest(mode=mode, placement=placement):
                traces = self.traces(plan)
                columns = []
                for i in range(1 << plan.width):
                    v = column(traces["logical"], i)
                    self.assertEqual(column(traces["all"], i), v)
                    self.assertEqual(column(traces["line"], i), v)
                    self.assertEqual(inner(v, v), ONE)
                    for u in columns:
                        self.assertEqual(inner(u, v), ZERO)
                    columns.append(v)

    def test_exact_simulator_convention(self):
        half = Fraction(1, 2)
        self.assertEqual(column((("h", 0), ("t", 0)), 0),
                         {0: (0, half, 0, -half), 1: (half, 0, half, 0)})


if __name__ == "__main__":
    unittest.main()
