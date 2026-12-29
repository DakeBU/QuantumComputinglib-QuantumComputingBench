"""Checks against direct trigonometric sums, expanded circuits and exact budgets."""
from cmath import exp
from fractions import Fraction as F
from math import asin, ceil, sin, sqrt
from unittest import TestCase

from guarantee import _root, certify, design
from walsh import Series, amplify, tally, zero_reflection


def evaluate(plan, reference, residual):
    """Normalize after computing the actual rounded complex success vector."""
    scale = 1 << plan.angle_bits
    g = Series(plan.series.n, {j: F(round(plan.tau*a*scale), scale)
                              for j, a in plan.series.terms})
    points = range(1 << g.n)
    angles = [float(g.at(x))/2 for x in points]
    y = [exp(-1j*t)*sin(t) for t in angles]
    f = [float(reference.at(x)+residual*(-1)**x) for x in points]
    mass = sum(abs(z)**2 for z in y)
    overlap = sum(a*b for a, b in zip(f, y))
    return mass/len(points), 1-abs(overlap)**2/(mass*sum(a*a for a in f))


class Bounds(TestCase):
    def test_enclosures(self):
        for x in (F(0), F(1, 3), F(2), F(9, 16), F(1, 10**300), F(10**500, 7)):
            lo, hi = _root(x, False), _root(x, True)
            self.assertLessEqual(lo**2, x)
            self.assertGreaterEqual(hi**2, x)
            self.assertLessEqual(hi-lo, lo/2**62)
        self.assertEqual(_root(F(9, 16), True), F(3, 4))

    def test_rounded_output_and_attempts(self):
        for n in range(6):
            target = Series.samples(n, [(-1)**x*(1+F(x, 2**(n+5))) for x in range(1 << n)])
            g, residual = target.top(2), F(1, 1000)
            for eps in (F(1, 10), F(1, 1000)):
                plan = design(g, eps, reference=target, extra_rms=residual, gate_error=F(1, 10**9))
                self.assertEqual(plan.synthesis_operator, len(plan.circuit())*plan.gate_error)
                self.assertLessEqual(plan.round_operator, F(len(g.terms), 2 << plan.angle_bits))
                p, error = evaluate(plan, target, residual)
                self.assertLessEqual(error, float(plan.infidelity)+1e-14)
                self.assertLessEqual(plan.infidelity, eps)
                self.assertLessEqual(float(plan.success_low), p)
                self.assertLessEqual(p, float(plan.success_high))
                for run in plan.costs(F(1, 50)).values():
                    L = run['forward'] + run['inverse']
                    success = sin(L*asin(sqrt(p)))**2
                    self.assertLessEqual(float(run['success_lower']), success+1e-14)
                    self.assertLessEqual((1-success)**run['capped_trials'], 0.02)
                    self.assertEqual(run['capped_trials'], ceil(6/run['success_lower']))
                    self.assertEqual(run['expected_gates_upper'], run['gates']/run['success_lower'])
                    self.assertEqual(run['capped_depth'], run['depth_upper']*run['capped_trials'])

    def test_expanded_schedules(self):
        for n in range(5):
            g = Series(n, {j: F((-1)**j, j+1) for j in range(1 << n)})
            plan = design(g, F(1, 8))
            self.assertEqual(len(zero_reflection(n)), 4*n+7 if n else 1)
            for name, run in plan.costs().items():
                r = run['rounds']
                actual = tally(amplify(n, plan.circuit(), r))
                self.assertEqual(actual['counts'], run['counts'])
                self.assertEqual(actual['gates'], run['gates'])
                self.assertLessEqual(actual['depth'], run['depth_upper'])
                self.assertEqual(run['extra_clean'], max(0, n-1) if r else 0)
                if name == 'amplified':
                    self.assertLessEqual((2*r+1)**2*plan.success_high, 1)
                    self.assertGreater((2*r+3)**2*plan.success_high, 1)
        # The largest safe odd multiplier is one, even at large n.
        plan = certify(Series(12, {0: 1}), F(3, 2))
        self.assertEqual(plan.costs()['restart'], plan.costs()['amplified'])

    def test_scale_and_phase(self):
        g = Series(1, {1: 3})
        t = F(1, 2)
        self.assertGreater(sin(0.75)**2, float(t*t))
        self.assertLessEqual(sin(0.75)**2, float(certify(g, t).infidelity))
        for eps in (F(1, 100), F(1, 10**120)):
            a = design(g, eps)
            b = design(Series(1, {1: 96}), eps)
            self.assertEqual(a.tau, 32*b.tau)
            self.assertEqual(a.circuit(), b.circuit())
            self.assertEqual(a.infidelity, b.infidelity)
            self.assertEqual(a.costs(), b.costs())

    def test_gray_resources(self):
        for m in range(9):
            M = 1 << m
            for n in (m, m+4):
                g = Series(n, dict.fromkeys(range(M), 1))
                counts = tally(g.circuit(1))['counts']
                self.assertEqual(counts.get('cx', 0), 2*(M-1)+max(M-2, 0))
                self.assertEqual(counts['p'], 2*M-1)
                self.assertEqual(counts['h'], n+2)
                self.assertEqual(counts['sdg'], 1)
                subset = Series(n, dict.fromkeys(range(1, M, 3), -1))
                bound = 2*sum(j.bit_count() for j, _ in subset.terms)
                cx = tally(subset.circuit(1))['counts'].get('cx', 0)
                self.assertLessEqual(cx, min(bound, counts.get('cx', 0)))

    def test_large_sparse_grid_and_tail(self):
        n = 192
        g = Series(n, {0: 4, 1: -5, 1 << 191: 5, (1 << n)-1: F(1, 10)})
        self.assertEqual(g.top(1).terms, ((1, -5),))
        self.assertEqual(g.discrepancy2(g.top(3)), F(1, 100))
        self.assertEqual(g.top(0).energy, 0)
        run = design(g.top(3), F(1, 100), reference=g)
        self.assertLessEqual(run.infidelity, F(1, 100))
        self.assertEqual(run.costs()['restart']['counts']['cx'], 4)
        self.assertEqual(run.costs()['amplified']['extra_clean'], 191)

    def test_reject_unusable_allocations(self):
        g, z = Series(0, {0: 1}), Series(0, {})
        for args in ((z, 1), (g, 0), (g, -1), (g, 2), (g, F(1, 4), 0)):
            with self.assertRaises(ValueError):
                certify(*args)
        for kw in (dict(reference=z), dict(reference=Series(1, {0: 1})), dict(extra_rms=-1),
                   dict(extra_rms=F(1, 8)), dict(gate_error=F(1, 100)), dict(gate_error=-1)):
            with self.assertRaises(ValueError):
                design(g, F(1, 100), **kw)
        for eps in (0, 1, -1, True, 0.25):
            with self.assertRaises(ValueError):
                design(g, eps)
            with self.assertRaises(ValueError):
                certify(g, 1).costs(eps)
