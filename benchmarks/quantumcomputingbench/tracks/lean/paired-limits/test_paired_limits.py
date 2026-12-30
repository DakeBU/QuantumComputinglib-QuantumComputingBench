"""Scripted comparisons on a fictional shared prerequisite graph."""

import json
import sys
import unittest
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "src"))
try:
    from qcb_core import digest, read_json
    from qcb_model_loop import ScriptedFixtureProvider, fixture_config, response_envelope, run_episode
    from qcb_proof_session import TASK_SCHEMA
    from paired_limits import fixture_pair, matched_profiles
finally:
    sys.path.pop(0)


def view():
    parents = {"a": [], "b": ["a"], "c": ["a"], "root": ["b", "c"]}
    task = dict(schema_version=TASK_SCHEMA, core_id="toy", contract_hash="1" * 64,
                family="toy", split="train", snapshot_id="toy", library_revision="a" * 40,
                imports=["Init"], assumptions=[], conventions=[], question='Toy "α" → β\nλ',
                alignment_status="toy", root_id="root", interfaces=[],
                nodes=[dict(id=node, target="True", depends_on=deps) for node, deps in parents.items()])
    return dict(task=task, registry_digest="2" * 64, reference_lineage=dict(description="fictional"),
                entry=dict(task_hash=digest(task), view_id="example",
                           allowed_modes=["root_only", "proof_dag"], allowed_exposures=["approved_interface", "closed_book"]))


def profiles(exposure="approved_interface", **limits):
    pair = [fixture_config(mode=m, exposure=exposure) for m in ("root_only", "proof_dag")]
    for config in pair:
        config["limits"].update(limits)
    return pair


async def run(view_data, pair):
    episodes, measurements = [], []
    with TemporaryDirectory() as tmp:
        for profile in pair:
            sizes = []

            class Recorder(ScriptedFixtureProvider):
                async def respond(self, request):
                    sizes.append(len(json.dumps(request, ensure_ascii=False, allow_nan=False).encode()))
                    return await super().respond(request)

            where = Path(tmp) / profile["condition"]["mode"]
            await run_episode(view_data, profile, where, fixture=True, provider_factory=Recorder)
            episodes.append(read_json(where / "episode.json"))
            measurements.append(sizes)
    return episodes, measurements


class ProfileTests(unittest.TestCase):
    def test_exactly_one_factor(self):
        pair = profiles()
        original = deepcopy(pair)
        self.assertTrue(matched_profiles(*pair)["matched_ceilings"])
        self.assertEqual(original, pair)
        with self.assertRaises(ValueError):
            matched_profiles(*reversed(pair))
        with self.assertRaises(ValueError):
            matched_profiles(pair[0], pair[0])
        for group, field, value in (
            ("limits", "max_request_bytes", 200000), ("session_limits", "max_verifier_calls", 5),
            ("sampling", "seed", 7), ("sampling", "temperature", 0.0),
            ("model", "id", "fixture:other"), ("adapter", "revision_sha256", "f" * 64),
            ("condition", "exposure", "closed_book"), ("limits", "max_calls", True),
        ):
            with self.subTest(group=group, field=field):
                changed = deepcopy(pair)
                changed[1][group][field] = value
                with self.assertRaises(ValueError):
                    matched_profiles(*changed)
        for config in pair:
            config["condition"].update(purpose="explanation_only", exposure="closed_book")
        with self.assertRaises(ValueError):
            matched_profiles(*pair)

    def test_operator_plan_is_offline(self):
        pair = profiles()
        for profile in pair:
            profile.update(provider_kind="operator_adapter",
                           adapter=dict(id="fictional", revision_sha256="1" * 64),
                           model=dict(id="fictional", revision="2" * 40, chat_template_sha256="3" * 64))
        result = matched_profiles(*pair)
        self.assertFalse(result["matched_realized_compute_established"])
        self.assertFalse(result["model_performance_measured"])
        self.assertNotIn("fictional", json.dumps(result))


