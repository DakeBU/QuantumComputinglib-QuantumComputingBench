"""Check the emitted circuit, including scratch amplitudes, by exact column simulation."""
from fractions import Fraction as F
from pathlib import Path
import sys
import unittest

from diagonal import compile_filter, design
from gates import inverse, tally
from metrics import certify

# Reuse the sparse exact eighth-root simulator, independent of the carry recurrence.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lcu-workspace"))
from test_trace import ZERO, ONE, column, inner


def run_classical(trace, x):
    for op, *wires in trace:
        assert op in ("x", "cx", "ccx")
        if all((x >> w) & 1 for w in wires[:-1]):
            x ^= 1 << wires[-1]
    return x


class FilterTests(unittest.TestCase):
    def test_lookup_with_live_copies(self):
        for n in range(5):
            entries = [(-1)**j * (j % 5) for j in range(1 << n)]
            for lanes in range(1, min(6, len(entries))+1):
                plan = compile_filter(entries, 4, 2, lanes=lanes)
                phase = plan.phase
                for key in range(2 << n):
                    word = run_classical(phase.supplier, key)
                    target = plan.words[key % len(entries)] * (1 if key >> n else -1)
                    self.assertEqual(word % (2 << n), key)
                    self.assertEqual((word >> (n+1)) & 15, target % 16)
                    self.assertEqual(run_classical(inverse(phase.supplier), word), key)

    def test_both_columns_and_sign(self):
        # Filter with a final X has columns (s,c) and (-ic,is).
        plan = compile_filter([1, -1, 0, 0], 2, 0, lanes=3)
        phases = {1: ONE, -1: (-1, 0, 0, 0), 1j: (0, 0, 1, 0), -1j: (0, 0, -1, 0)}
        for topo in ("logical", "all", "line"):
            gates = tuple(plan.circuit(topo))
            for j, d in enumerate((1, -1, 0, 0)):
                c = int(not d)
                for signal, values in enumerate(((d, c), (-1j*c, 1j*d))):
                    expected = {j+4*i: phases[x] for i, x in enumerate(values) if x}
                    self.assertEqual(column(gates, j+4*signal), expected)
        uniform = column(plan.circuit(uniform=True), 0)
        self.assertEqual(uniform[0][0], F(1, 2))
        self.assertEqual(uniform[1][0], F(-1, 2))

    def test_missing_adapter_and_phase(self):
        p = compile_filter([0, 1], 2, 0)
        trace = tuple(p.circuit())
        self.assertEqual(trace[-2:], (("sdg", 1), ("x", 1)))
        self.assertEqual(column(trace[:-1], 0), {0: ONE})
        self.assertEqual(column(trace, 0), {2: ONE})
        self.assertEqual(column(trace[:-2]+trace[-1:], 1), {1: (0, 0, 1, 0)})
        self.assertEqual(column(trace, 1), {1: ONE})

    def test_all_wires_vs_flag_only(self):
        plan = compile_filter([1, -2], 4, 3, lanes=2)
        expected = certify(plan)["block"]
        for j in (0, 1):
            out = column(plan.circuit(), j)
            self.assertEqual(inner(out, out), ONE)
            self.assertTrue(all(i % 2 == j for i in out))
            a, b = expected[j]
            self.assertEqual(out.get(j, ZERO), (a, b, 0, -b))
            allowed = set(plan.phase.y)
            for pad in plan.phase.padding:
                allowed.update(pad)
            allowed_mask = 3 + sum(1 << w for w in allowed)
            self.assertTrue(all(i & ~allowed_mask == 0 for i in out))
            # A flag-only readout accepts extra, unclean amplitudes for k=1.
            self.assertEqual(any(i >= 4 and i & 2 == 0 for i in out), j == 0)

    def test_non_power_of_two_lanes_and_routing(self):
        plans = [compile_filter([1, 0, -2, 3], 3, 0, lanes=l) for l in (1, 2, 3, 4)]
        for plan in plans:
            self.assertEqual(certify(plan), certify(plans[0]))
            self.assertEqual(plan.phase.work, (plan.lanes-1)*6 + 2*plan.lanes)
            for topo in ("logical", "all", "line"):
                trace = tuple(plan.circuit(topo, uniform=True))
                costs = plan.costs(topo, uniform=True)
                for key, value in tally(plan.width, trace).items():
                    self.assertEqual(costs[key], value)
                if topo == "line":
                    self.assertTrue(all(abs(a-b) == 1 for g in trace if g[0] == "cx"
                                        for a, b in (g[1:],)))
                if topo != "logical":
                    self.assertTrue(all(g[0] not in ("ccx", "ch") for g in trace))
            self.assertEqual(plan.costs()["t_count"], plans[0].costs()["t_count"])
            self.assertEqual(plan.costs()["gates"]-plans[0].costs()["gates"], 12*(plan.lanes-1))

    def test_parallel_depth_and_zero_data_bits(self):
        def cost(lanes):
            return compile_filter([1, -1]*8, 3, 0, lanes=lanes).costs()
        self.assertLess(cost(4)["depth"], cost(1)["depth"])
        p = compile_filter([-3], 2, 0)
        self.assertEqual(p.n, 0)
        self.assertEqual(column(p.circuit(), 0), {0: (-1, 0, 0, 0)})
        self.assertEqual(column(p.circuit(), 1), {1: (0, 0, -1, 0)})

    def test_invalid_parameters(self):
        for data in ([], [1, 2, 3], [True], [0.0]):
            with self.assertRaises(ValueError):
                compile_filter(data, 3, 0)
        for options in (dict(lanes=0), dict(lanes=True), dict(lanes=3), dict(alpha=0),
                        dict(alpha=F(1, 2)), dict(alpha=1.1)):
            with self.assertRaises(ValueError):
                compile_filter([0, 1], 3, 0, **options)
        for args in ((1, 1), (4, 0), (2, -1), (3.0, 1), (3, False)):
            with self.assertRaises(ValueError):
                compile_filter([0], *args)
        for scope in ("", "global"):
            with self.assertRaises(ValueError):
                design([1], F(1, 2), scope=scope)
        p = compile_filter([1], 3, 0)
        with self.assertRaises(ValueError):
            p.costs("bad")
        with self.assertRaises(ValueError):
            p.costs(uniform=1)


if __name__ == "__main__":
    unittest.main()
