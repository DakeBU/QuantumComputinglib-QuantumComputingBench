"""Quick parser/statevector controls, plus optional negative Lean integration test."""
import argparse
import copy
import json
from pathlib import Path
import re
import tempfile
import unittest

import replay_trace as t


class TraceTests(unittest.TestCase):
    def setUp(self):
        self.doc = t.checked(t.TRACE.read_bytes())

    def test_inspects_amplitudes_and_wire_placement(self):
        info = t.simulate(self.doc)["disjoint"]
        self.assertEqual(info["target_support"], [1, 6])
        self.assertEqual(info["unplaced_support"], [3, 4])
        self.assertGreater(info["wrong_phase_max_error"], 1)

    def test_fails_on_future_angle_and_noninteger_wire(self):
        for where, index, value in [("angle_nodes_after_seven_leaves", 1, 8),
                                    ("chronological_gates", 1, False)]:
            with self.subTest(where=where):
                doc = copy.deepcopy(self.doc)
                doc[where][0][index] = value
                with self.assertRaises(ValueError):
                    t.checked(json.dumps(doc))

    def test_amplitude_rejects_swapped_gate_operand_order(self):
        # In this particular fixture the first CX is 2 -> 1, not 1 -> 2.
        self.doc["chronological_gates"][2] = ["cx", 1, 2]
        with self.assertRaisesRegex(ValueError, "phase-sensitive first-column mismatch"):
            t.simulate(self.doc)

    def test_unreachable_angle_is_invisible_to_the_column(self):
        self.doc["cases"]["mixed"]["right_fractions"][3] = [1, 2]
        self.assertLessEqual(t.simulate(self.doc)["mixed"]["max_complex_amplitude_error"], t.TOL)


def negative_binding(provider):
    doc = t.checked(t.TRACE.read_bytes())
    doc["cases"]["mixed"]["right_fractions"][3] = [1, 2]
    # Deliberately invisible to the column, but changes actual gate operands.
    t.simulate(doc)
    lines = t.render(doc).splitlines()
    start = next(i for i, s in enumerate(lines, 1) if s.startswith("private theorem leaf3 "))
    end = next(i for i, s in enumerate(lines, 1) if i > start and s.startswith("private noncomputable def a4 "))
    with tempfile.TemporaryDirectory() as tmp:
        bad = Path(tmp) / "bad.json"
        bad.write_text(json.dumps(doc), encoding="utf-8")
        try:
            t.check(provider, bad)
        except RuntimeError as e:
            errors = re.findall(r"GateBinding\.lean:(\d+):\d+: error: ([^\n]*)", str(e))
            if not any(start <= int(n) < end and "unsolved goals" in message for n, message in errors):
                raise
        else:
            raise AssertionError("Lean accepted a mutated angle at a zero-weight parent")
    print("PASS: a column-invisible change from zero to one-half fails the exact Lean leaf binding")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--provider", type=Path, help="also compile a deliberate invalid trace to test rejection")
    args = p.parse_args()
    result = unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromTestCase(TraceTests))
    if not result.wasSuccessful():
        raise SystemExit(1)
    if args.provider:
        negative_binding(args.provider.resolve())
