"""Static replay parser regressions; these do not run Lean."""
import importlib.util
from pathlib import Path
import unittest

SPEC = importlib.util.spec_from_file_location("rotation_tree_replay", Path(__file__).with_name("replay.py"))
replay = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(replay)


def observations(axioms):
    return "\n".join(f"'QuantumBlockEncoding.LatticeRotationTree.{name}' depends on axioms: [{axioms}]"
                     for name in replay.PUBLIC_THEOREMS)


class ReplayTests(unittest.TestCase):
    def test_shared_package_observation_preserves_module_but_not_host_location(self):
        # Fictional roots, independent of OS and of the machine running tests.
        base = r"X:\fixture\provider"
        physical = r"Y:\fixture\cache\packages"
        paths = [(base, "<dependency-checkout>"), (physical, "<dependency-checkout>/.lake/packages")]
        for spelling in (physical, physical.replace("\\", "/")):
            actual = replay.public_text(spelling + "/mathlib/Bounds.olean", paths)
            self.assertEqual(actual, "<dependency-checkout>/.lake/packages/mathlib/Bounds.olean")
        self.assertEqual(replay.public_text(base + "/Local.olean", paths), "<dependency-checkout>/Local.olean")

    def test_plain_ordinary_axioms(self):
        self.assertEqual(len(replay.check_axioms(observations("propext, Classical.choice, Quot.sound"))), 3)

    def test_specific_package_precedes_broader_directory(self):
        roots = [("fixture", "<repository>"), ("fixture/cache/mathlib", "<pkg>/mathlib")]
        self.assertEqual(replay.public_text("fixture/cache/mathlib/Mathlib/X.olean", roots),
                         "<pkg>/mathlib/Mathlib/X.olean")

    def test_actual_universe_annotated_format(self):
        result = replay.check_axioms(observations("propext,\n Classical.choice.{u},\n Quot.sound.{u}"))
        self.assertTrue(all(set(a) == replay.ALLOWED_AXIOMS for a in result.values()))

    def test_missing_observation_rejects(self):
        with self.assertRaisesRegex(ValueError, "missing"):
            replay.check_axioms("")

    def test_duplicate_observation_rejects(self):
        raw = observations("propext")
        with self.assertRaisesRegex(ValueError, "duplicated"):
            replay.check_axioms(raw + "\n" + raw)

    def test_extra_axiom_rejects(self):
        for extra in ("sorryAx", "bad.{u}", "Classical.choiceFake"):
            with self.subTest(extra=extra), self.assertRaisesRegex(ValueError, "unauthorized"):
                replay.check_axioms(observations("propext," + extra))


if __name__ == "__main__":
    unittest.main()
