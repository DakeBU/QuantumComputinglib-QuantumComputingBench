"""Exercise both API wire formats and the QCB intake boundary using loopback."""
import json
import os
import sqlite3
import sys
import tempfile
import threading
import unittest
from contextlib import closing
from copy import deepcopy
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from qcb_api_eval import VIEWS, collect, endpoint, evaluate_submission, evidence, prepare, public_result, summary
from qcb_bench_runtime import _task, review_template
from qcb_core import digest
from website.scripts.qcb_api_results import render_results


def registry():
    tasks = []
    for track, views in VIEWS.items():
        for index, view in enumerate(views):
            reference = {"answer": "GOLD_SENTINEL", "rubric": [{"id": "x", "criterion": "valid argument", "weight": 1}]}
            metadata = {}
            if track == "semantic":
                reference["decision"] = "holds" if index % 2 == 0 else "refuted"
                metadata["pair_id"] = str(index // 2)
            tasks.append(_task(track, view, [f"core-{index}"], "test_public", "GOLD_SENTINEL",
                               {"question": f"Statement {index}", "assumptions": [], "conventions": []},
                               {"source": "GRAPH_SENTINEL"}, reference, **metadata))
    source = {"tasks": tasks, "sources": {}, "runtime_sources": {}}
    return {"tasks": tasks, "registry_hash": digest(source), "source_identities": {}, "runtime_sources": {},
            "source_commit": "a" * 40, "source_tree_dirty": False}


def profile(adapter):
    return {"provider": "Fixture service", "model": "fixture-model", "adapter": adapter, "token_field": "max_tokens",
            "max_output_tokens": 1024, "reasoning_effort": None, "timeout_seconds": 5, "known_exposure": "unknown"}


class FixtureHandler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        req = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.server.requests.append((self.path, req, self.headers.get("Authorization"), self.headers.get("x-api-key")))
        if self.server.redirect:
            self.send_response(302)
            self.send_header("Location", "/forbidden")
            self.end_headers()
            return
        if req["model"] == "proof-study-fixture":
            text = json.dumps({"decision": "supported", "argument": "Fixture answer."})
            if self.path.endswith("/messages"):
                response = {"model": req["model"], "stop_reason": "end_turn",
                            "content": [{"type": "text", "text": text}]}
            else:
                response = {"model": req["model"], "choices": [{"finish_reason": "stop", "message": {"content": text}}]}
        elif self.path.endswith("/messages"):
            response = {"model": "fixture-snapshot", "stop_reason": "end_turn", "usage": {"input_tokens": 31, "output_tokens": 12},
                        "content": [{"type": "thinking", "thinking": "PRIVATE_THINKING"}, {"type": "text", "text": "A mathematical answer."}]}
        else:
            text = json.dumps({"decision": "holds", "explanation": "A mathematical answer."})
            response = {"model": "fixture-snapshot", "usage": {"prompt_tokens": 32, "completion_tokens": 13},
                        "choices": [{"finish_reason": "stop", "message": {"content": text, "reasoning_content": "PRIVATE_THINKING"}}]}
        self.send_response(200)
        self.end_headers()
        self.wfile.write(json.dumps(response).encode())


class ApiEvalTests(unittest.TestCase):
    def setUp(self):
        self.registry = registry()
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), FixtureHandler)
        self.server.requests, self.server.redirect = [], False
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.env = patch.dict(os.environ, {"QCB_API_BASE_URL": f"http://127.0.0.1:{self.server.server_port}/v1", "QCB_API_KEY": "secret-test-key"})
        self.env.start()
        self.addCleanup(self.env.stop)

    @patch("qcb_api_eval.clean_commit", return_value="c" * 40)
    def test_blind_study_transport(self, _commit):
        from benchmarks.quantumcomputingbench.scripts import proof_study
        for adapter in ("chat", "anthropic"):
            model = {**profile(adapter), "model": "proof-study-fixture"}
            folder = self.root / adapter
            proof_study.export(folder)
            first = proof_study.collect(folder, model, 1)
            self.assertFalse(first["complete"])
            with self.assertRaises(ValueError):
                proof_study.collect(folder, {**model, "max_output_tokens": 384}, 10)
            result = proof_study.collect(folder, model, 18)
            self.assertEqual(result["requests_reserved_now"], 17)
            self.assertEqual(proof_study.collect(folder, model, 18)["requests_reserved_now"], 0)
            self.assertTrue(result["complete"])
            self.assertNotIn("secret-test-key", json.dumps(result))
            self.assertNotIn("Fixture answer", json.dumps(result))
            for counts in result["decision_counts"].values():
                self.assertEqual(counts["correct"], 3)
                self.assertEqual(counts["both_decisions_correct"], 0)
            for _, req, _, _ in self.server.requests[-18:]:
                payload = json.loads(req["messages"][-1]["content"])
                self.assertEqual(set(payload) - {"cards", "relations"}, {"assumptions", "claim"})
                self.assertIn(len(req["messages"]), (1, 2))
            (folder / "requests.jsonl").write_text("", encoding="utf8")
            with self.assertRaises(ValueError):
                proof_study.collect(folder, model, 1)
        self.assertEqual(len(self.server.requests), 36)

    def test_chat_resume_and_pair_scoring(self):
        prepare(self.registry, self.root / "semantic", "semantic", profile("chat"))
        run = self.root / "semantic"
        self.assertEqual(collect(self.registry, run, limit=1)["requests_reserved_now"], 1)
        partial = evidence(self.registry, run)
        self.assertEqual(partial["rows"][1]["telemetry"]["kind"], "not_started")
        with self.assertRaisesRegex(ValueError, "finish the planned"):
            summary(self.registry, partial, [], "Fixture")
        self.assertEqual(collect(self.registry, run, limit=4)["requests_reserved_now"], 3)
        self.assertEqual(collect(self.registry, run, limit=4)["requests_reserved_now"], 0)
        self.assertEqual(len(self.server.requests), 4)
        path, body, auth, _ = self.server.requests[0]
        self.assertEqual(path, "/v1/chat/completions")
        self.assertEqual(auth, "Bearer secret-test-key")
        self.assertEqual(body["max_tokens"], 1024)
        self.assertNotIn("GOLD_SENTINEL", str(body))
        self.assertNotIn("GRAPH_SENTINEL", str(body))
        submitted = evidence(self.registry, run)
        self.assertNotIn("secret-test-key", str(submitted))
        self.assertNotIn("PRIVATE_THINKING", str(submitted))
        record = summary(self.registry, submitted, [], "Fixture")
        result = public_result(self.registry, record)
        self.assertEqual((result["decision_correct"], result["pairs_correct"], result["planned"]), (2, 0, 4))
        self.assertIsNone(result["rubric_mean"])
        self.assertIn("Ungraded", render_results([result]))
        self.assertIn("../../cores/core-0/index.html", render_results([result]))
        self.assertIn("graph-evidence/index.html#qcb-task-", render_results([result]))
        self.assertIn("Prior public-material access unknown", render_results([result]))
        plan_path = run / "operator/api-plan.json"
        plan = json.loads(plan_path.read_text(encoding="utf-8"))
        plan["profile"]["known_exposure"] = "known_prior_access"
        plan_path.write_text(json.dumps(plan), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "changed after collection"):
            evidence(self.registry, run)
        modified = deepcopy(submitted)
        modified["rows"].pop()
        with self.assertRaisesRegex(ValueError, "all planned"):
            evaluate_submission(self.registry, modified)
        record["tasks"][0]["rubric_score"] = 1
        with self.assertRaisesRegex(ValueError, "rubric"):
            public_result(self.registry, record)

    def test_anthropic_and_bound_reviews(self):
        run = self.root / "nl"
        prepare(self.registry, run, "nonlean", profile("anthropic"))
        collect(self.registry, run, limit=8)
        submitted = evidence(self.registry, run)
        self.assertEqual(self.server.requests[0][0], "/v1/messages")
        self.assertEqual(self.server.requests[0][3], "secret-test-key")
        self.assertNotIn("PRIVATE_THINKING", str(submitted))
        answers = [row["response"] for row in submitted["rows"]]
        tasks = [t for t in self.registry["tasks"] if t["track"] == "nonlean"]
        reviews = review_template(tasks, answers)
        for review in reviews:
            review["reviewer"] = {"identity": "Fixture", "kind": "human", "method": "rubric"}
            review["criteria"][0]["met"] = True
        result = public_result(self.registry, summary(self.registry, submitted, reviews, "Fixture"))
        self.assertEqual((result["reviewed"], result["rubric_mean"]), (8, 1.0))
        self.assertIsNone(result["decision_correct"])
        self.assertNotIn("A mathematical answer", render_results([result]))
        changed = deepcopy(submitted)
        changed["rows"][0]["response"]["answer"]["explanation"] = "altered"
        with self.assertRaisesRegex(ValueError, "exact answered response"):
            summary(self.registry, changed, reviews, "Fixture")

    def test_redirect_and_uncertain_dispatch_stay_unanswered(self):
        self.server.redirect = True
        run = self.root / "redirect"
        prepare(self.registry, run, "semantic", profile("chat"))
        collect(self.registry, run, limit=1)
        first = evidence(self.registry, run)["rows"][0]
        self.assertEqual(first["telemetry"]["http_code"], 302)
        self.assertEqual(len(self.server.requests), 1)
        with closing(sqlite3.connect(run / "operator/attempts.sqlite3")) as journal:
            journal.execute("UPDATE attempts SET result=NULL")
            journal.commit()
        collect(self.registry, run, limit=1)
        self.assertEqual(len(self.server.requests), 2)
        self.assertEqual(evidence(self.registry, run)["rows"][0]["telemetry"]["kind"], "unknown_after_dispatch")
        with patch.dict(os.environ, {"QCB_API_BASE_URL": "https://example.test/v1"}):
            with self.assertRaisesRegex(ValueError, "configuration changed"):
                collect(self.registry, run, limit=1)
        with self.assertRaisesRegex(ValueError, "clean HTTPS"):
            endpoint("https://user:pass@example.test", "chat")
