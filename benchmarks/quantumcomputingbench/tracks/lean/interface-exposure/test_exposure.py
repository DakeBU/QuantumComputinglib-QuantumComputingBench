"""Synthetic controls for a fixed-course exposure check. No Lean execution."""
from copy import deepcopy
import unittest

import exposure as e


def notice(line, data, severity="information"):
    return {"pos": {"line": line}, "severity": severity, "data": data}


class ExposureTest(unittest.TestCase):
    def setUp(self):
        self.task = {
            "imports": ["Example.Core"], "universe_parameters": ["u"],
            "nodes": [{"id": "other", "target": "False"}, {"id": "root", "target": "True"}],
            "root_id": "root",
            "interfaces": [{"name": "Example.first", "type": "True"},
                           {"name": "Example.second", "type": "A"}],
        }
        self.key = (1, 0, 1)
        self.reports = {12: ("QcbExposure1_0_1", self.key)}
        self.good = notice(12, "'QcbExposure1_0_1' depends on axioms: [Quot.sound, propext]")

    def test_exact_source_and_replay(self):
        source, proofs, reports = e._source([(1, self.task)])
        self.assertEqual(source.splitlines()[0], "import Example.Core")
        self.assertNotIn("import Lean", source)
        self.assertIn("\nuniverse u\n", source)
        self.assertIn("example : Prop := (True)", source)
        self.assertNotIn("False", source)
        self.assertEqual(len(proofs), 4)
        self.assertFalse(reports)
        clean, attempted, printed = e._source([(1, self.task)], replay={self.key})
        self.assertEqual(list(attempted.values()), [self.key])
        self.assertEqual(list(printed.values()), [("QcbExposure1_0_1", self.key)])
        self.assertIn("  by exact @Example.first\n", clean)
        self.assertNotIn("  by exact Example.first\n", clean)
        self.assertNotIn("  by exact @Example.second\n", clean)
        self.assertIn("#check @Example.second", clean)

    def test_distinct_imports(self):
        other = dict(self.task, imports=["Example.Other"])
        with self.assertRaises(ValueError):
            e._source([(0, self.task), (1, other)])

    def test_only_proof_line_type_failures_are_misses(self):
        proofs = {5: (1, 0, 0), 7: self.key, 9: (1, 1, 0)}
        errors = [notice(5, "Type mismatch\n  T", "error"),
                  notice(9, "typeclass instance problem is stuck\n  C", "error")]
        self.assertEqual(e._find(proofs, 1, errors), {self.key})
        self.assertEqual(e._find(proofs, 0, []), set(proofs.values()))
        for status, diagnostics in [
            (0, errors), (1, []), (1, errors * 2), (1, [notice(7, "timeout", "error")]),
            (1, [notice(4, "Type mismatch\n  T", "error")]),
            (1, [notice(7, "unknown constant", "error")]), (0, [notice(7, "warn", "warning")]),
        ]:
            with self.subTest(status=status, diagnostics=diagnostics), self.assertRaises(ValueError):
                e._find(proofs, status, diagnostics)

    def test_check_clean_axioms(self):
        self.assertEqual(e._check(self.reports, 0, [self.good]),
                         {self.key: ["Quot.sound", "propext"]})
        empty = notice(12, "'QcbExposure1_0_1' does not depend on any axioms")
        self.assertEqual(e._check(self.reports, 0, [empty]), {self.key: []})

    def test_refuse_untrusted_or_incomplete_reports(self):
        for status, messages in [
            (1, [self.good]), (0, []), (0, [self.good, self.good]),
            (0, [notice(12, "'different' does not depend on any axioms")]),
            (0, [notice(12, "'QcbExposure1_0_1' depends on axioms: [Extra]")]),
            (0, [notice(13, self.good["data"])]),
            (0, [self.good, notice(10, "unknown name", "error")]),
        ]:
            with self.subTest(status=status, messages=messages), self.assertRaises(ValueError):
                e._check(self.reports, status, messages)

    def test_no_candidate_no_hit_and_multiple_hits(self):
        tasks = [deepcopy(self.task) for _ in range(5)]
        tasks[0]["interfaces"] = []
        tasks[2]["interfaces"][0]["type"] = "B"
        hits = {(2, 0, 1): [], (3, 0, 0): [], (3, 0, 1): [], (3, 1, 0): [], (4, 0, 0): []}
        summary = e._counts(tasks, hits, range(4))
        self.assertEqual(summary, {
            "tasks": 4, "without_interfaces": 1, "task_interface_pairs": 6, "attempts": 12,
            "plain_hits": 2, "explicit_hits": 2, "both_forms": 1, "direct_pairs": 3,
            "plain_tasks": 1, "explicit_only_tasks": 1, "text_matches": 2, "direct_tasks": 2,
            "direct_without_text_match": 1, "text_without_direct_hit": 1, "listed_but_no_hit": 1,
        })


if __name__ == "__main__":
    unittest.main()
