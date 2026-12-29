"""Maintainer replay, binding failures and independent finite boundary controls."""
from copy import deepcopy
from fractions import Fraction as F
from itertools import permutations
from math import cos, pi, sin
import re
import unittest

from checkpoint import FOCUS, HERE, VERSION, build, check, header, load_current_admission, public_inputs


class Bindings(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.public = public_inputs()
        cls.provider = load_current_admission(VERSION)
        cls.evidence = build(cls.provider, cls.public)

    def test_replay(self):
        check(self.evidence)
        counts = self.evidence["counts"]
        self.assertEqual([counts[k] for k in ("course", "changed_task_hashes", "selected",
                                              "split_groups", "declarations", "moved_lines")],
                         [29, 29, 5, 4, 14, 6])
        self.assertEqual(counts["splits"], {"train": 1, "dev": 2, "test_public": 2})
        self.assertEqual(self.evidence["admissions_added"], 0)
        self.assertFalse(self.evidence["lean_run"] or self.evidence["model_run"])

    def test_source_lines_and_links(self):
        for info in self.evidence["sources"]["declarations"].values():
            self.assertIn(info["checkout_line"]-info["graph_line"], (0, 3))
        for path in re.findall(r"\]\(([^)]+)\)", (HERE/"REVIEW.md").read_text(encoding="utf-8")):
            self.assertTrue((HERE/path).is_file(), path)

    def test_aliases_and_overlap(self):
        projected, counting, padded, distance, phase = (self.evidence["focus"][c] for c in FOCUS)
        self.assertEqual(projected["duplicate_exposure"]["reviewed_status"], "duplicate")
        self.assertEqual({r["core_id"] for r in counting["comparisons"] if r["same_split_group"]},
                         {"qcb-core-la-006", "qcb-core-la-011"})
        self.assertEqual(len(padded["public_metadata"]), 5)
        self.assertEqual(distance["target_nodes"], phase["target_nodes"])
        self.assertNotEqual(distance["contract_hash"], phase["contract_hash"])
        self.assertEqual(sum(p["same_core"] for p in distance["proposals"]), 1)
        self.assertFalse(any(p["same_core"] for p in phase["proposals"]))
        self.assertEqual({p["material"] for p in phase["transfer_sources"]}, {"solution"})
        self.assertEqual({p["material"] for p in distance["transfer_sources"]}, {"prompt"})
        self.assertEqual({p["pair_id"] for p in projected["public_metadata"]},
                         {"181e217a-021e-5b6a-8f72-ad9a6e6cb22a"})
        self.assertTrue(all(p["mechanism_match"] and not p["shared_nodes"]
                            for p in phase["public_metadata"]))
        self.assertTrue(any(p["mechanism_match"] for p in phase["proposals"]))
        for row in self.evidence["focus"].values():
            self.assertFalse(any(set(FOCUS) & set(p["parents"]) for p in row["public_metadata"]))

    def test_fail_on_contract_exposure_line_or_score_drift(self):
        for path, value in (
            (("focus", FOCUS[4], "contract_hash"), "0"*64),
            (("focus", FOCUS[3], "transfer_sources"), []),
            (("focus", FOCUS[2], "split"), "train"),
            (("focus", FOCUS[0], "duplicate_exposure", "reviewed_status"), "active"),
            (("sources", "declarations", self.evidence["focus"][FOCUS[1]]["target_nodes"][0],
              "checkout_line"), 107),
            (("model_run",), True),
        ):
            altered = deepcopy(self.evidence)
            obj = altered
            for key in path[:-1]:
                obj = obj[key]
            obj[path[-1]] = value
            with self.subTest(path=path), self.assertRaises(ValueError):
                check(altered)

    def test_task_hash_exception_does_not_extend_to_split(self):
        altered = deepcopy(self.public)
        altered["v7"]["entries"][0]["split"] = "invalid"
        with self.assertRaisesRegex(ValueError, "beyond runtime task hashes"):
            build(self.provider, altered)

    def test_header_boundaries(self):
        s = "theorem claim_extra : True := by trivial\n@[simp] theorem claim : True := by trivial\n"
        self.assertEqual(header(s, "claim"), (2, "@[simp] theorem claim : True"))
        for text in (s+s, "def claim : Nat\n\ndef next : Nat := 0", "theorem claim_more := by"):
            with self.assertRaises(ValueError):
                header(text, "claim")


class FiniteControls(unittest.TestCase):
    def test_la008_nonzero_signal_and_order(self):
        # Identity on signal 0, a three-cycle on signal 1.
        perm = [0, 1, 2, 4, 5, 3]
        u = [[int(perm[c] == r) for c in range(6)] for r in range(6)]
        block = [row[3:] for row in u[3:]]
        action = [[sum(row[k]*int(k == 3+j) for k in range(6)) for j in range(3)]
                  for row in u[3:]]
        self.assertEqual(action, block)
        self.assertNotEqual(block, [list(row) for row in zip(*block)])
        self.assertNotEqual(block, [[u[2*i+1][2*j+1] for j in range(3)] for i in range(3)])
        self.assertNotEqual(block, [row[:3] for row in u[:3]])
        same_first = [row[:] for row in block]
        same_first[1][2] += 1
        self.assertEqual([r[0] for r in block], [r[0] for r in same_first])
        self.assertNotEqual(action, same_first)

    def test_la009_cardinality_without_a_gram_assumption(self):
        # Placement alone implies the bound even for all-zero matrices.
        for n in range(6):
            for r in range(n+2):
                placements = list(permutations(range(n), r))
                self.assertEqual(bool(placements), r <= n)
                for positions in placements:
                    spare = set(range(n))-set(positions)
                    self.assertEqual(len(spare), n-r)
                    self.assertEqual(bool(spare), r < n)

    def test_la010_both_bits_and_distinct_grams(self):
        for a, b in ((F(1), F(0)), (F(3, 5), F(4, 5))):
            c = [(a, 0), (0, 0), (b, 0), (0, 0)]

            def gram(vectors):
                return [[sum(x*y for x, y in zip(v, w)) for w in vectors] for v in vectors]

            self.assertEqual(gram(list(zip(*c))), [[1, 0], [0, 0]])
            self.assertEqual(gram(c)[1], [0]*4)
            self.assertEqual(sum((F(-7)*v[0])**2 for v in c), 49)
            if b:
                self.assertLess(a*a, 1)

    def test_la015_gram_against_exact_formula(self):
        for a, b in [(0, 0), (0.3, -1.2), (pi/2, 5*pi/2), (-2*pi, 2*pi)]:
            c = cos(a/2)-cos(b/2)
            s = sin(a/2)-sin(b/2)
            norm_sq = c*c+s*s
            self.assertAlmostEqual(norm_sq, 4*sin((a-b)/4)**2)
            self.assertLessEqual(norm_sq, (a-b)**2/4+1e-14)
            # Spectator decomposition, with an input entangled across the wire.
            contexts = [(1, -2), (2, 1), (3, 1), (0, 0)]
            self.assertAlmostEqual(sum((c*x-s*y)**2+(s*x+c*y)**2 for x, y in contexts),
                                   norm_sq*sum(x*x+y*y for x, y in contexts))

    def test_la016_control_interference(self):
        # Unnormalized amplitudes after undoing the common controlled gate.
        plus, minus = (1, 1), (1, -1)
        self.assertEqual([x*x for x in plus], [x*x for x in minus])
        self.assertEqual(sum(x*y for x, y in zip(plus, minus)), 0)
        self.assertEqual([F(sum(v)**2, 4) for v in (plus, minus)], [1, 0])


if __name__ == "__main__":
    unittest.main()
