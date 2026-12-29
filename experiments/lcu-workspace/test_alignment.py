"""Exhaustive small matching checks and basis-state replay of address gates."""
from itertools import permutations, product
import unittest

from alignment import align, permutation_gates


class AlignmentTests(unittest.TestCase):
    def test_exhaustive_optimum(self):
        for n in (1, 2, 4):
            candidates = tuple(permutations(range(n)))
            samplers = tuple(product(range(3), repeat=n))
            for f, g in product(samplers, repeat=2):
                def score(p):
                    return sum(x == g[b] for x, b in zip(f, p))

                result = align(f, g)
                self.assertIn(result, candidates)
                self.assertEqual(score(result), max(map(score, candidates)))

    def test_matching_and_leftover_order(self):
        self.assertEqual(align((0, 0, 1, 2), (1, 1, 2, 0)), (3, 1, 0, 2))
        big = 1 << 1000
        f = [big, 5, 1, big, 2, 5, 1, 5]
        g = [2, 2, 5, big, 3, big, 5, 4]
        self.assertEqual(align(f, g), (3, 2, 1, 5, 0, 6, 4, 7))
        self.assertEqual(align(f, f), tuple(range(8)))

    def test_invalid_samplers(self):
        for f in ((), (0, 1, 2)):
            with self.assertRaises(ValueError):
                align(f, f)
        for f in ((0,), (False, 1), (0, -1), (1.0, 0), {0, 1}, "01", None):
            with self.assertRaises(ValueError):
                align(f, (1, 0))
            with self.assertRaises(ValueError):
                align((1, 0), f)


class PermutationTests(unittest.TestCase):
    def check_action(self, p, address, scratch=(), spectators=0):
        gates = tuple(permutation_gates(p, address, scratch))
        allowed = set(address) | set(scratch)
        for op, *wires in gates:
            self.assertEqual(len(wires), {"x": 1, "cx": 2, "ccx": 3}[op])
            self.assertEqual(len(wires), len(set(wires)))
            self.assertTrue(set(wires) <= allowed)

        def word(a):
            return spectators | sum(1 << w for i, w in enumerate(address) if a & (1 << i))

        for a, b in enumerate(p):
            state = word(a)
            for _, *controls, target in gates:
                if all(state & (1 << w) for w in controls):
                    state ^= 1 << target
            self.assertEqual(state, word(b))
        return gates

    def test_all_small_permutations(self):
        for address in ((), (3,), (4, 1)):
            for p in permutations(range(1 << len(address))):
                self.check_action(p, address, spectators=5)

    def test_path_order_and_restored_interior(self):
        p = (7, 1, 2, 3, 4, 5, 6, 0)
        gates = self.check_action(p, (5, 3, 0))
        self.assertEqual([g[-1] for g in gates if g[0] == "ccx"], [5, 3, 0, 3, 5])

    def test_noncontiguous_wires_and_clean_scratch(self):
        p = tuple((5*a + 7) % 32 for a in range(32))
        self.check_action(p, (8, 0, 12, 5, 3), (10, 2), spectators=0b1010010)
        self.check_action(align((0, 0, 1, 2), (1, 1, 2, 0)), (6, 1), (0,))

    def test_snapshot_before_emission(self):
        p, address = [1, 0], [3]
        gates = permutation_gates(p, address)
        p.reverse()
        address[0] = 7
        self.assertEqual(tuple(gates), (("x", 3),))

    def test_invalid_input_rejected_before_iteration(self):
        for p in ((), (0,), (0, 0), (0, 2), (0, -1), (0, True), (1.0, 0), None):
            with self.assertRaises(ValueError):
                permutation_gates(p, (0,))
        for address, scratch in [((0, 0), ()), ((0, 1), (0,)), ((2, 1), (0, 0)),
                                 ((0, -1), ()), ((0, True), ()), ((0, 1), (2.0,)),
                                 ((0, 1), None), ({0, 1}, ())]:
            with self.assertRaises(ValueError):
                permutation_gates(range(4), address, scratch)
        with self.assertRaises(ValueError):
            permutation_gates(range(16), range(4))


if __name__ == "__main__":
    unittest.main()
