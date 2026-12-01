"""Small artifact/proof-delta regressions; no Lean or admission is performed."""
import hashlib
import json
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build_candidates as candidate


class RepairCandidateTests(unittest.TestCase):
    def setUp(self):
        self.packet = json.loads((HERE / "attempt-002/candidates.json").read_text(encoding="utf-8"))

    def test_exact_known_learning_delta_and_unknown_proof_refusal(self):
        rows = [r for r in self.packet["repairs"] if r["scope"] == "learning-validity"]
        self.assertEqual({r["probe_id"] for r in rows}, set(candidate.EXPECTED))
        for row in rows:
            self.assertEqual(candidate.repaired_proof(row["probe_id"], row["original_proof"]), row["candidate_proof"])
            with self.assertRaisesRegex(ValueError, "Unknown original proof"):
                candidate.repaired_proof(row["probe_id"], row["original_proof"] + "\n")

    def test_course_changes_are_exact_two_proof_terms_not_tasks(self):
        rows = [r for r in self.packet["repairs"] if r["scope"] == "course-v1"]
        self.assertEqual({r["node_id"] for r in rows}, {"rank_bridge", "factorization"})
        self.assertEqual(rows[0]["runtime_task"], rows[1]["runtime_task"])
        for row in self.packet["repairs"]:
            self.assertEqual(row["changed_task_fields"], [])
            self.assertEqual(row["runtime_task"]["library_revision"], candidate.RUNTIME)
            self.assertEqual(hashlib.sha256(row["original_proof"].encode()).hexdigest(), row["original_proof_sha256"])
            self.assertEqual(hashlib.sha256(row["candidate_proof"].encode()).hexdigest(), row["candidate_proof_sha256"])
            self.assertNotIn("sorry", row["candidate_proof"].split())
        self.assertEqual(next(r for r in rows if r["node_id"] == "rank_bridge")["candidate_proof"], candidate.RANK_PROOF)
        self.assertEqual(next(r for r in rows if r["node_id"] == "factorization")["candidate_proof"], candidate.FACTOR_PROOF)

    def test_actual_focused_receipt_remains_screen_only(self):
        record = json.loads((HERE / "attempt-002/focused-001/receipt.json").read_text(encoding="utf-8"))
        self.assertEqual(record["actual_exit_code"], 0)
        self.assertEqual(record["status"], "FOCUSED_SCREEN_PASSED")
        self.assertFalse(record["current_benchmark_pass"])
        self.assertFalse(record["per_task_import_dependency_protocol_replayed"])
        self.assertTrue(record["union_imports"])
        self.assertEqual(len(record["axiom_observations"]), 8)
        for axioms in record["axiom_observations"].values():
            self.assertLessEqual(set(axioms), {"propext", "Classical.choice", "Quot.sound"})
        self.assertEqual(hashlib.sha256((HERE / "attempt-002/Candidates.lean").read_bytes()).hexdigest(), record["source_sha256"])
        self.assertEqual(hashlib.sha256((HERE / "attempt-002/focused-001/compile.sanitized.log").read_bytes()).hexdigest(), record["sanitized_log_sha256"])

    def test_creation_time_candidate_and_failed_predecessor_are_not_relabelled(self):
        self.assertEqual(self.packet["status"], "CANDIDATE_NOT_COMPILED")
        self.assertFalse(self.packet["current_benchmark_pass"])
        before = json.loads((HERE / "attempt-001/candidates.json").read_text(encoding="utf-8"))
        self.assertEqual(before["status"], "CANDIDATE_NOT_COMPILED")
        self.assertEqual(len(before["repairs"]), 5)
        self.assertEqual(len(self.packet["repairs"]), 6)
        self.assertEqual(hashlib.sha256((HERE / "attempt-001/Candidates.lean").read_bytes()).hexdigest(), before["source_sha256"])


if __name__ == "__main__":
    unittest.main()
