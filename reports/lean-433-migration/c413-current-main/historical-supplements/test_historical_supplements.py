"""Hermetic metadata-projection contracts; never executes Lean or old loaders."""
from copy import deepcopy
import importlib.util
from pathlib import Path
import unittest

SPEC = importlib.util.spec_from_file_location("supplement_export_unit", Path(__file__).with_name("export_historical_supplements.py"))
export = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(export)


class SupplementTests(unittest.TestCase):
    def test_known_role_projection_is_explicit_not_original_digest(self):
        original = {"reviewer_identity": "/root/review_agent", "question": "Exact public mathematics"}
        value = export.project_public(original)
        self.assertNotEqual(value["original_payload_digest"], value["projection_payload_digest"])
        self.assertEqual(value["payload"]["question"], original["question"])
        self.assertEqual(value["transforms"][0]["pointer"], "/reviewer_identity")
        self.assertNotIn("/root/review_agent", str(value))
        self.assertFalse(value["current_runtime_admitted"])
        export.validate_projection(original, value)

    def test_unknown_absolute_or_secret_fields_fail_closed(self):
        for value in ({"unknown": "/root/review_agent"}, {"path": "Z:/private/example"},
                      {"path": "\\\\server\\share\\example"}, {"path": "/home/private/example"},
                      {"message": "Trace: C:\\private\\example"}, {"api_key": "synthetic"},
                      {"private_bank": {}}, {"private_questions": []}, {"C:/private/key": "value"},
                      {"private_files_sha256": {"neutral.json": "NOT A HASH"}},
                      {"Secret": "synthetic"}, {"private_qualification": {}}, {"path": "/etc/passwd"}):
            with self.subTest(shape=list(value)), self.assertRaises(ValueError):
                export.project_public(value)

    def test_private_assessment_questions_fail_even_without_absolute_paths(self):
        for key in export.ASSESSMENT_CONTENT_KEYS:
            with self.subTest(field=key), self.assertRaisesRegex(ValueError, "assessment content"):
                export.project_public({"public_metadata": {key: "DO NOT PUBLISH"}}, assessment=True)
        value = {"seal": {"probe_count": 18, "private_files_sha256": {"cohort.json": "a" * 64}},
                 "model_performance_measured": False}
        self.assertEqual(export.project_public(value, assessment=True)["payload"], value)

    def test_projection_mutation_or_old_claim_relabel_is_refused(self):
        original = {"source_commit": export.HEAD, "runtime_revision": "historical", "passed": True}
        projected = export.project_public(original)
        self.assertEqual(projected["payload"], original)
        for mutate in (lambda p: p["payload"].update(source_commit="current"),
                       lambda p: p.update(current_runtime_admitted=True),
                       lambda p: p.update(original_payload_digest=p["projection_payload_digest"] + "0")):
            changed = deepcopy(projected); mutate(changed)
            with self.assertRaisesRegex(ValueError, "identity mismatch"):
                export.validate_projection(original, changed)

    def test_json_pointer_and_role_equality_preserved(self):
        original = {"a/b~": [{"reviewer": "/root/same"}, {"reviewer": "/root/same"}, {"reviewer": "/root/different"}]}
        result = export.project_public(original)
        self.assertEqual(result["transforms"][0]["pointer"], "/a~1b~0/0/reviewer")
        rows = result["payload"]["a/b~"]
        self.assertEqual(rows[0], rows[1]); self.assertNotEqual(rows[1], rows[2])

    def test_no_unknown_absent_component_or_training_split(self):
        with self.assertRaisesRegex(ValueError, "unknown supplementary"):
            export.validate_export_contract("invented", {})
        with self.assertRaisesRegex(ValueError, "absent"):
            export.validate_export_contract("v7-companion", None)
        for split in ("dev", "test_public"):
            with self.assertRaisesRegex(ValueError, "leaked"):
                export.validate_export_contract("baseline-training", {"package": {"split": "train",
                    "nl_and_semantic_examples": [{"split": split}], "lean_examples": []}})

    def test_no_compiler_shell_network_or_mutating_git_command(self):
        for argv in (["lake", "build"], ["python", "model.py"], "git status", ["cmd", "/c", "git status"],
                     ["git", "fetch"], ["git", "-C", "synthetic-root", "checkout", "HEAD"],
                     ["git", "reset", "--hard"], ["git", "merge-base"]):
            with self.subTest(command=argv[0]), self.assertRaises(ValueError):
                export.validate_git_read(argv)
        for argv in (["git", "status", "--porcelain"], ["git", "show", "commit:path"],
                     ["git", "-C", "synthetic-root", "merge-base", "--is-ancestor", "old", "HEAD"]):
            export.validate_git_read(argv)

    def test_tex_domains_and_matrix_row_breaks_are_not_filesystem_paths(self):
        # Actual classes of false positives seen in the unchanged workbook;
        # neither mathematics nor its content identity may be silently edited.
        for value in ({"question": r"Let V:\mathbb{C}^n\to\mathbb{C}^n."},
                      {"question": r"Let V:\mathbb C^N\to\mathbb C^N."},
                      {"claim": r"Sum over C:\,|C|\mid n."},
                      {"content": r"Reference solution:\nR=U_e O U_f implies the answer."},
                      {"tex": r"\begin{pmatrix}a&b\\b&c\end{pmatrix}"}):
            projected = export.project_public(value)
            self.assertEqual(projected["payload"], value)
            self.assertEqual(projected["original_payload_digest"], projected["projection_payload_digest"])
        for value in ({"path": r"C:\mathbb{C}"}, {"question": r"Use C:\Users\synthetic\private"},
                      {"tex": r"C:/synthetic/private"}, {"question": r"\\server\share\private"}):
            with self.assertRaises(ValueError):
                export.project_public(value)


if __name__ == "__main__":
    unittest.main()
