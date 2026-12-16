"""Fast boundary tests for the corrected-source replay, not a substitute for running Lean."""
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

import check_reviewed_qasm3 as replay


class ReviewedContextTests(unittest.TestCase):
    def test_only_the_one_docstring_edit_is_allowed(self):
        before = b"header " + replay.OLD + b"\ntheorem T := proof"
        after = before.replace(replay.OLD, replay.NEW)
        replay.require_exact_edit(before, after)
        for wrong_before, wrong_after in [(before, before), (before, after + b" "),
                                           (before, after.replace(b"proof", b"other")),
                                           (before + replay.OLD, after + replay.NEW)]:
            with self.assertRaisesRegex(ValueError, "docstring-only"):
                replay.require_exact_edit(wrong_before, wrong_after)

    def test_changed_head_cannot_hide_behind_restored_working_inputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)

            def git(*args):
                return subprocess.check_output(["git", *args], cwd=root)

            git("init", "-q")
            git("config", "user.name", "Fixture")
            git("config", "user.email", "fixture@example.invalid")
            git("config", "core.autocrlf", "false")
            git("config", "commit.gpgSign", "false")
            source = root/"Owner.lean"
            qasm = root/"fixture.qasm"
            source.write_bytes(b"owner\n")
            qasm.write_bytes(b"word\n")
            paths = [source.name, qasm.name]
            git("add", "--", *paths)
            git("commit", "-qm", "pinned")
            pin = git("rev-parse", "HEAD").decode().strip()
            replay.check_git_inputs(root, pin, paths)
            qasm.write_bytes(b"other word\n")
            with self.assertRaisesRegex(ValueError, "working"):
                replay.check_git_inputs(root, pin, paths)
            git("add", "--", qasm.name)
            git("commit", "-qm", "different committed witness")
            qasm.write_bytes(b"word\n")
            self.assertEqual(git("diff", pin, "--", *paths), b"")
            with self.assertRaisesRegex(ValueError, "committed"):
                replay.check_git_inputs(root, pin, paths)

    def test_original_positive_and_negative_witnesses_are_required(self):
        historic = json.loads((replay.HERE/"library-observed.json").read_bytes())
        doc = replay.trace.checked(replay.trace.TRACE.read_bytes())
        _, _, bad = replay.witness_payloads(doc, historic)
        self.assertLessEqual(replay.trace.simulate(bad)["mixed"]["max_complex_amplitude_error"],
                             replay.trace.TOL)
        with self.assertRaisesRegex(ValueError, "empty-parent"):
            replay.witness_payloads(bad, historic)
        for field in ("library_render_sha256", "negative_control"):
            changed = dict(historic)
            changed[field] = ({"binding_sha256": "0"*64} if field == "negative_control" else "0"*64)
            with self.assertRaisesRegex(ValueError, "frozen Lean payload"):
                replay.witness_payloads(doc, changed)


if __name__ == "__main__":
    unittest.main()
