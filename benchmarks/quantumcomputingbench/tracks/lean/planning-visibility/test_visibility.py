"""Synthetic visibility controls and a count-only check of the public v7 course."""
from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import visibility
from qcb_core import digest
from qcb_proof_session import TASK_SCHEMA, UNIVERSE_TASK_SCHEMA


def example():
    # Deliberately out of order. Two leaves have identical text but distinct IDs.
    return {
        "schema_version": UNIVERSE_TASK_SCHEMA, "universe_parameters": ["u", "v"],
        "core_id": "synthetic_core", "contract_hash": "synthetic_contract",
        "family": "synthetic_family", "split": "dev", "snapshot_id": "synthetic_snapshot",
        "library_revision": "synthetic_revision", "alignment_status": "synthetic_alignment",
        "imports": ["Mathlib", "Fixture.Basis"], "question": "Establish both equalities.",
        "assumptions": ["Work in ℕ."], "conventions": ["Use ordinary equality."],
        "root_id": "hiddenGoal",
        "nodes": [
            {"id": "hiddenLeft", "target": "1 = 1", "depends_on": ["hiddenBase", "hiddenExtra"]},
            {"id": "hiddenGoal", "target": "1 = 1 ∧ 2 = 2", "depends_on": ["hiddenLeft", "hiddenRight"]},
            {"id": "hiddenBase", "target": "0 = 0", "depends_on": []},
            {"id": "hiddenRight", "target": "2 = 2", "depends_on": ["hiddenBase"]},
            {"id": "hiddenExtra", "target": "0 = 0", "depends_on": []},
        ],
        "interfaces": [{"name": "Hidden.lookup", "type": "7 = 7", "module": "Hidden.Module",
                        "source_node_id": "synthetic_source"}],
    }


