"""Controls for public development exercises. No external endpoints."""
from fractions import Fraction
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

BENCH = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BENCH / "scripts"))
import proof_study as study
from website.scripts import qcb_proof_finder as finder


class ProofStudyTests(unittest.TestCase):
    def test_prompt_parity_and_no_guide_answers(self):
        tasks = study.packet()
        self.assertEqual(len(tasks), 18)
        for case in {t["case"] for t in tasks}:
            arms = {t["arm"]: json.loads(t["prompt"]) for t in tasks if t["case"] == case}
            edges = arms["structured"].pop("relations")
            self.assertEqual(arms["structured"], arms["flat"])
            cards = arms["flat"].pop("cards")
            self.assertEqual(arms["flat"], arms["question"])
            self.assertEqual({c["id"] for c in cards}, {i for e in edges for i in e["members"]})
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "run"
            report = study.export(path)
            self.assertEqual(report["shared_cores"], 3)
            self.assertEqual(report["packet"], study.score([])["packet"])
            with self.assertRaises(FileExistsError):
                study.export(path)
            for row in (path / "requests.jsonl").read_text(encoding="utf-8").splitlines():
                self.assertEqual(set(json.loads(row)), {"id", "prompt"})
                for r in study.ROUTES:
                    for private in (r.proof, r.witness, r.theorem, r.core):
                        self.assertNotIn(private, json.loads(row)["prompt"])

    def test_pairs_attrition_and_tampering(self):
        tasks = study.packet()
        rows = [{"id": x["id"], "decision": x["gold"], "argument": "fixture"} for x in tasks]
        full = study.score(rows)
        self.assertTrue(full["complete"])
        self.assertFalse(full["arguments_graded"])
        self.assertEqual(full["decision_counts"]["flat"]["both_decisions_correct"], 3)
        for bad in (rows + rows[:1], [{**rows[0], "id": "stale"}], [{**rows[0], "argument": ""}]):
            with self.assertRaises(ValueError):
                study.score(bad)
        missing = [row for t, row in zip(tasks, rows) if t["arm"] != "structured"]
        partial = study.score(missing)
        self.assertFalse(partial["complete"])
        self.assertEqual(partial["paired_by_claim"]["flat_to_structured"]["lost"], 6)
        self.assertEqual(partial["decision_counts"]["structured"]["missing"], 6)
        yes = study.score([{**row, "decision": "supported"} for row in rows])
        for arm in yes["decision_counts"].values():
            self.assertEqual((arm["correct"], arm["both_decisions_correct"]), (3, 0))

    def test_boundary_witnesses_with_exact_scaling(self):
        # Real siblings. The two lengths agree, but an odd map would negate them.
        def squared_length(v):
            return sum(a * a for a in v)

        self.assertEqual(squared_length((1, 0)), squared_length((-1, 0)))
        self.assertEqual(squared_length((-1, 0)), 1)

        # A factor of sqrt(2) is shared by both words, so use integer coordinates.
        def swap(v):
            return (v[1], v[0])

        def scaled_h(v):
            return (v[0] + v[1], v[0] - v[1])

        self.assertEqual(scaled_h(swap((1, 0))), (1, -1))
        self.assertEqual(swap(scaled_h((1, 0))), (1, 1))

        # One-dimensional coefficient space. The selector is the major bit.
        # Each scaled H contributes sqrt(2), hence the exact final division by 2.
        def scaled_p(v):
            return (v[0] + v[2], v[1] + v[3], v[0] - v[2], v[1] - v[3])

        def run(v):
            a, b, c, d = scaled_p(v)
            return [Fraction(x, 2) for x in scaled_p((a, b, d, c))]

        columns = [run([int(i == j) for i in range(4)]) for j in range(4)]
        for i, u in enumerate(columns):
            for j, v in enumerate(columns):
                self.assertEqual(sum(a*b for a, b in zip(u, v)), int(i == j))
        self.assertEqual(columns[0][2:], [Fraction(1, 2), Fraction(-1, 2)])
        self.assertEqual(squared_length(columns[0][2:]), Fraction(1, 2))

    def test_changed_source_or_missing_node_stops_publication(self):
        r = study.ROUTES[0]
        with self.assertRaisesRegex(ValueError, "stale declaration"):
            finder.checked_node(r, r.theorem, {})
        with patch.object(Path, "read_text", return_value="theorem wrong"):
            with self.assertRaisesRegex(ValueError, "changed Lean source"):
                study.packet()
