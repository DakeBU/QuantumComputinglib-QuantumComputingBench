"""Independent full-path and statevector checks for small widths."""

from collections import Counter
from fractions import Fraction
from itertools import product
import math
from random import Random
import unittest

from chain import Chain, compile_cdf_reference, compile_chain


def signed_table(rows):
    weights = []
    for word in range(1 << len(rows)):
        x = [(word >> i) & 1 for i in range(len(rows))]
        factors = [row[(2*x[i-1] if i else 0) + x[i]] for i, row in enumerate(rows)]
        weights.append(math.prod(factors))
    return weights


def replay(n, gates, initial=None):
    vector = [1.] + [0.] * ((1 << n)-1) if initial is None else list(initial)
    for gate in gates:
        if len(set(gate.wires)) != len(gate.wires) or not all(0 <= j < n for j in gate.wires):
            raise AssertionError("illegal gate operand")
        bit = 1 << gate.wires[-1]
        if gate.name == "Ry":
            c, s = math.cos(gate.angle/2), math.sin(gate.angle/2)
            for i in range(1 << n):
                if not i & bit:
                    a, b = vector[i], vector[i+bit]
                    vector[i], vector[i+bit] = a*c-b*s, a*s+b*c
        elif gate.name == "CX":
            mask = 1 << gate.wires[0]
            vector = [vector[i ^ bit if i & mask else i] for i in range(1 << n)]
        else:
            raise AssertionError("unexpected gate")
    return vector


def compare(rows, bits):
    chain = Chain(rows)
    weights = signed_table(rows)
    total = sum(map(abs, weights))
    exact = [(-1 if w < 0 else 1)*math.sqrt(abs(w)/total) for w in weights]
    for compile_plan in (compile_chain, compile_cdf_reference):
        plan = compile_plan(chain, bits)
        output = replay(len(rows), plan.gates)
        yield plan, math.dist(output, exact)


class ChainTests(unittest.TestCase):
    def check_case(self, rows, bits=14):
        n, chain = len(rows), Chain(rows)
        weights = signed_table(rows)
        self.assertEqual(chain.total, sum(map(abs, weights)))
        self.assertEqual(chain.cdf(0), 0)
        for j, w in enumerate(weights):
            self.assertEqual(chain.cdf(j+1) - chain.cdf(j), abs(w))
        for d in range(n+1):
            for x in range(1 << d):
                mass = chain.low_mass(d, x)
                self.assertEqual(mass, sum(map(abs, weights[x::1 << d])))
                if d < n:
                    self.assertEqual(mass, chain.low_mass(d+1, x) + chain.low_mass(d+1, x+(1 << d)))
        for i, (plan, error) in enumerate(compare(rows, bits)):
            self.assertLess(plan.error_squared_bound, Fraction(1, 1 << (2*bits)))
            self.assertLessEqual(error**2, plan.error_squared_bound)
            counts = Counter(g.name for g in plan.gates)
            ry = (1 << n)-1 if i else max(0, 2*n-1)
            self.assertEqual(counts["Ry"], ry)
            self.assertEqual(counts["CX"], 2*(ry-n))
            for g in plan.gates:
                if g.name == "Ry":
                    self.assertIsInstance(g.angle, Fraction)
                    self.assertEqual((1 << (plan.angle_bits + max(n-1, 1))) % g.angle.denominator, 0)
            output = replay(n, plan.gates)
            restored = replay(n, (g.inverse() for g in reversed(plan.gates)), output)
            self.assertLess(math.dist(restored, [1.] + [0.] * ((1 << n)-1)), 1e-12)

    def test_empty_and_single_wire_signs(self):
        self.check_case([])
        for left, right in product((-3, 0, 2), repeat=2):
            if left or right:
                self.check_case([(left, right)])

    def test_all_two_wire_ternary_tables(self):
        valid = 0
        for entries in product((-1, 0, 1), repeat=6):
            rows = [entries[:2], entries[2:]]
            if not any(signed_table(rows)):
                with self.assertRaises(ValueError):
                    Chain(rows)
                continue
            self.check_case(rows, bits=4)
            valid += 1
        self.assertEqual(valid, 608)

    def test_lesson_distinguishes_low_prefix_from_contiguous_half(self):
        rows = [(1, 1), (0, 1, 0, 3)]
        chain = Chain(rows)
        self.assertEqual([chain.cdf(i)+5 for i in range(5)], [5, 5, 5, 6, 9])
        self.assertEqual(chain.low_mass(1, 0), 1)
        self.check_case(rows)

    def test_suffix_conditioning_and_unreachable_prefix(self):
        rows = [(1, 1), (1, 2, 0, 5), (0, 0, -1, 3), (3, -1, 4, -2)]
        chain = Chain(rows)
        self.assertEqual(chain.low_mass(1, 0) * 5, chain.low_mass(1, 1) * 2)
        self.assertEqual(chain.low_mass(2, 0), 0)
        self.check_case(rows, bits=1)
        self.check_case(rows, bits=23)
        self.check_case([(1, 0), (1, 1, 1, 1), (1, -2, -3, 4)])

    def test_signs_change_amplitudes_with_unchanged_masses(self):
        plus = Chain([(1, 1), (1, 1, 1, 1)])
        minus = Chain([(1, -1), (1, 1, 1, 1)])
        a, b = [replay(2, compile_chain(c, 20).gates) for c in (plus, minus)]
        self.assertLess(math.dist(list(map(abs, a)), list(map(abs, b))), 1e-6)
        self.assertLess(abs(sum(x*y for x, y in zip(a, b))), 1e-6)

    def test_nonuniform_paths_against_direct_product(self):
        rng = Random(20261228)
        for n in range(2, 7):
            for _ in range(3):
                rows = [(1, -2)] + [(1, *(rng.randint(-4, 4) for _ in range(3))) for _ in range(n-1)]
                self.check_case(rows)
        self.check_case([(1 << 801, -7), (-3, 1 << 900, 2, 0)])

    def test_linear_emission_at_large_width(self):
        n = 128
        chain = Chain([(1, -1)] + [(1, 2, -2, 1)]*(n-1))
        self.assertEqual(chain.total, 2*3**(n-1))
        self.assertEqual(chain.cdf(1 << (n-1)), 3**(n-1))
        plan = compile_chain(chain, 30)
        self.assertEqual(len(plan.gates), 4*n-3)
        self.assertTrue(all(g.wires[-1]-g.wires[0] == 1 for g in plan.gates if g.name == "CX"))

    def test_invalid_data_and_domains(self):
        for rows in ([(0, 0)], [(1, 2), (0, 0, 0, 0)], [(1, 0), (0, 0, 1, 2)],
                     [(True, 1)], [(1.0, 2)], [(1,)], [(1, 2), (1, 2)]):
            with self.assertRaises(ValueError):
                Chain(rows)
        c = Chain([(1, 1)])
        for args in ((0, 1), (1, -1), (2, 1), (-1, 0)):
            with self.assertRaises(ValueError):
                c.low_mass(*args)
        for endpoint in (-1, 3, False):
            with self.assertRaises(ValueError):
                c.cdf(endpoint)
        for bits in (0, -1, True, 1.5):
            with self.assertRaises(ValueError):
                compile_chain(c, bits)


if __name__ == "__main__":
    unittest.main()