class VisibilityTests(unittest.TestCase):
    def test_matched_prompts_and_operator_boundary(self):
        task = example()
        result = visibility.project(task, seed=42)
        self.assertEqual(set(result), {"operator", "prompts"})
        operator, prompts = result["operator"], result["prompts"]
        for key in ("core_id", "contract_hash", "family", "split", "snapshot_id", "library_revision"):
            self.assertEqual(operator[key], task[key])
        self.assertEqual(operator["seed"], 42)
        self.assertEqual(operator["task_hash"], digest(task))
        self.assertIsNone(operator["skip"])
        self.assertIs(operator["exact_root_interface_text_match"], False)
        self.assertEqual(visibility.ARMS, ("question", "flat", "structured"))
        self.assertEqual(set(prompts), set(visibility.ARMS))
        question, flat, structured = (prompts[name] for name in visibility.ARMS)
        context = {key: task[key] for key in
                   ("question", "assumptions", "conventions", "imports", "universe_parameters")}
        self.assertTrue(question["instruction"].strip())
        expected = dict(context, instruction=question["instruction"], target="1 = 1 ∧ 2 = 2")
        self.assertEqual(question, expected)
        self.assertEqual(flat, dict(question, cards=flat["cards"]))
        self.assertEqual(structured, dict(flat, edges=structured["edges"]))
        serialized = json.dumps(prompts, ensure_ascii=False)
        for token in ("synthetic_", "hidden", "Hidden.", "7 = 7", '"dev"', operator["task_hash"]):
            self.assertNotIn(token, serialized)

    def test_all_cards_and_complete_direct_tails(self):
        task = example()
        result = visibility.project(task)
        aliases = result["operator"]["aliases"]
        self.assertEqual(aliases["target"], task["root_id"])
        self.assertCountEqual(aliases.values(), [n["id"] for n in task["nodes"]])
        structured = result["prompts"]["structured"]
        cards = structured["cards"]
        self.assertEqual([c["id"] for c in cards], ["C01", "C02", "C03", "C04"])
        for card in cards:
            self.assertEqual(set(card), {"id", "statement"})
        self.assertCountEqual(
            [(aliases[c["id"]], c["statement"]) for c in cards],
            [(n["id"], n["target"]) for n in task["nodes"] if n["id"] != task["root_id"]])
        decoded = Counter()
        for edge in structured["edges"]:
            self.assertEqual(set(edge), {"head", "requires"})
            self.assertIsInstance(edge["requires"], list)
            decoded[aliases[edge["head"]], tuple(sorted(aliases[a] for a in edge["requires"]))] += 1
        expected = Counter((n["id"], tuple(sorted(n["depends_on"]))) for n in task["nodes"] if n["depends_on"])
        self.assertEqual(decoded, expected)

    def test_arms_and_source_are_independent(self):
        task = example()
        original = deepcopy(task)
        result = visibility.project(task)
        self.assertEqual(task, original)
        prompts = result["prompts"]
        before = deepcopy(prompts)
        for key in ("assumptions", "conventions", "universe_parameters", "imports"):
            prompts["flat"][key].clear()
        prompts["flat"]["cards"][0]["statement"] = "changed"
        for arm in ("question", "structured"):
            self.assertEqual(prompts[arm], before[arm])
        self.assertEqual(task, original)

    def test_seed_repeatability_and_order_control(self):
        task = example()
        baseline = visibility.project(task)
        self.assertEqual(baseline, visibility.project(task, seed=0))
        self.assertEqual(visibility.project(task, seed=2**32 - 1)["operator"]["seed"], 2**32 - 1)
        permutations = set()
        for seed in range(8):
            prompts = visibility.project(task, seed=seed)["prompts"]
            self.assertEqual(prompts["question"], baseline["prompts"]["question"])
            self.assertEqual(prompts["flat"]["cards"], prompts["structured"]["cards"])
            permutations.add(tuple(c["statement"] for c in prompts["flat"]["cards"]))
        self.assertGreater(len(permutations), 1)
        task["nodes"].reverse()
        for node in task["nodes"]:
            node["depends_on"].reverse()
        self.assertEqual(visibility.project(task)["prompts"], baseline["prompts"])
        for invalid in (True, -1, 2**32, 1.0, "1", None):
            with self.subTest(seed=invalid), self.assertRaises(ValueError):
                visibility.project(task, seed=invalid)

    def test_interface_shortcut_flag_is_operator_only(self):
        task = example()
        previous = visibility.project(task)
        task["interfaces"][0]["type"] = task["nodes"][1]["target"]
        match = visibility.project(task)
        self.assertIs(match["operator"]["exact_root_interface_text_match"], True)
        self.assertNotEqual(match["operator"]["task_hash"], previous["operator"]["task_hash"])
        self.assertEqual(match["prompts"], previous["prompts"])

    def test_v1_and_singleton(self):
        task = example()
        task["schema_version"] = TASK_SCHEMA
        del task["universe_parameters"]
        for prompt in visibility.project(task)["prompts"].values():
            self.assertEqual(prompt["universe_parameters"], [])
        task["nodes"] = [dict(task["nodes"][1], depends_on=[])]
        result = visibility.project(task)
        self.assertEqual(result["operator"]["skip"], "no_contrast")
        self.assertEqual(result["prompts"], {})

    def test_reject_malformed_graphs_and_out_of_scope_fields(self):
        cases = {
            "cycle": lambda t: t["nodes"][2].update(depends_on=["hiddenGoal"]),
            "self": lambda t: t["nodes"][2].update(depends_on=["hiddenBase"]),
            "unknown": lambda t: t["nodes"][2].update(depends_on=["absent"]),
            "duplicate tail": lambda t: t["nodes"][0]["depends_on"].append("hiddenBase"),
            "duplicate id": lambda t: t["nodes"].append(deepcopy(t["nodes"][0])),
            "disconnected": lambda t: t["nodes"][0].update(depends_on=["hiddenBase"]),
            "missing root": lambda t: t.update(root_id="absent"),
            "empty graph": lambda t: t.update(nodes=[]),
            "unknown split": lambda t: t.update(split="unadmitted"),
            "unexpected field": lambda t: t.update(answer="forbidden"),
            "node field": lambda t: t["nodes"][2].update(solution="forbidden"),
            "interface field": lambda t: t["interfaces"][0].update(proof="forbidden"),
            "invalid context": lambda t: t.update(universe_parameters=["u", "u"]),
            "import injection": lambda t: t["imports"].append("A\nimport B"),
            "invalid target": lambda t: t["nodes"][1].update(target="True\n#check True"),
        }
        for label, mutate in cases.items():
            with self.subTest(label=label):
                task = example()
                mutate(task)
                with self.assertRaises(ValueError):
                    visibility.project(task)

    def test_course_rejects_unbound_inputs(self):
        task = example()
        plan = {"course_id": "fixture", "entries": [{"view_id": "v", "task_hash": digest(task)}]}
        identity = {"admitted": True, "runtime_revision": task["library_revision"],
                    "qualification_digest": "fixture_digest"}
        views = {"v": {"task": task, "irrelevant": "excluded"}}
        report = {"runtime_admission": deepcopy(identity), "course_digest": digest(plan)}
        with patch.object(visibility, "COURSE_DIGEST", digest(plan)), \
                patch("qcb_current_admission.load_current_admission") as loader:
            loader.return_value.identity = identity
            loader.return_value.course_reader.return_value = plan, views, report
            self.assertEqual(visibility.project_course()["rows"], [visibility.project(task)])
            for obj, delta in (
                (identity, {"admitted": False}),
                (report, {"runtime_admission": {}}),
                (report, {"course_digest": "wrong"}),
                (plan, {"course_id": "other"}),
                (views, {"extra": views["v"]}),
                (task, {"question": "Changed question"}),
            ):
                with self.subTest(field=next(iter(delta))), patch.dict(obj, delta):
                    with self.assertRaises(ValueError):
                        visibility.project_course()


class PublicCourseSmokeTest(unittest.TestCase):
    def test_v7_counts_only(self):
        # Counts fixed independently from the admitted task projection. Never dump views.
        output = subprocess.check_output(
            [sys.executable, "-B", visibility.__file__, "audit", "--seed", "7"])
        report = json.loads(output)
        expected = {
            "seed": 7, "tasks": 29, "matched": 28, "no_contrast": 1,
            "by_split": {"train": 17, "dev": 5, "test_public": 6},
            "by_arm": {"question": 28, "flat": 28, "structured": 28},
            "cards": 101, "edges": 66, "multi_premise_edges": 31, "direct_dependencies": 125,
            "exact_root_interface_text_matches": 3, "new_mathematical_cores": 0,
            "evidence_class": "evaluator_supplied_AND_obligation_graph",
        }
        for key, value in expected.items():
            self.assertTrue(report.get(key) == value, key)
        self.assertTrue(report.get("model_performance_measured") is False)
        provenance = {"course_id", "course_digest", "runtime_revision", "qualification_digest",
                      "projection_digest", "model_performance_measured"}
        self.assertTrue(set(report) == set(expected) | provenance, "audit must only expose aggregates")


if __name__ == "__main__":
    unittest.main()
