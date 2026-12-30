"""Offline tests with disposable bundles and a single fictional prompt."""

import contextlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from student_guard import GuardError, prepare, verify


PRIVATE_NAME = "private-fixture-name"
PRIVATE_TEXT = "private-fixture-content"


def make_bundle(path):
    registry = {
        "registry_hash": "1" * 64,
        "source_commit": "2" * 40,
        "runtime_sources": {},
        "source_identities": {},
        "tasks": [{
            "task_id": "fictional-postcard",
            "task_hash": "3" * 64,
            "split": "dev",
            "track": "nonlean",
            "input": {"prompt": "Describe an imaginary postcard."},
        }],
    }
    return prepare(registry, path, split="dev", track="nonlean")


def snapshot(root):
    """Include directory additions and rewrites, ignoring normal read timestamps."""
    result = {}
    for path in [root, *root.rglob("*")]:
        stat = path.lstat()
        result[path.relative_to(root)] = (
            stat.st_mode, stat.st_ino, stat.st_size, stat.st_mtime_ns,
        )
    return result


class StudentGuardTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.path = self.base / PRIVATE_NAME
        self.receipt = make_bundle(self.path)
        self.output = self.path / "run" / "output"
        self.workspace = self.path / "environment" / "workspace"

    def failure_message(self, fn, *args):
        log = io.StringIO()
        with contextlib.redirect_stdout(log), contextlib.redirect_stderr(log):
            with self.assertRaises(GuardError) as error:
                fn(*args)
        self.assertEqual(log.getvalue(), "")
        message = str(error.exception)
        self.assertTrue(message.strip())
        for private in (str(self.base), PRIVATE_NAME, PRIVATE_TEXT, self.receipt):
            self.assertNotIn(private, message)
        return message

    def assert_rejected(self, fn=verify, *args):
        expected = self.failure_message(verify, self.base / "missing", "0" * 64)
        actual = self.failure_message(fn, *(args or (self.path, self.receipt)))
        self.assertEqual(actual, expected)

    def test_clean_repeatable_verification_without_writes(self):
        self.assertRegex(self.receipt, r"\A[0-9a-f]{64}\Z")
        before = snapshot(self.base)
        for _ in range(2):
            self.assertIsNone(verify(self.path, self.receipt))
        self.assertEqual(snapshot(self.base), before)

    def test_stale_receipt_from_another_run(self):
        other = make_bundle(self.base / "another")
        self.assertNotEqual(other, self.receipt)
        self.assert_rejected(verify, self.path, other)

    def test_reused_destinations_are_untouched(self):
        empty = self.base / "empty"
        empty.mkdir()
        before = snapshot(self.base)
        for destination in (empty, self.path):
            with self.subTest(destination=destination.name):
                self.assert_rejected(make_bundle, destination)
        self.assertEqual(snapshot(self.base), before)

    def test_changed_launcher(self):
        with (self.path / "run-student.sh").open("a", encoding="utf-8") as script:
            script.write("# " + PRIVATE_TEXT + "\n")
        self.assert_rejected()

    def test_changed_build_inputs_and_profile(self):
        for name in ("environment/Dockerfile", "environment/workspace/instruction.md", "task.json"):
            with self.subTest(name=name):
                path = self.path / name
                original = path.read_bytes()
                path.write_bytes(original + b"\n")
                self.assert_rejected()
                path.write_bytes(original)

    def test_additions_to_build_context(self):
        for directory in (self.workspace, self.workspace.parent):
            with self.subTest(directory=directory.name):
                residue = directory / PRIVATE_NAME
                residue.write_text(PRIVATE_TEXT, encoding="utf-8")
                self.assert_rejected()
                residue.unlink()

    def test_output_residue_is_rejected_and_preserved(self):
        for name in (".hidden", "responses.jsonl", "trusted-control.json"):
            with self.subTest(name=name):
                residue = self.output / name
                residue.write_text(json.dumps({"synthetic": PRIVATE_TEXT}), encoding="utf-8")
                before = snapshot(self.base)
                self.assert_rejected()
                self.assertEqual(snapshot(self.base), before)
                residue.unlink()

    def test_empty_directory_in_output(self):
        (self.output / PRIVATE_NAME).mkdir()
        self.assert_rejected()

    def test_changed_prompt(self):
        tasks = self.workspace / "tasks.jsonl"
        record = json.loads(tasks.read_text(encoding="utf-8"))
        record["input"]["prompt"] = PRIVATE_TEXT
        tasks.write_text(json.dumps(record, sort_keys=True) + "\n", encoding="utf-8")
        self.assert_rejected()
        (self.path / "run" / "input" / tasks.name).write_bytes(tasks.read_bytes())
        self.assert_rejected()

    def test_changed_templates_even_if_they_match(self):
        output_template, = self.output.iterdir()
        workspace_template = self.workspace / output_template.name
        original = output_template.read_bytes()
        self.assertEqual(workspace_template.read_bytes(), original)
        row = json.loads(original)
        row["status"] = "abstained"
        for copies in ((output_template,), (workspace_template,),
                       (output_template, workspace_template)):
            with self.subTest(copies=copies):
                for path in copies:
                    path.write_text(json.dumps(row, sort_keys=True) + "\n", encoding="utf-8")
                self.assert_rejected()
                for path in copies:
                    path.write_bytes(original)

    def test_renaming_both_templates_without_changing_bytes(self):
        template, = self.output.iterdir()
        for directory in (self.output, self.workspace):
            (directory / template.name).rename(directory / PRIVATE_NAME)
        self.assert_rejected()

    def test_changed_manifest_budget(self):
        manifest = self.path / "run" / "manifest.json"
        obj = json.loads(manifest.read_text(encoding="utf-8"))
        obj["budget"]["max_model_calls"] = 1
        manifest.write_text(json.dumps(obj, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        self.assert_rejected()

    def test_symlink_to_identical_file(self):
        template, = self.output.iterdir()
        original = template.rename(self.base / "same-content")
        template.symlink_to(original)
        self.assert_rejected()

    def test_symlink_to_output_directory(self):
        original = self.output.rename(self.base / "same-directory")
        self.output.symlink_to(original, target_is_directory=True)
        self.assert_rejected()

    def test_hard_link_outside_bundle(self):
        template, = self.output.iterdir()
        os.link(template, self.base / "alias")
        self.assert_rejected()

    def test_symlink_to_bundle(self):
        alias = self.base / "alias"
        alias.symlink_to(self.path, target_is_directory=True)
        self.assert_rejected(verify, alias, self.receipt)

    def test_oversized_template(self):
        template, = self.output.iterdir()
        with template.open("wb") as file:
            file.truncate(32_000_001)
        self.assert_rejected()

    def test_cli_status(self):
        script = Path(__file__).with_name("student_guard.py")
        args = [sys.executable, "-IB", script, "verify", self.path, self.receipt]
        passed = subprocess.run(args, capture_output=True, text=True)
        self.assertEqual((passed.returncode, passed.stdout, passed.stderr),
                         (0, "STUDENT_WORKSPACE_UNCHANGED\n", ""))
        (self.output / PRIVATE_NAME).write_text(PRIVATE_TEXT, encoding="utf-8")
        refused = subprocess.run(args, capture_output=True, text=True)
        self.assertEqual((refused.returncode, refused.stdout, refused.stderr),
                         (1, "", "STUDENT_WORKSPACE_REFUSED\n"))

    def test_independent_grader_and_solution_changes(self):
        for directory in ("grader", "solution"):
            (self.path / directory / "operator-note").write_text(PRIVATE_TEXT, encoding="utf-8")
        self.assertIsNone(verify(self.path, self.receipt))


if __name__ == "__main__":
    unittest.main()
