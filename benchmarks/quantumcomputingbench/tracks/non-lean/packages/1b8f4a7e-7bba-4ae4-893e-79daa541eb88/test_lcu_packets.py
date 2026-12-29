"""Check the bound exercises and the isolation of the respondent export."""
from copy import deepcopy
from fractions import Fraction as F
from itertools import permutations, product
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from check_lcu import HERE, PIN
from packet_audit import export, read, verify


class PacketTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest, cls.rows, cls.summary = read(HERE, PIN)

    def test_scope(self):
        self.assertEqual(set(self.rows), {"L1", "L2", "L3"})
        self.assertEqual(self.summary["new_cores_admitted"], 0)
        self.assertEqual(len(self.manifest["core_neighbors"]), 12)
        self.assertEqual(len(self.manifest["proposal_neighbors"]), 5)
        self.assertEqual(self.manifest["source_cards"]["entry"]["end_line"], 220)
        self.assertNotEqual(self.manifest["reviewed_digests"]["author_key"],
                            self.manifest["revision"]["old_key_digest"])

    def test_incomplete_or_modified_answer(self):
        for path, value in (
            (("L1", "admission"), "admitted"),
            (("L2", "proposed_contract", "split"), "train"),
            (("L2", "reference", "steps", 1, "derivation"), "phase-free"),
            (("L1", "review", "comparison", "overlap"), "none"),
            (("L2", "review", "human_approval"), True),
            (("L3", "step_nodes"), [[], []]),
            (("L3", "review", "reconstruction"), "edited"),
        ):
            rows = deepcopy(self.rows)
            node = rows
            for k in path[:-1]:
                node = node[k]
            node[path[-1]] = value
            with self.assertRaises(ValueError):
                verify(self.manifest, rows, HERE, PIN)
        with self.assertRaises(ValueError):
            verify(self.manifest, {"L1": self.rows["L1"]}, HERE, PIN)

    def test_respondent_export(self):
        with TemporaryDirectory() as tmp:
            dest = Path(tmp)/"questions"
            export(dest, self.rows, PIN)
            self.assertEqual(list(dest.iterdir()), [dest/"questions.jsonl"])
            prompts = [json.loads(line) for line in (dest/"questions.jsonl").read_text().splitlines()]
            self.assertEqual(len({p.pop("id") for p in prompts}), 3)
            for prompt, slot in zip(prompts, sorted(self.rows), strict=True):
                contract = self.rows[slot]["proposed_contract"]
                self.assertEqual(prompt, {k: contract[k] for k in ("assumptions", "conventions", "question")})
            with self.assertRaises(FileExistsError):
                export(dest, self.rows, PIN)


class MathematicsTests(unittest.TestCase):
    def test_sharp_return_witnesses(self):
        for a, b in product(range(9), repeat=2):
            if a+b == 0:
                continue
            # First row of a contraction, and of its orthogonal completion.
            x, y = F(a*a-b*b, a*a+b*b), F(2*a*b, a*a+b*b)
            self.assertEqual(x*x+y*y, 1)
            row_error2 = (1-x)**2+y*y
            for z, w in ((0, 0), (-y, x)):
                self.assertEqual(x*z+y*w, 0)
                return_error2 = (1-x)**2+z*z
                if w == z == 0:
                    self.assertEqual(row_error2**2, 4*return_error2)
                else:
                    self.assertEqual(row_error2, return_error2)
        # D|0> = X|0> but DX|0> = -|0>.
        d = ((0, -1), (1, 0))
        self.assertEqual(tuple(row[0] for row in d), (0, 1))
        self.assertEqual(sum((x-y)**2 for x, y in zip(d[0], (0, 1))), 4)

    def test_union_wire_order_and_conjugation(self):
        def place(word, wires):
            return sum(((word >> i) & 1) << w for i, w in enumerate(wires))

        left, right = (3, 1, 0), (0, 2, 3)
        u = (1, 1j, 1, -1j, -1, 1j, 1, 1)
        v = (1j, -1, 1j, 1, 1, -1, 1j, 1)
        physical = sum(x.conjugate()*y for a, x in enumerate(u) for b, y in enumerate(v)
                       if place(a, left) == place(b, right))
        local = sum(u[s+4*t].conjugate()*v[t+4*s] for s, t in product(range(2), repeat=2))
        self.assertEqual(physical, local)
        self.assertNotEqual(local, local.conjugate())
        self.assertNotEqual(place(1, (0,)), place(1, (1,)))

    def test_phase_chord_and_real_overlap(self):
        for u, v in ((3, 4), (-3, 4), (0, 5), (5, 0), (-5, 0)):
            chord2 = F((5-u)**2+v*v, 25)
            self.assertEqual(chord2, 2*(1-F(u, 5)))
            if v:
                self.assertGreater(chord2, (1-F(u, 5))**2)

    def test_common_and_disjoint_optima(self):
        tables = list(product(range(2), repeat=4))
        tables += [(0, 0, 1, 2), (1, 1, 2, 0)]
        for f, g in product(tables, repeat=2):
            matches = [sum(f[a] == g[b] for a, b in enumerate(p)) for p in permutations(range(4))]
            separate = [sum(b == 0 and f[a] == g[0] for a, b in enumerate(p))
                        for p in permutations(range(4))]
            self.assertEqual(2*(4-max(matches)), sum(abs(f.count(j)-g.count(j)) for j in range(3)))
            self.assertEqual(max(separate), int(g[0] in f))
        f, g = tables[-2:]
        self.assertTrue(all(a != b for a, b in zip(f, g)))
        self.assertEqual(sum(f[a] == g[b] for a, b in enumerate((3, 1, 0, 2))), 3)
