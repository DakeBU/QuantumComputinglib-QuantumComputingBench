"""Offline regression tests; no upstream Lean or metaprogram is executed."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

SPEC = importlib.util.spec_from_file_location("lattices_intake", Path(__file__).with_name("intake.py"))
intake = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(intake)


class IntakeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.repo = Path(self.temp.name)
        self.run_git("init", "-q")
        self.run_git("config", "core.autocrlf", "false")
        for name in intake.REQUIRED:
            body = "fixture only\n"
            if name == "lean-toolchain":
                body = "leanprover/lean4:v4.34.1\n"
            elif name == "lake-manifest.json":
                body = json.dumps({"packages": [{"name": "mathlib", "url": "https://example.invalid/mathlib", "rev": "fixture"}]})
            elif name.startswith("comparator-"):
                body = json.dumps({"challenge_module": "Challenge.Test", "solution_module": "Solution.Test", "theorem_names": ["Test.root"]})
            self.write(f"lattices/{name}", body)
        self.write("lattices/Challenge/Test.lean", "theorem target : True := by sorry\n")
        self.write("lattices/proof/Test.lean", "public import Mathlib.Data.Nat.Basic\n/- sorry /- axiom -/ -/\n-- admit\ntheorem target : True := by trivial\n")
        self.run_git("add", "lattices")
        self.run_git("-c", "user.name=Intake Test", "-c", "user.email=intake@example.invalid", "commit", "-qm", "fixture")
        self.commit = self.run_git("rev-parse", "HEAD").strip()

    def run_git(self, *args):
        proc = subprocess.run(["git", "-C", str(self.repo), *args], capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        return proc.stdout

    def write(self, name, body):
        path = self.repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body, encoding="utf-8", newline="\n")

    def inventory(self):
        return intake.build_inventory(self.repo, expected_commit=self.commit)

    def test_clean_snapshot_is_reproducible_and_portable(self):
        result = self.inventory()
        self.assertEqual(result, self.inventory())
        self.assertEqual(result["commit"], self.commit)
        self.assertEqual(result["summary"]["lean_file_count"], 2)
        self.assertEqual(result["summary"]["trust_markers_outside_challenge"], [])
        payload = json.dumps(result)
        self.assertNotIn(str(self.repo), payload)
        self.assertIn("No Lean build", result["evidence_boundary"])
        self.assertTrue(all(row["replay_status"] == "NOT_RUN" for row in result["comparisons"]))

    def test_placeholder_statements_are_not_proofs(self):
        rows = {r["path"]: r for r in self.inventory()["files"]}
        challenge = rows["lattices/Challenge/Test.lean"]
        self.assertIn("not-proof", challenge["role"])
        self.assertEqual(challenge["trust_markers"], [{"line": 1, "token": "sorry"}])
        proof = rows["lattices/proof/Test.lean"]
        self.assertEqual(proof["trust_markers"], [])
        self.assertEqual(proof["lexical_imports"], ["Mathlib.Data.Nat.Basic"])

    def test_default_pin_is_not_a_runtime_option(self):
        with self.assertRaisesRegex(ValueError, "commit mismatch"):
            intake.build_inventory(self.repo)

    def test_dirty_tracked_scope_rejects(self):
        self.write("lattices/NOTICE", "changed notice")
        with self.assertRaisesRegex(ValueError, "dirty"):
            self.inventory()

    def test_untracked_scope_rejects(self):
        self.write("lattices/new.lean", "theorem unexpected : True := by trivial")
        with self.assertRaisesRegex(ValueError, "dirty"):
            self.inventory()

    def test_unrelated_untracked_files_are_outside_scope(self):
        self.write("unrelated.txt", "not part of the request")
        self.assertEqual(self.inventory()["summary"]["file_count"], len(intake.REQUIRED) + 2)

    def test_empty_required_notice_fails(self):
        self.write("lattices/NOTICE", "\n")
        self.run_git("add", "lattices/NOTICE")
        self.run_git("-c", "user.name=Intake Test", "-c", "user.email=intake@example.invalid", "commit", "-qm", "empty notice")
        self.commit = self.run_git("rev-parse", "HEAD").strip()
        with self.assertRaisesRegex(ValueError, "missing required"):
            self.inventory()

    def test_duplicate_comparison_targets_fail(self):
        self.write("lattices/comparator-machine.json", json.dumps({"theorem_names": ["A", "A"]}))
        self.run_git("add", "lattices/comparator-machine.json")
        self.run_git("-c", "user.name=Intake Test", "-c", "user.email=intake@example.invalid", "commit", "-qm", "duplicate targets")
        self.commit = self.run_git("rev-parse", "HEAD").strip()
        with self.assertRaisesRegex(ValueError, "duplicated comparison"):
            self.inventory()

    def test_scope_paths_are_canonical(self):
        for path in ("lattices/../secret", "other/file.lean", "lattices//x.lean", "lattices\\x.lean", "lattices/a:b.lean"):
            with self.subTest(path=path), self.assertRaises(ValueError):
                intake.safe_source_path(path)
        self.assertEqual(intake.safe_source_path("lattices/proof/QL/X.lean"), "lattices/proof/QL/X.lean")

    def test_unexpected_holes_are_visible_not_silently_accepted(self):
        self.write("lattices/proof/Test.lean", "axiom bad : False\n")
        self.run_git("add", "lattices/proof/Test.lean")
        self.run_git("-c", "user.name=Intake Test", "-c", "user.email=intake@example.invalid", "commit", "-qm", "hole")
        self.commit = self.run_git("rev-parse", "HEAD").strip()
        self.assertEqual(self.inventory()["summary"]["trust_markers_outside_challenge"],
                         [{"path": "lattices/proof/Test.lean", "line": 1, "token": "axiom"}])


if __name__ == "__main__":
    unittest.main()
