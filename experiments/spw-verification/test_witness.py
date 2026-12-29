"""Exact noise, independence, finite-budget and transcript tests."""
from fractions import Fraction as F
from itertools import product, repeat
from math import prod
from unittest import TestCase

from path_state import PathState
from witness import Protocol


def path(n):
    return PathState([i % 4 for i in range(n)], (1 << (n-1))-1)


def signed_average(p, eigenword, shift=0):
    """Enumerate setting and classical flip masks for U|eigenword⟩."""
    total = p.constant
    for word in range(1, 1 << p.target.n):
        setting = p.target.setting(word)
        rates = [p.rates[i]["XYZ".index(a)]+shift
                 for i, a in enumerate(setting.axes) if a != "I"]
        for flips in product((0, 1), repeat=len(rates)):
            prob = prod(rate if f else 1-rate for f, rate in zip(flips, rates))
            parity = (-1)**(sum(flips)+(word & eigenword).bit_count())
            total += p.probability(word)*prob*parity*p.scale
    return total


class WitnessTests(TestCase):
    def test_mean_variance_and_costs(self):
        for n in range(1, 6):
            rates = [[F(i+j+1, 20) for j in range(3)] for i in range(n)]
            p = Protocol(path(n), rates)
            means = p.mean_actions()
            h = sdg = reads = mass = 0
            for s in range(1, 1 << n):
                t = p.target.setting(s)
                prob = p.probability(s)
                mass += prob
                a, b = p.chain.interval(s)
                for ticket in (a-p.chain.denominator, b-p.chain.denominator-1):
                    self.assertEqual(p.setting(ticket), t)
                h += prob*sum(g[0] == "h" for g in t.basis())
                sdg += prob*sum(g[0] == "sdg" for g in t.basis())
                reads += prob*t.mask.bit_count()
                lam = prod(1-2*rates[i]["XYZ".index(c)]
                           for i, c in enumerate(t.axes) if c != "I")
                self.assertEqual(prob*lam*p.scale, p.constant)
            self.assertEqual(mass, 1)
            self.assertEqual(means, dict(h=h, sdg=sdg, reads=reads))
            self.assertEqual(p.probability(0), 0)
            for y in range(1 << n):
                mean = signed_average(p, y)
                self.assertEqual(mean, int(not y))
                self.assertGreaterEqual(p.scale**2-(mean-p.constant)**2, 0)

    def test_calibration_and_adversarial_outcomes(self):
        r = F(1, 200)
        for n in range(1, 5):
            p = Protocol(path(n), F(1, 20), radius=r, tv=F(1, 100))
            self.assertEqual(signed_average(p, 0, -r)-1, p.calibration_bias)
            for y in range(1 << n):
                for shift in (-r, r):
                    error = abs(signed_average(p, y, shift)-int(not y))
                    self.assertLessEqual(error+2*p.scale*p.tv, p.bias)
        self.assertRaises(ValueError, p.plan, p.bias, F(1, 3))

    def test_all_ticket_draws_and_exhaustion(self):
        plan = Protocol(path(2)).plan(F(3, 4), F(1, 4))
        self.assertEqual(plan.random_width, 2)
        # One or more rejections, then success on the very last allowed draw.
        for rejected in range(plan.attempts):
            for ticket in range(3):
                source = iter([3]*rejected+[ticket])
                self.assertEqual(plan.draw(lambda width: next(source)), ticket)
        self.assertRaises(RuntimeError, plan.draw, lambda width: 3)
        for bad in (True, -1, 4):
            self.assertRaises(ValueError, plan.draw, lambda width: bad)
        self.assertLessEqual(plan.shots*F(1, 2**plan.attempts), plan.delta/2)
        single = Protocol(path(1)).plan(F(1, 4), F(1, 10))
        self.assertEqual(single.draw(lambda _: self.fail("needed no entropy")), 0)
        self.assertEqual(single.resources()["coin_bits_upper"], 0)

    def test_unread_wires_missing_and_extra_records(self):
        plan = Protocol(PathState([0, 0], 0)).plan(F(1, 2), F(1, 4))
        n = plan.shots
        self.assertEqual(n, 18)
        self.assertEqual(plan.protocol.setting(0).axes, "IX")
        self.assertEqual(plan.estimate(repeat((0, 0), n)).point, 1)
        self.assertEqual(plan.estimate(repeat((0, 2), n)).point, 0)
        self.assertEqual(plan.estimate(repeat((0, 2), n)).raw, F(-1, 2))
        self.assertRaises(ValueError, plan.estimate, repeat((0, 0), n-1))
        for bad in ((0, 1), (False, 0), (3, 0), {0, 1}, b"12", {0: 0, 1: 1}, 1):
            self.assertRaises(ValueError, plan.estimate, repeat(bad, n))
        for extra in (None, (0, 0), plan):
            self.assertRaises(ValueError, plan.estimate, [(0, 0)]*n+[extra])

    def test_exact_budget_and_machine_integer_boundary(self):
        p = Protocol(path(1))
        class Limited(int):
            def __mul__(self, other):
                raise AssertionError("uncanonicalized multiplicand")

        tiny = F(1, Limited(1 << 32))
        self.assertEqual(p.plan(tiny, F(1, 10)).shots, 3 << 64)
        try:
            import numpy as np
        except ImportError:
            return
        small = F(1, np.int64(1 << 32))
        self.assertEqual(p.plan(small, F(1, 10)).shots, 3 << 64)
        self.assertEqual(Protocol(path(3), small).scale, Protocol(path(3), tiny).scale)

    def test_known_costs_and_product_limit(self):
        for n in (2, 4, 16, 64):
            r = F(1, 100)
            product_path = PathState([0]*n, 0)
            p = Protocol(product_path, r)
            self.assertEqual(p.scale, ((1-r)/(1-2*r))**n-F(1, 2**n))
        p = Protocol(path(64), r)
        budget = p.plan(F(1, 20), F(1, 20)).resources()
        self.assertEqual(budget["copies"], 39142)
        self.assertLessEqual(budget["mean"]["reads"], 64*39142)
        self.assertEqual(budget["reference_preparation"]["t_count"], 0)

    def test_invalid_and_snapshot(self):
        a = path(1)
        for rate in (-1, F(1, 2), .01, True, [], [[0]], [[0, True, 0]]):
            self.assertRaises(ValueError, Protocol, a, rate)
        self.assertRaises(ValueError, Protocol, a, F(1, 4), radius=F(1, 4))
        self.assertRaises(ValueError, Protocol, a, tv=2)
        self.assertEqual(Protocol(a, tv=F(3, 5)).plan(F(4, 5), F(1, 4)).shots, 50)
        data = [[0, 0, F(1, 4)]]
        p = Protocol(a, data)
        data[0][0] = 1
        self.assertEqual(p.rates[0][0], 0)
        for x in (False, -1, 1, .1):
            self.assertRaises(ValueError, p.plan, F(1, 10), x)
            self.assertRaises(ValueError, p.plan, x, F(1, 10))
        for x in (False, -1, 2):
            self.assertRaises(ValueError, p.probability, x)
