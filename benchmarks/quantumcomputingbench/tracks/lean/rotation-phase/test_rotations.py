"""Public questions and proof goals have distinct exposure boundaries."""
from copy import deepcopy
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rotations as r


TASKS = {
    "LA015": "c8216b96654b4c4b11b8185c8e233979e9f895a7df3bcfa5e6ddd360f6df094f",
    "LA016": "b1307e4213e1315478b6bf9058d35b28d8711f2c85585572c6a934bfc13f2827"
}
PROPOSALS = {
    "LA015": "b0b866a71fabe024f7a67de348ba4abaa6159d3b3456b1c7ab231161bb64c7b2",
    "LA016": "576ef6b0d4de0986d92c483dbcbb2738a2de540c00bf0f667757a89bd9ff5271"
}
INPUTS = {
    "LA015": {
        "proof_dag": "5091dd6fb08f853982d77faed7ebd673cc12faa73511cc99f2f6f9956c31f26b",
        "question": "81c908e01bb06ec93458ac0208d3503cf6d373eb3d0269c1221c5728eca703af",
        "root_only": "f20231999bf0c4e537c28d85e6fb42abe806aa3393a08ba3a8526499a21990ed"
    },
    "LA016": {
        "proof_dag": "d95238eeb6469741be39d9d80f7a589f0b00631b074cc691065c8ff2cdf40621",
        "question": "97ca51a8d4b2d4cc6a6a514e073014944814d950db9536a0c5eaca31e3ad375c",
        "root_only": "424aedbb986de954dc86468dccc7f4c0e7ab14e5f92a1d4cbbd6833f59d4d9f8"
    }
}


class RotationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tasks, cls.audit = r.checked()

    def test_split_and_identity(self):
        self.assertEqual(self.audit["in_memory_merge"], dict(
            proposals=78, distributed_lock_claimed=False, new_cores_admitted=0))
        self.assertEqual(self.audit["split_group"], r.GROUP)
        self.assertEqual({k: r.digest(t) for k, t in self.tasks.items()}, TASKS)
        self.assertEqual(self.audit["proposal_digests"], PROPOSALS)
        for k, t in self.tasks.items():
            self.assertEqual(t["core_id"], "qcb-core-la-" + k[2:])
            self.assertEqual(t["split"], "test_public")
            self.assertEqual(t["interfaces"], [])

    def test_question_fields_only(self):
        for name, task in self.tasks.items():
            prompt = r.project(task, "question")
            self.assertEqual(set(prompt), {"question", "assumptions", "conventions"})
            self.assertEqual(r.digest(prompt), INPUTS[name]["question"])
            self.assertNotIn("QuantumBlockEncoding", json.dumps(prompt))
            self.assertNotIn("toEuclideanCLM", json.dumps(prompt))

    def test_session_boundary(self):
        for name, task in self.tasks.items():
            for mode in ("root_only", "proof_dag"):
                packet = r.project(task, mode)
                self.assertEqual(r.digest(packet), INPUTS[name][mode])
                self.assertEqual(packet["exposure"], "closed_book")
                self.assertEqual(packet["mode"], mode)
                self.assertEqual(packet["task_hash"], r.digest(task))
                self.assertTrue(all(n["status"] == "pending" for n in packet["observation"]["nodes"]))
                for key in ("source_nodes", "proof", "reference", "interfaces", "proposal_id"):
                    self.assertNotIn('"' + key + '"', json.dumps(packet))

    def test_root_contains_every_obligation(self):
        for name, ids in [("LA015", ["distance", "bound", "spectators"]),
                          ("LA016", ["phase", "distance", "isolated", "control"])]:
            *nodes, root = self.tasks[name]["nodes"]
            self.assertEqual([n["id"] for n in nodes], ids)
            self.assertEqual(root["depends_on"], ids)
            self.assertEqual(root["target"], " ∧ ".join("(" + n["target"] + ")" for n in nodes))
            self.assertIn("Matrix.toEuclideanCLM", root["target"])
            self.assertNotIn(":=", root["target"])

    def test_refuse_other_exports_and_misassigned_tasks(self):
        for t in self.tasks.values():
            for mode in ("reference", "train", "both"):
                with self.assertRaises(ValueError):
                    r.project(t, mode)
            for other in (dict(t, split="dev"), dict(t, core_id="other")):
                with self.assertRaises(ValueError):
                    r.project(other, "question")

    def test_drift_rejected_before_elaboration(self):
        for name in self.tasks:
            spec = deepcopy(r._spec(name))
            spec["nodes"][-1]["depends_on"].pop()
            with TemporaryDirectory() as d, patch.object(r, "HERE", Path(d)):
                (Path(d) / (name + ".json")).write_text(
                    json.dumps(spec, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
                with self.assertRaises(ValueError):
                    r._spec(name)
        with self.assertRaises(ValueError):
            r._spec("../LA015")


if __name__ == "__main__":
    unittest.main()
