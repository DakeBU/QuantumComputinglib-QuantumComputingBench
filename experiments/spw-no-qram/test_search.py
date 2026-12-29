"""Check signed amplitudes, physical costs, bounded error and classical shortcuts."""
import cmath
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
import unittest

from access import compile_access
from search import Detector, workload
from shared import tally


def simulate(trace):
    """Sparse amplitudes with a common sqrt(2)^h denominator on logical traces."""
    vector, power = {0: 1}, 0
    for op, *ctrl, t in trace:
        out = defaultdict(int)
        power += op == "h"
        for x, v in vector.items():
            if op == "h":
                out[x ^ (1 << t)] += v
                out[x] += -v if x & (1 << t) else v
            elif op in ("x", "cx", "ccx"):
                out[x ^ (1 << t) if all((x >> c) & 1 for c in ctrl) else x] += v
            else:
                assert op in ("t", "tdg")
                angle = (1 if op == "t" else -1)*cmath.pi/4
                out[x] += (v*cmath.exp(1j*angle) if x & (1 << t) else v)
        vector = {x: v for x, v in out.items() if v}
    return vector, power


def predicted(det, j):
    """Apply the two exact reflections in slot space, including the global sign."""
    N = 1 << det.access.k
    marked = [det.check(x) for x in range(N)]
    vector = [F(1)]*N
    for _ in range(j):
        signed = [-x if hit else x for x, hit in zip(vector, marked)]
        avg = sum(signed)/N
        vector = [x-2*avg for x in signed]
    return {i | (int(marked[i]) << det.access.flag): v for i, v in enumerate(vector) if v}


class SearchTests(unittest.TestCase):
    def test_grover_with_empty_full_noncontiguous_and_zero_bit_masks(self):
        for a in (compile_access(1, 0, offsets=[1]),
                  compile_access(3, 2, offsets=[5, 3, 6, 2]),
                  compile_access(4, 3, affine=(5, 9)),
                  compile_access(3, 2, affine=(3, 6))):
            for mask in (0, 1, 5 & ((1 << a.n)-1), (1 << a.n)-1):
                det = Detector(a, (1 << a.n)-2, mask, mask & 1)
                for j in range(4):
                    vector, h = simulate(det.trial(j, "logical"))
                    self.assertEqual((h-a.k) % 2, 0)
                    scale = 1 << ((h-a.k)//2)
                    self.assertEqual({x: F(v, scale) for x, v in vector.items()}, predicted(det, j))
                    self.assertEqual(sum(v*v for v in vector.values()), 1 << h)

    def test_lowered_phases_and_line_routing(self):
        for plan in (compile_access(2, 2, offsets=[3, 1, 0, 2]),
                     compile_access(2, 2, affine=(3, 1))):
            det = Detector(plan, 3, 3, 1)
            want = predicted(det, 1)
            for topology in ("all", "line"):
                vec, h = simulate(det.trial(1, topology))
                for x in set(vec) | set(want):
                    self.assertAlmostEqual(abs(vec.get(x, 0)/2**(h/2) - want.get(x, 0)/2), 0)

    def test_decision_promise_and_exact_budget(self):
        # p=1/4 gives success 1 after one reflection. Rejecting trials remain charged.
        det = Detector(compile_access(2, 2, affine=(3, 1)), 3, 3, 1)
        for topology in ("logical", "all", "line"):
            budget = det.budget(2, 1, topology)
            self.assertEqual(budget["measurements"], 6)
            self.assertEqual(budget["coin_bits"], 3)
            self.assertEqual(budget["worst"]["forward"], 9)
            self.assertEqual(budget["mean"]["inverse"], F(15, 2))
            circuits = [list(det.trial(j, topology)) for j in (0, 1)]
            worst = tally(det.access.width, (circuits[0] + circuits[1])*3)
            self.assertEqual(worst["counts"], budget["worst"]["counts"])
            self.assertLessEqual(worst["depth"], budget["worst"]["depth_upper"])
            mean = sum(3*len(circuits[0])+sum(len(circuits[i]) for i in order)
                       for order in product((0, 1), repeat=3))/8
            self.assertEqual(mean, budget["mean"]["gates"])

    def test_uniform_round_bound_on_every_weight(self):
        for k in range(9):
            N = 1 << k
            for hits in range(N+1):
                p = F(hits, N)
                a = b = F(1)
                probs = []
                for _ in range(1 << ((k+1)//2)):
                    probs.append(p*a*a)
                    avg = (1-p)*b - p*a
                    a, b = -a-2*avg, b-2*avg
                for g in range(k+1):
                    M = 1 << ((g+1)//2)
                    fail = (1-p)*(1-sum(probs[:M])/M)
                    if not hits:
                        self.assertEqual(fail, 1)
                    if p >= F(1, 1 << g):
                        self.assertLessEqual(fail**3, F(1, 2))

    def test_reuse_update_and_large_symbolic_repetition(self):
        d = Detector(compile_access(3, 2, offsets=[4, 6, 0, 3]), 7, 6, 2)
        e = Detector(compile_access(3, 2, affine=(7, 0)), 1, 7, 5)
        uses = 10**12
        report = workload([(d, uses), (e, 2)], 1, 1)
        self.assertEqual(report["updates"], 1)
        t = report["total"]
        self.assertEqual(t["input_bits_written"], 36)
        self.assertEqual(t["classical_array_bits_read"], 6*uses)
        self.assertEqual(t["cached_classical_array_bits_read"], 6)
        self.assertEqual(t["cached_exact_checks_upper"], 5)
        self.assertEqual(t["cached_decision_reads"], uses)
        self.assertEqual(t["measurements"], 6*(uses+2))
        headers = sum(1+8*r["instructions"].bit_length() for r in report["epochs"])
        self.assertEqual(t["program_bits_written"], 16*t["instructions_emitted"]+headers)
        self.assertEqual(t["worst_gates"], sum(r["uses"]*r["ledger"]["worst"]["gates"]
                                             for r in report["epochs"]))

    def test_classical_inverse_and_forward_agree(self):
        for m in (1, 3, 5, 7):
            for k in range(4):
                a = compile_access(3, k, affine=(m, 4))
                for row, mask, pattern in product(range(8), repeat=3):
                    if pattern & ~mask:
                        continue
                    d = Detector(a, row, mask, pattern)
                    self.assertEqual(d.exact_classical(), any(d.check(i) for i in range(1 << k)))
        wide = Detector(compile_access(64, 60, affine=(5, 7)), 8, (1 << 64)-1, 15)
        self.assertTrue(wide.exact_classical())

    def test_reject_undefined_promises(self):
        a = compile_access(2, 1, affine=(1, 0))
        d = Detector(a, 2, 2, 0)
        for call in (lambda: Detector(a, 1, 1, 2), lambda: Detector(a, 4, 3, 1),
                     lambda: d.budget(2, 1), lambda: d.budget(1, 0),
                     lambda: d.trial(-1), lambda: workload([], 1, 2),
                     lambda: workload([(d, True)], 0, 1)):
            self.assertRaises(ValueError, call)


if __name__ == "__main__":
    unittest.main()
