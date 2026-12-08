"""Fail-closed preflight controls; never touch the repository or run Lean."""
import importlib.util
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("cdf_focused_replay", HERE / "replay.py")
replay = importlib.util.module_from_spec(spec)
spec.loader.exec_module(replay)


class PreflightTests(unittest.TestCase):
    def test_each_axiom_observation_is_exact(self):
        name = "QuantumBlockEncoding.LatticeCDF.reference_gate_counts"
        valid = "'" + name + "' depends on axioms: [propext, Quot.sound]"
        self.assertEqual(replay.observed_axioms(name, valid), ["Quot.sound", "propext"])
        for invalid in ("", valid + "\n" + valid, valid.replace("propext", "sorryAx"),
                        valid.replace("reference_gate_counts", "ideal_firstColumn")):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                replay.observed_axioms(name, invalid)

    def prepare(self, target):
        for name in (*[n + ".lean" for n in replay.FILES], "statement-seal.json"):
            shutil.copyfile(HERE / name, target / name)

    def test_each_phase_must_exist(self):
        for name in replay.FILES:
            with self.subTest(name=name), tempfile.TemporaryDirectory() as folder:
                temp = Path(folder)
                self.prepare(temp)
                (temp / (name + ".lean")).unlink()
                with patch.object(replay, "HERE", temp), patch.object(replay.subprocess, "run") as run:
                    with self.assertRaises(FileNotFoundError):
                        replay.check(temp)
                    run.assert_not_called()

    def test_changed_contract_is_not_the_seal(self):
        with tempfile.TemporaryDirectory() as folder:
            temp = Path(folder)
            self.prepare(temp)
            with (temp / "Contract.lean").open("ab") as stream:
                stream.write(b"\n-- different subject\n")
            with patch.object(replay, "HERE", temp), self.assertRaisesRegex(ValueError, "stale seal"):
                replay.check(temp)

    def test_unproved_root_rejected_before_launch(self):
        with tempfile.TemporaryDirectory() as folder:
            temp = Path(folder)
            self.prepare(temp)
            with (temp / "IdealColumn.lean").open("ab") as stream:
                stream.write(b"\nexample : False := by sorry\n")
            with patch.object(replay, "HERE", temp), patch.object(replay.subprocess, "run") as run:
                with self.assertRaisesRegex(ValueError, "proof trust marker: IdealColumn"):
                    replay.check(temp)
                run.assert_not_called()


if __name__ == "__main__":
    unittest.main()
