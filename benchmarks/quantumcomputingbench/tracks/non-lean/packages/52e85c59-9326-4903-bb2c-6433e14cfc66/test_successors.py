"""Contract regressions and small, independent checks of the mathematical witnesses."""
import cmath
import itertools
import json
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path

from check_successors import audit, check_catalog, export, read_batch
from qcb_runtime_inputs import load_history


class TestIntake(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest, cls.cases = read_batch()

    def test_proposals_only(self):
        audit(self.manifest, self.cases)
        self.assertEqual(set(self.cases), {"211", "212", "213", "215", "217", "218", "219"})
        self.assertEqual({k for k, (_, p, _) in self.cases.items() if "conventions" not in p},
                         {"212", "218"})
        self.assertEqual(self.manifest["new_cores"], 0)

    def test_reject_changed_evidence(self):
        for part, key, bad in ((0, "question", "other"), (0, "split", "dev"),
                               (1, "conventions", []), (1, "rubric", []),
                               (2, "question_first", {}), (2, "human_approval", True)):
            with self.subTest(key=key), self.assertRaises(ValueError):
                edited = deepcopy(self.cases)
                edited["211"][part][key] = bad
                audit(self.manifest, edited)

    def test_reject_stale_finding_and_missing_case(self):
        other = deepcopy(self.manifest)
        other["cases"]["211"]["prior_withdrawal"]["finding_digest"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "old review"):
            audit(other, self.cases)
        with self.assertRaisesRegex(ValueError, "omitted"):
            audit(self.manifest, {k: v for k, v in self.cases.items() if k != "219"})

    def test_require_exact_step_graph(self):
        edited = deepcopy(self.cases)
        steps = edited["211"][1]["exposition"]["semantic_steps"]
        before = steps[0]["supporting_nodes"]
        node = next(n for n in edited["211"][0]["target_nodes"] if [n] != before)
        steps[0]["supporting_nodes"] = [node]
        with self.assertRaisesRegex(ValueError, "step binding"):
            audit(self.manifest, edited)

    def test_held_population(self):
        catalog = load_history()["catalog"]
        row = next(i for i in catalog["withheld_cores"] if i["core_id"] == "qcb-core-plan-211")
        row["family"] = "different"
        with self.assertRaisesRegex(ValueError, "identity"):
            check_catalog(catalog, self.manifest, self.cases)
        catalog["withheld_cores"].pop()
        with self.assertRaisesRegex(ValueError, "population"):
            check_catalog(catalog, self.manifest, self.cases)

    def test_prompt_only_export(self):
        with tempfile.TemporaryDirectory() as root:
            out = Path(root) / "export"
            export(out, self.cases)
            prompts, keys = [[json.loads(s) for s in (out / name).read_text(encoding="utf8").splitlines()]
                             for name in ("questions.jsonl", "operator.jsonl")]
            self.assertEqual(len(prompts), len(keys))
            self.assertEqual(len({q["id"] for q in prompts}), 7)
            for prompt, key in zip(prompts, keys):
                self.assertEqual(set(prompt), {"id", "question", "assumptions", "conventions"})
                self.assertEqual(prompt["id"], key["id"])
                self.assertEqual(prompt["question"], key["proposal"]["question"])
            with self.assertRaises(FileExistsError):
                export(out, self.cases)


class TestExamples(unittest.TestCase):
    def test_211_masked_completion(self):
        support = {(0, 0)} | set(itertools.product((1, 2), repeat=2))
        # Exhaust every possible simple added edge at the one deficient row.
        self.assertFalse(any((0, i) not in support and sum(c == i for _, c in support) < 2
                             for i in range(3)))
        routes = [(0, 1, 2), (0, 2, 1)]
        self.assertTrue(all(sorted(r) == list(range(3)) for r in routes))
        hits = [(i, j) for k, route in enumerate(routes) for j, i in enumerate(route)
                if (k, j) != (1, 0)]
        self.assertCountEqual(hits, support)

    def test_212_permutation_only(self):
        def selected(a, masks):
            return [[sum(a[i][j] * masks[k][j] * (i == route[j]) for k, route in
                         enumerate(((0, 1), (0, 1)))) / 2 for j in range(2)] for i in range(2)]
        identity, swap = [[1, 0], [0, 1]], [[0, 1], [1, 0]]
        self.assertEqual(selected(identity, [[1, 1]] * 2), identity)
        self.assertEqual(selected(identity, [[1, 1], [0, 0]]), [[.5, 0], [0, .5]])
        for mask in itertools.product((0, 1), repeat=4):
            self.assertEqual(selected(swap, (mask[:2], mask[2:])), [[0, 0], [0, 0]])

    def test_213_location_inverse(self):
        # Singleton support is the cyclic shift by one. Work after SWAP is j.
        outputs = []
        for j in range(4):
            i = (j + 1) % 4
            row_permutation = [(i - 1 + label) % 4 for label in range(4)]
            self.assertEqual(row_permutation.index(j), 0)
            outputs.append(row_permutation[j])
        self.assertEqual(outputs, [0, 2, 0, 2])

    def test_215_signed_swap(self):
        def phase(z):
            return z / abs(z) if z else 1
        for a in (-1, -.5, .5, .3 + .4j, .3 - .4j, 0):
            # Use +0 imaginary part on the negative real cut for both roots.
            b = a if isinstance(a, (float, int)) else a.conjugate()
            original = cmath.sqrt(b).conjugate() * cmath.sqrt(a)
            self.assertAlmostEqual(original, abs(a) if a in (-1, -.5) else a)
            self.assertAlmostEqual(phase(a) * phase(b), 1)
            self.assertAlmostEqual(phase(a) * abs(a), a)

    def test_217_mixed_parity(self):
        spectrum = (1, -1, 0)
        right = lambda x: x**3 + x**2 - x
        balanced = lambda x: x + x**2 - 1
        for x in spectrum:
            self.assertEqual(right(x), right(abs(x)))
            self.assertEqual(balanced(x), (-1 if x < 0 else 1) * balanced(abs(x)))
        for f in (right, balanced):
            self.assertNotIn(f(2), (f(-2), -f(-2)))

    def test_218_dilation_and_success(self):
        # A = diag(1, 0), f(x) = x and scale 2. The extra signal can fail.
        for psi, expected in (((1, 0), .25), ((0, 1), 0)):
            def apply_h(v):
                return v[2], 0, v[0], 0
            plus = (*psi, *psi)
            minus = (*psi, *(-x for x in psi))
            for eigen, vector in ((psi[0], plus), (-psi[0], minus)):
                self.assertEqual(apply_h(vector), tuple(eigen * x for x in vector))
            selected = apply_h((*psi, 0, 0))
            self.assertEqual(sum((x / 2)**2 for x in selected), expected)

    def test_219_basis_obstructions(self):
        def transpose(a):
            return tuple(zip(*a))

        def mul(a, b):
            return tuple(tuple(sum(x * y for x, y in zip(row, col)) for col in transpose(b))
                         for row in a)

        # M = sqrt(2) A and Q = sqrt(2) W. Scalar factors preserve these zero tests.
        m, q = ((2, -1), (2, 1)), ((1, -1), (1, 1))
        self.assertEqual(mul(transpose(m), m), ((8, 0), (0, 2)))
        a2 = mul(m, m)
        for matrix in (m, a2):
            self.assertNotEqual(mul(matrix, transpose(matrix)), mul(transpose(matrix), matrix))
        for obstruction in (a2, mul(transpose(q), a2), mul(mul(transpose(q), a2), q)):
            self.assertNotEqual(obstruction[0][1], 0)
        scaled_inverse = mul(((1, 0), (0, 2)), transpose(q))
        self.assertEqual(mul(m, scaled_inverse), ((4, 0), (0, 4)))
        self.assertEqual(mul(scaled_inverse, m), ((4, 0), (0, 4)))