class FixtureTests(unittest.IsolatedAsyncioTestCase):
    async def test_sizes_match_sent_requests_after_round_trip(self):
        for exposure in ("closed_book", "approved_interface"):
            data, pair = view(), profiles(exposure)
            episodes, sizes = await run(data, pair)
            before = digest([data, pair, episodes])
            result = fixture_pair(data, *pair, *episodes)
            self.assertEqual(digest([data, pair, episodes]), before)
            for mode, sent in zip(("root_only", "proof_dag"), sizes):
                row = result[mode]
                self.assertEqual(row["peak_request_bytes"], max(sent))
                self.assertEqual(row["total_request_bytes"], sum(sent))
                self.assertEqual(row["provider_calls"], len(sent))
                self.assertEqual(row["search_calls"], int(exposure == "approved_interface"))
                self.assertEqual(row["verifier_calls"], 3 if mode == "root_only" else 6)
                self.assertTrue(row["fixture_protocol_complete"])
                self.assertFalse(row["request_byte_stop_reported"])
            req = episodes[0]["calls"][0]["request"]
            self.assertGreater(sizes[0][0], len(json.dumps(req, ensure_ascii=False)))
            self.assertGreater(sizes[0][0], len(json.dumps(req, ensure_ascii=False, separators=(",", ":")).encode()))
            for secret in ("fictional", "toy", "α", data["entry"]["task_hash"], episodes[0]["run_id"]):
                self.assertNotIn(secret, json.dumps(result, ensure_ascii=False))

    async def test_same_limit_prevents_only_the_dag_final_replay(self):
        data = view()
        episodes, (root_sizes, dag_sizes) = await run(data, profiles())
        self.assertTrue(all(e["session_report"]["protocol_complete"] for e in episodes))
        # Leave slack for small variations in the printed check durations.
        lower = max(root_sizes + dag_sizes[:-1])
        self.assertGreater(dag_sizes[-1] - lower, 1000)
        pair = profiles(max_request_bytes=(dag_sizes[-1] + lower) // 2)
        episodes, (root_sent, dag_sent) = await run(data, pair)
        result = fixture_pair(data, *pair, *episodes)
        self.assertTrue(result["root_only"]["fixture_protocol_complete"])
        row = result["proof_dag"]
        self.assertTrue(row["request_byte_stop_reported"])
        self.assertTrue(row["budget_exhausted"])
        self.assertFalse(row["fixture_protocol_complete"])
        self.assertEqual(len(dag_sent), len(dag_sizes) - 1)
        self.assertEqual(len(root_sent), len(root_sizes))
        self.assertEqual(row["peak_request_bytes"], max(dag_sent))
        self.assertLessEqual(row["peak_request_bytes"], result["max_request_bytes"])
        self.assertEqual(episodes[1]["session_report"]["metrics"]["accepted_obligations"], 4)
        self.assertIsNone(episodes[1]["session_report"]["final_replay"])
        self.assertTrue(result["root_only"]["final_replay_sent"])
        self.assertFalse(row["final_replay_sent"])
        self.assertEqual(row["accepted_obligations"], 4)

    async def test_oversized_proof_consumes_no_verifier_call(self):
        data, pair = view(), profiles(max_calls=4)
        for profile in pair:
            profile["session_limits"]["max_proof_chars"] = 1
        episodes, sizes = await run(data, pair)
        result = fixture_pair(data, *pair, *episodes)
        for mode, sent in zip(("root_only", "proof_dag"), sizes):
            row = result[mode]
            self.assertEqual(row["provider_calls"], 4)
            self.assertEqual(row["verifier_calls"], 0)
            self.assertEqual(row["accepted_obligations"], 0)
            self.assertFalse(row["final_replay_sent"])
            self.assertTrue(row["budget_exhausted"])
            self.assertEqual(row["total_request_bytes"], sum(sent))

    async def test_no_requests_and_nonbyte_budget(self):
        data = view()
        for limits in ({"max_calls": 2}, {"max_request_bytes": 1}, {"max_total_output_tokens": 3}):
            pair = profiles(**limits)
            episodes, sizes = await run(data, pair)
            results = fixture_pair(data, *pair, *episodes)
            for mode, sent in zip(("root_only", "proof_dag"), sizes):
                row = results[mode]
                self.assertTrue(row["budget_exhausted"])
                self.assertEqual(row["request_byte_stop_reported"], "max_request_bytes" in limits)
                self.assertEqual(row["peak_request_bytes"], max(sent, default=None))
                self.assertEqual(row["total_request_bytes"], sum(sent))

    async def test_impossible_byte_stop_after_a_recorded_prefix(self):
        data = view()
        episodes, _ = await run(data, profiles(max_calls=2))
        pair = profiles(max_calls=3)
        for cfg, episode in zip(pair, episodes):
            episode.update(limits=cfg["limits"], config_digest=digest(cfg),
                           reason="Request byte ceiling reached; history was not silently truncated.")
        with self.assertRaises(ValueError):
            fixture_pair(data, *pair, *episodes)

    async def test_binding_failures(self):
        data, pair = view(), profiles()
        episodes, _ = await run(data, pair)
        for change in (
            lambda e: e.update(registry_digest="8" * 64),
            lambda e: e.update(view_id="different"),
            lambda e: e.update(reference_lineage={}),
            lambda e: e.update(config_digest="d" * 64),
            lambda e: e.update(run_id=episodes[0]["run_id"]),
            lambda e: e.update(harness_sources_sha256_lf={}),
            lambda e: e.update(provider_calls=False),
            lambda e: e.update(endpoint_usage_unreconciled=True),
            lambda e: e.update(status="PIPELINE_DRIFT"),
            lambda e: e.update(formal_proof_success=True),
            lambda e: e["session_report"].update(mode="root_only"),
            lambda e: e["session_report"]["metrics"].update(verifier_calls=2),
            lambda e: e["session_report"]["metrics"].update(accepted_obligations=2),
            lambda e: e["session_report"].update(final_replay=None),
            lambda e: e["session_report"]["attempt_evidence"].clear(),
            lambda e: e["calls"][-1]["request"].update(history=[]),
            lambda e: e["calls"][0].update(status="usage_unreconciled"),
            lambda e: e["turns"][0]["action"].update(answer="fictional"),
            lambda e: e["calls"].pop(),
        ):
            bad = deepcopy(episodes[1])
            change(bad)
            with self.assertRaisesRegex(ValueError, "^Inconsistent or unsupported formal comparison$") as cm:
                fixture_pair(data, *pair, episodes[0], bad)
            self.assertIsNone(cm.exception.__context__)
        for key in ("allowed_exposures", "allowed_modes"):
            broken = deepcopy(data)
            broken["entry"][key] = []
            with self.assertRaises(ValueError):
                fixture_pair(broken, *pair, *episodes)

    async def test_rehashed_but_inconsistent_prompt_is_rejected(self):
        data, pair = view(), profiles()
        episodes, _ = await run(data, pair)
        call = episodes[1]["calls"][-1]
        req = call["request"]
        req["messages"][1]["content"] = "{}"
        call["request_digest"] = digest(req)
        call["response"] = response_envelope(req, call["response"]["action"], fixture=True)
        with self.assertRaises(ValueError):
            fixture_pair(data, *pair, *episodes)


if __name__ == "__main__":
    unittest.main()
