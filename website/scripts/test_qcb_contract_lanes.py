"""Contract-runner parser tests; no fabricated execution receipts."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from website.scripts import qcb_contract_lanes as lanes


class ContractLaneTests(unittest.TestCase):
    def test_fixed_workflow_parser_keeps_all_inline_and_block_commands(self):
        source = '''jobs:
  contracts:
    steps:
      - run: python -m unittest discover -s tests -v
      - name: Example
        run: |
          python scripts/a.py audit
          python scripts/b.py export --output "${{ runner.temp }}/b.json"
        env:
          PYTHONUTF8: '1'
'''
        result = lanes.workflow_commands(source)
        self.assertEqual(len(result), 3)
        self.assertEqual(result[1], "python scripts/a.py audit")
        self.assertIn("${{ runner.temp }}", result[2])

    def test_unknown_shell_command_is_not_silently_lost(self):
        source = '  - run: python -m unittest discover\n  - run: echo skipped\n'
        with self.assertRaises(ValueError):
            lanes.workflow_commands(source)

    def test_missing_discovery_fails(self):
        with self.assertRaises(ValueError):
            lanes.workflow_commands('  - run: python scripts/a.py audit\n')

    def test_only_exact_known_dependency_install_excluded(self):
        source = ('  - run: python -m unittest discover\n'
                  '  - run: python -m pip install -r ' + lanes.BENCH + 'requirements.txt\n')
        self.assertEqual(lanes.workflow_commands(source), ["python -m unittest discover"])

    def test_current_cli_only_cannot_omit_current_unit_tests(self):
        with self.assertRaises(ValueError):
            lanes.planned_commands(Path("."), "current", Path("output"), cli_only=True)

    def test_historical_wrong_revision_refused_before_planning(self):
        with patch.object(lanes, "git", return_value=b"0" * 40):
            with self.assertRaises(ValueError):
                lanes.planned_commands(Path("."), "historical", Path("output"))

    def test_inventory_detects_changed_already_dirty_and_new_file_bytes(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            (root / "tracked.py").write_text("dirty one", encoding="utf-8")
            (root / "new.py").write_text("new one", encoding="utf-8")
            def names(_, *args):
                return b"new.py\0" if "--others" in args else b"tracked.py\0"
            with patch.object(lanes, "git", side_effect=names):
                before = lanes.source_inventory(root)
                (root / "tracked.py").write_text("dirty two", encoding="utf-8")
                self.assertNotEqual(lanes.source_inventory(root), before)
                (root / "tracked.py").write_text("dirty one", encoding="utf-8")
                (root / "new.py").write_text("new two", encoding="utf-8")
                self.assertNotEqual(lanes.source_inventory(root), before)

    def test_output_inside_source_refused_before_execution(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            with self.assertRaisesRegex(ValueError, "outside the source"):
                lanes.run(root, "current", root / "new-output")

    def test_git_ref_and_index_changes_have_separate_bindings(self):
        state = {"head": b"a" * 40, "index": b"stage-one", "status": b"dirty"}
        def observe(_, *args):
            return state["head" if args[0] == "rev-parse" else "index" if args[0] == "ls-files" else "status"]
        with patch.object(lanes, "git", side_effect=observe):
            before = lanes.git_state(Path("."))
            state["head"] = b"b" * 40
            self.assertNotEqual(lanes.git_state(Path(".")), before)
            state["head"] = b"a" * 40
            state["index"] = b"stage-two"
            self.assertNotEqual(lanes.git_state(Path(".")), before)


if __name__ == "__main__":
    unittest.main()
