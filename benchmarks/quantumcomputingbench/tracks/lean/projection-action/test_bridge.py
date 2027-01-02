"""Check the dev-only projection without admitting or submitting proofs."""
from copy import deepcopy
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bridge


class DevTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.task, cls.audit = bridge.checked()

    def test_collision_and_course_checks(self):
        self.assertEqual(self.audit["in_memory_merge"], dict(
            proposals=76, distributed_lock_claimed=False, new_cores_admitted=0))
        self.assertEqual(self.audit["proposal_digest"],
                         "3ca4cab85c04cc2c6aa0138f01f73ccf29da2121a03c7ac9abd6ad3dbe722b3b")
        self.assertEqual(bridge.digest(self.task),
                         "b1e2930661f247304ce8f69122272f53b54864162b31712e2e97c380f1b8ad4e")

    def test_target_scope(self):
        self.assertEqual(self.task["universe_parameters"], ["u"])
        self.assertEqual(self.task["split"], "dev")
        self.assertEqual(self.task["interfaces"], [])
        entry, equivalence, root = self.task["nodes"]
        self.assertEqual([x["depends_on"] for x in (entry, equivalence, root)],
                         [[], ["entry"], ["entry", "equivalence"]])
        parts = [n["target"].split("(a : Fin s), ") for n in (entry, equivalence, root)]
        (p, e), (q, f), (r, g) = parts
        self.assertEqual(p, q)
        self.assertEqual(p, r)
        self.assertIn("[NonAssocSemiring α]", p)
        self.assertEqual(g, "(" + e + ") ∧ (" + f + ")")
        self.assertEqual(g.count("cleanBasisActionAmplitude U a i j"), 2)
        self.assertEqual(g.count("signalSystemBlockProjection s d d U a"), 2)

    def test_exact_inputs(self):
        sealed = {
            "root_only": "4a1272672218acd572361bb857c9bae9e6648ceaf5ba6242c49e434804859b4d",
            "proof_dag": "2abd27bc0f2a4ecda7bf91f9e51e32a3cef1485f65a99b67aea90ddc4c7fa2f0",
        }
        for mode, expected in sealed.items():
            out = bridge.project(self.task, mode)
            self.assertEqual(bridge.digest(out), expected)
            self.assertEqual(out["mode"], mode)
            self.assertEqual(out["exposure"], "closed_book")
            self.assertEqual(out["task_hash"], bridge.digest(self.task))
            self.assertTrue(all(n["status"] == "pending" for n in out["observation"]["nodes"]))
            self.assertEqual(len(out["task"]["nodes"]), 3)
            for key in ("interfaces", "source_nodes", "proof", "reference", "proposal_id"):
                self.assertNotIn('"' + key + '"', json.dumps(out))

    def test_no_other_exports(self):
        for split in ("train", "test_public"):
            with self.assertRaises(ValueError):
                bridge.project(dict(self.task, split=split), "root_only")
        with self.assertRaises(ValueError):
            bridge.project(dict(self.task, core_id="other"), "proof_dag")
        with self.assertRaises(ValueError):
            bridge.project(self.task, "reference")

    def test_reject_statement_and_branch_changes_before_compiling(self):
        with TemporaryDirectory() as d, patch.object(bridge.subprocess, "run") as run:
            path = Path(d) / "obligations.json"
            with patch.object(bridge, "HERE", Path(d)):
                original = {k: self.task[k] for k in ("imports", "universe_parameters", "root_id", "nodes")}
                for old, new in (("U a i j", "U a j i"), ("U a i j", "U b i j"),
                                 ("↔", "→"), ("s d : ℕ", "s : ℕ")):
                    bad = deepcopy(original)
                    root = bad["nodes"][-1]
                    self.assertIn(old, root["target"])
                    root["target"] = root["target"].replace(old, new, 1)
                    path.write_text(json.dumps(bad, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
                    with self.assertRaises(ValueError):
                        bridge._statements()
            run.assert_not_called()

    def test_reject_wrong_split_or_item(self):
        row = dict(split="dev", item_digest=bridge.digest({}), contract_hash=self.task["contract_hash"])
        for details, item in [(row, dict(question="other")), (dict(row, split="train"), {}),
                              (dict(row, contract_hash="changed"), {})]:
            with self.assertRaises(ValueError):
                bridge._bind({"focus": {bridge.CORE: details}}, item)


if __name__ == "__main__":
    unittest.main()
