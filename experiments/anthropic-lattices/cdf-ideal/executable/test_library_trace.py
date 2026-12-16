"""Fast anti-substitution tests; run check_library_trace.py for the real kernel controls."""
import unittest

import check_library_trace as lib
import replay_trace as old


class LibraryBindingTests(unittest.TestCase):
    def test_binding_changes_only_import(self):
        original = old.render(old.checked(old.TRACE.read_bytes()))
        result = lib.substitute(original).decode()
        self.assertEqual(result.splitlines(keepends=True)[1:], original.splitlines(keepends=True)[1:])
        self.assertEqual(result.splitlines()[0], "import QuantumBlockEncoding.LatticeCDF")
        for other in ("import Other\n", original + "import Contract\n"):
            with self.assertRaises(ValueError):
                lib.substitute(other)

    def test_each_named_observation_required(self):
        a, b = lib.FIXTURES
        ok = f"'{a}' depends on axioms: [propext]\n'{b}' does not depend on any axioms"
        self.assertEqual(lib.audit_axioms(ok, (a, b))[b], [])
        for bad in (ok.replace(a, "Other"), ok.replace(b, a), ok.replace("propext", "sorryAx")):
            with self.assertRaises(ValueError):
                lib.audit_axioms(bad, (a, b))

    def test_setup_or_wrong_leaf_failure_is_not_accepted(self):
        src = lib.substitute(old.render(old.checked(old.TRACE.read_bytes())))
        target_line = src.decode().splitlines().index("private theorem leaf3 : raw3 = a3 := by") + 1
        good = f"Mutated.lean:{target_line}:1: error: unsolved goals\n⊢ False"
        self.assertEqual(lib.audit_negative(1, good, src)["theorem"], "Fixture_mixed.leaf3")
        for code, text in [(0, good), (1, "could not find library"), (1, good.replace("False", "True")),
                           (1, good.replace(f":{target_line}:", ":1:")), (1, good + "\n" + good)]:
            with self.assertRaises(ValueError):
                lib.audit_negative(code, text, src)


if __name__ == "__main__":
    unittest.main()
