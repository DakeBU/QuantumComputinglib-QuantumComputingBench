"""Exact label and gate checks for sparse offset permutations."""

from collections import deque
from itertools import combinations
import unittest

from shared import inverse, tally
from sparse import loader, swaps


def _shortest_completions(n):
    """BFS on full permutations. First visit to a prefix gives its optimum."""
    identity = tuple(range(1 << n))
    queue = deque([(identity, 0)])
    seen = {identity}
    prefixes = set()
    while queue:
        p, distance = queue.popleft()
        for r in range(len(p) + 1):
            prefix = p[:r]
            if prefix not in prefixes:
                prefixes.add(prefix)
                yield prefix, p, distance
        # Swapping entries in positions i and j exchanges output labels p[i], p[j].
        q = list(p)
        for i, j in combinations(range(len(p)), 2):
            q[i], q[j] = q[j], q[i]
            candidate = tuple(q)
            q[i], q[j] = q[j], q[i]
            if candidate not in seen:
                seen.add(candidate)
                queue.append((candidate, distance + 1))


def _run(trace, state):
    for _, *controls, target in trace:
        if all(state & (1 << wire) for wire in controls):
            state ^= 1 << target
    return state


class SparseTests(unittest.TestCase):
    def check_gates(self, offsets, expected, word, work):
        n = len(word)
        trace = loader(n, offsets, word, work)
        self.assertIsInstance(trace, tuple)
        undo = inverse(trace)
        width = max(word + work, default=-1) + 2
        counts = tally(width, trace)["counts"]
        self.assertLessEqual(counts.keys(), {"x", "cx", "ccx"})
        if n >= 3:
            steps = sum(2 * (a ^ b).bit_count() - 1 for a, b in swaps(n, offsets))
            self.assertEqual(counts.get("ccx", 0), (2*n - 5) * steps)

        spectators = (1 << width) - 1 - sum(1 << w for w in word + work)

        def encode(x):
            return spectators | sum(((x >> i) & 1) << w for i, w in enumerate(word))

        for x, y in expected:
            self.assertEqual(_run(trace, encode(x)), encode(y))
            self.assertEqual(_run(undo, encode(y)), encode(x))

    def test_all_injections_through_three_bits(self):
        for n, total in enumerate((2, 5, 65, 109601)):
            checked = 0
            for offsets, optimum, cost in _shortest_completions(n):
                pairs = swaps(n, offsets)
                self.assertEqual(len(pairs), cost)
                image = list(range(1 << n))
                for a, b in pairs:
                    image = [b if x == a else a if x == b else x for x in image]
                self.assertEqual(tuple(image), optimum)
                if n <= 2 or len(offsets) <= 3:
                    self.check_gates(offsets, enumerate(optimum), tuple(range(n)), ())
                checked += 1
            self.assertEqual(checked, total)

    def test_path_heads_and_noncontiguous_wires(self):
        # 5 -> 0 -> 3 -> 63, 4 -> 1 -> 55, a fixed point and a 3-cycle.
        f = (3, 55, 2, 63, 1, 0, 7, 8, 6)
        expected = list(range(64))
        expected[:len(f)] = f
        expected[63], expected[55] = 5, 4
        self.check_gates(f, enumerate(expected), (8, 3, 0, 11, 2, 7), (9, 1, 5))

    def test_sparse_wide_word(self):
        n = 80
        end, top = (1 << 79) + 3, (1 << n) - 1
        f = (2, 3, end, 1, 4, top)
        expected = dict(enumerate(f))
        expected.update({end: 0, top: 5, 7: 7, top - 1: top - 1})
        self.assertEqual(len(swaps(n, f)), 4)
        self.check_gates(f, expected.items(), tuple(range(n)), tuple(range(n, 2*n)))

    def test_invalid_inputs(self):
        for n in (True, -1, 1.0):
            with self.assertRaises(ValueError):
                swaps(n, ())
        for f in ((0, 0), (7, 1, 7), (8,), (-1,), (True,), (1.0,), {0}, None):
            with self.assertRaises(ValueError):
                swaps(3, f)
        with self.assertRaises(ValueError):
            swaps(1, (0, 1, 2))
        for word, work in [((0, 1, 2), (4,)), ((0, 1, 2, 3), ()),
                           ((0, 1, 2, 3), (1,)), ((0, 1, 2, 3), (4, 4)),
                           ((0, 1, 2, 2), (4,)), ((0, 1, 2, 3), (True,))]:
            with self.assertRaises(ValueError):
                loader(4, (), word, work)


if __name__ == "__main__":
    unittest.main()
