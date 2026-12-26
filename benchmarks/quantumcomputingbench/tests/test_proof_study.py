"""Controls for public development exercises. No external endpoints."""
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

    def test_changed_source_or_missing_node_stops_publication(self):
        r = study.ROUTES[0]
        with self.assertRaisesRegex(ValueError, "stale declaration"):
            finder.checked_node(r, r.theorem, {})
        with patch.object(Path, "read_text", return_value="theorem wrong"):
            with self.assertRaisesRegex(ValueError, "changed Lean source"):
                study.packet()
