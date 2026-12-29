"""Check the gate and tensor conventions without using the witness recurrence."""
from itertools import product
import unittest

from path_state import PathState, inverse, tally


def simulate(x, gates):
    """Return Gaussian integer amplitudes and the exponent of sqrt(2) omitted."""
    a, power = {x: 1}, 0
    for op, q, *dest in gates:
        out = {}
        if op == "h":
            power += 1
        for word, v in a.items():
            bit = word >> q & 1
            if op == "h":
                y = word ^ (1 << q)
                out[y] = out.get(y, 0) + v
                out[word] = out.get(word, 0) + (-v if bit else v)
            elif op == "cx":
                out[word ^ (bit << dest[0])] = v
            else:
                out[word] = v*({"s": 1j, "sdg": -1j, "z": -1}[op] if bit else 1)
        a = {w: v for w, v in out.items() if v}
    return a, power


def amplitude(path, x):
    phase = sum(p*((x >> i) & 1) for i, p in enumerate(path.powers))
    return 1j**(phase % 4)*(-1)**(x & (x >> 1) & path.edges).bit_count()


def contract(cores, x):
    a = [1]
    for i, core in enumerate(cores):
        matrix = core[(x >> i) & 1]
        a = [sum(u*v for u, v in zip(a, col, strict=True)) for col in zip(*matrix)]
    value, = a
    return value


class PathTests(unittest.TestCase):
    def test_every_phase_and_edge_through_three_sites(self):
        for n in (1, 2, 3):
            for p in product(range(4), repeat=n):
                for edges in range(1 << (n-1)):
                    path = PathState(p, edges)
                    cost = tally(n, path.preparation())
                    self.assertEqual(cost["gates"], n+3*edges.bit_count()+n-p.count(0))
                    self.assertLessEqual(cost["depth"], 8)
                    prepared, h = simulate(0, path.preparation())
                    self.assertEqual(h, n+2*edges.bit_count())
                    for x in range(1 << n):
                        f = amplitude(path, x)
                        self.assertEqual(contract(path.cores(), x), f)
                        self.assertEqual(prepared[x], f*(1 << edges.bit_count()))
                    for s in range(1 << n):
                        t = path.setting(s)
                        # Verify B† Z_mask B including the sign and the ordered flips.
                        b = tuple(t.basis())
                        op = b + tuple(("z", j) for j in range(n) if t.mask >> j & 1) + inverse(b)
                        for x in range(1 << n):
                            values, h = simulate(x, op)
                            expected = amplitude(path, x ^ s)*amplitude(path, x).conjugate()
                            self.assertEqual(values, {x ^ s: expected*t.sign*(1 << (h//2))})

    def test_signed_patterns_and_packing(self):
        t = PathState((0, 0, 0), 3).setting(7)
        self.assertEqual((t.axes, t.sign), ("YXY", -1))
        self.assertEqual(t.outcome(3), -1)
        self.assertEqual(t.outcome(7), 1)
        t = PathState((0, 0), 1).setting(3)
        self.assertEqual((t.axes, t.sign), ("YY", 1))
        a = PathState((1, 3, 2, 0, 0), 13)
        for s in range(32):
            t = a.setting(s)
            self.assertEqual(t.mask & s, s)
            self.assertLessEqual(tally(5, t.basis())["depth"], 2)
        self.assertRaises(ValueError, a.setting(1).outcome, 4)
        self.assertRaises(ValueError, a.setting(0).outcome, True)

    def test_domains(self):
        for p, e in (((), 0), ([4], 0), ([0], 1), ([0], False), ([1, 2], -1)):
            self.assertRaises(ValueError, PathState, p, e)
        p = [2]
        a = PathState(p, 0)
        p[0] = 0
        self.assertEqual(a.setting(1).sign, -1)
        for s in (-1, 2, True, 0.0):
            self.assertRaises(ValueError, a.setting, s)


if __name__ == "__main__":
    unittest.main()
