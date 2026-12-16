"""File-level checks. The full replay additionally invokes the Lean kernel."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import check_qasm3 as q


class TestCDFQasm(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = q.trace.checked(q.trace.TRACE.read_bytes())

    def test_checked_downloads_and_discriminators(self):
        result = q.numeric(self.doc, q.PACK)
        self.assertEqual(set(result), {"mixed", "disjoint"})
        for row in result.values():
            self.assertEqual(row["primitive_counts"], {"ry": 7, "cx": 8})
            self.assertLessEqual(row["max_complex_amplitude_error"], q.trace.TOL)
        self.assertGreater(result["disjoint"]["relative_sign_error"], 1)
        self.assertGreater(result["disjoint"]["reversed_wires_error"], .7)

    def test_missing_file_never_passes(self):
        with TemporaryDirectory() as d, self.assertRaises(FileNotFoundError):
            q.numeric(self.doc, Path(d))

    def test_same_counts_wrong_operand_or_angle(self):
        c = q.fixture(self.doc, self.doc["cases"]["mixed"])
        raw = (q.PACK / "mixed.qasm").read_text(encoding="utf-8")
        for wrong in (raw.replace("cx q[2], q[1]", "cx q[1], q[2]", 1),
                      raw.replace("ry(", "ry(0.01 + ", 1)):
            self.assertNotEqual(wrong, raw)
            corrupted = q.qasm3.loads(wrong)
            self.assertEqual(corrupted.count_ops(), c.count_ops())
            with self.assertRaisesRegex(ValueError, "primitive order, operand or numeric angle"):
                q.check_word(corrupted, c)

    def test_extra_global_phase_is_not_quotiented(self):
        c = q.fixture(self.doc, self.doc["cases"]["disjoint"])
        phased = c.copy()
        phased.global_phase = .25
        with self.assertRaisesRegex(ValueError, "global phase"):
            q.check_word(phased, c)


if __name__ == "__main__":
    unittest.main()
