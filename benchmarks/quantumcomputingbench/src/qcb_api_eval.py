"""Public pilot collection and replayable reporting over the existing QCB scorer."""
from __future__ import annotations

import json
import math
import os
import re
import sqlite3
import subprocess
import time
from collections import Counter
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

from qcb_bench_runtime import B, _manifest_tasks, prepare_run, response_template, score, student_record
from qcb_core import digest, read_json, write_json

PILOT = "qcb-public-api-pilot-v1"
VIEWS = {
    "nonlean": (
        "qcb-core-la-004.nl", "qcb-core-la-015.nl", "qcb-core-sp-001.nl", "qcb-core-sp-007.nl",
        "qcb-core-be-001.nl", "qcb-core-be-111.nl", "qcb-core-plan-005.nl", "qcb-core-plan-207.nl",
    ),
    "semantic": (
        "ce8fd401-a4af-4c95-bef4-cbc5b42c7314", "94f36e25-6def-4b77-8bf8-7056c2425df5",
        "976c9922-4202-4a48-a885-4d5a6d21656f", "d67d7a90-a228-4d10-b10a-2e2957f00cd2",
    ),
}
SYSTEM = "Solve the quantum-computing problem using the given assumptions and conventions. Supply a concise mathematical answer with the derivation or counterexample required by the question."
FORMATS = {
    "nonlean": "Write your mathematical answer directly.",
    "semantic": 'Return one JSON object with exactly "decision" (holds, refuted, or abstain) and "explanation" (a string).',
}
ADAPTERS = {"chat", "anthropic"}
TOKENS = {"max_tokens", "max_completion_tokens"}
KNOWN_EXPOSURES = {"unknown", "no_known_prior_access", "known_prior_access"}
SAFE_LABEL = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:/@+ -]{0,119}")
HEX32 = re.compile("[0-9a-f]{32}")
HEX40 = re.compile("[0-9a-f]{40}")
HEX64 = re.compile("[0-9a-f]{64}")
OUTCOMES = {
    "answered": "answered", "abstained": "abstained", "refusal": "abstained",
    "output_limit": "budget_exhausted", "invalid_output": "not_run",
    "transport_error": "env_blocked", "http_error": "env_blocked",
    "unknown_after_dispatch": "env_blocked", "not_started": "not_run",
}
RESULTS = B / "data/public/api-evaluations"


def bounded_json(path, max_bytes=8_000_000):
    with Path(path).open("rb") as source:
        raw = source.read(max_bytes + 1)
    if len(raw) > max_bytes:
        raise ValueError("JSON input exceeds the size limit")
    return json.loads(raw)


def pilot_tasks(registry, track):
    expected = VIEWS[track]
    tasks = [t for t in registry["tasks"] if t["track"] == track and t["view_id"] in expected]
    if len(tasks) != len(expected) or {t["view_id"] for t in tasks} != set(expected) or any(t["split"] != "test_public" for t in tasks):
        raise ValueError("the public API pilot requires its exact registered test tasks")
    if track == "semantic" and sorted(Counter(t["pair_id"] for t in tasks).values()) != [2, 2]:
        raise ValueError("semantic pilot requires two complete contrast pairs")
    return tasks


def messages(task):
    payload = task["input"]
    return [
        {"role": "system", "content": SYSTEM + " " + FORMATS[task["track"]]},
        {"role": "user", "content": json.dumps({k: payload[k] for k in ("question", "assumptions", "conventions")}, ensure_ascii=False)},
    ]


def suite_identity(registry, track):
    tasks = pilot_tasks(registry, track)
    return digest({
        "suite": PILOT, "track": track, "scorer": "qcb.run_score.v1",
        "tasks": [{"student": student_record(t), "review_contract": digest(t["reference"]), "pair": t.get("pair_id")} for t in tasks],
        "qualification": registry["source_identities"].get("runtime_qualification_digest"),
        "prompt": [SYSTEM, FORMATS[track]],
    })


def validate_profile(profile):
    required = {"provider", "model", "adapter", "token_field", "max_output_tokens", "reasoning_effort", "timeout_seconds", "known_exposure"}
    if type(profile) is not dict or profile.keys() != required:
        raise ValueError("invalid API model profile")
    if any(not isinstance(profile[k], str) or not SAFE_LABEL.fullmatch(profile[k]) for k in ("provider", "model")):
        raise ValueError("supply plain provider and exact model labels")
    if profile["adapter"] not in ADAPTERS or profile["token_field"] not in TOKENS:
        raise ValueError("unknown API adapter or output-token field")
    if profile["adapter"] == "anthropic" and (profile["token_field"] != "max_tokens" or profile["reasoning_effort"] is not None):
        raise ValueError("native Messages uses max_tokens and provider-default reasoning")
    if profile["reasoning_effort"] not in {None, "none", "minimal", "low", "medium", "high", "xhigh", "max"}:
        raise ValueError("invalid reasoning effort")
    if type(profile["max_output_tokens"]) is not int or not 256 <= profile["max_output_tokens"] <= 32768:
        raise ValueError("output cap must be 256 to 32768 tokens")
    if type(profile["timeout_seconds"]) is not int or not 5 <= profile["timeout_seconds"] <= 600:
        raise ValueError("request timeout must be 5 to 600 seconds")
    if profile["known_exposure"] not in KNOWN_EXPOSURES:
        raise ValueError("invalid public benchmark exposure declaration")
    return profile


def collector_commit(registry):
    if "producer_context" not in registry:  # in-memory fixtures
        return registry["source_commit"]
    return clean_commit()


def clean_commit():
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=B, text=True).strip()
    if git("status", "--porcelain", "--untracked-files=normal"):
        raise ValueError("use a clean collector checkout and keep runs outside the tree or in _out")
    return git("rev-parse", "HEAD")


def prepare(registry, directory, track, profile):
    validate_profile(profile)
    tasks = pilot_tasks(registry, track)
    revision = collector_commit(registry)
    manifest = prepare_run(registry, directory, split="test_public", track=track,
                           task_ids=[t["task_id"] for t in tasks])
    plan = {"collector_commit": revision, "schema_version": "qcb.api_plan.v1", "suite": PILOT, "suite_hash": suite_identity(registry, track),
            "manifest_hash": manifest["manifest_hash"], "profile": profile,
            "request_hashes": {t["task_id"]: digest(messages(t)) for t in tasks}}
    write_json(directory / "operator/api-plan.json", plan, immutable=True)
    return plan


def bound_plan(registry, manifest, plan):
    tasks = _manifest_tasks(registry, manifest)
    track = manifest["track"]
    expected = pilot_tasks(registry, track)
    if tasks != expected or manifest["split"] != "test_public" or manifest["exposure"] != "closed_book":
        raise ValueError("API pilot requires the complete closed-book public cohort")
    profile = validate_profile(plan["profile"])
    if plan != {"collector_commit": collector_commit(registry), "schema_version": "qcb.api_plan.v1", "suite": PILOT, "suite_hash": suite_identity(registry, track),
                "manifest_hash": manifest["manifest_hash"], "profile": profile,
                "request_hashes": {t["task_id"]: digest(messages(t)) for t in tasks}}:
        raise ValueError("API plan changed after preparation")
    return tasks


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def endpoint(base, adapter):
    url = urlsplit(base)
    local = url.hostname in {"localhost", "127.0.0.1", "::1"}
    if (not url.hostname or url.scheme != "https" and not (local and url.scheme == "http")
            or url.username is not None or url.password is not None or url.query or url.fragment):
        raise ValueError("set a clean HTTPS API base URL or a loopback HTTP base URL")
    suffix = "/messages" if adapter == "anthropic" else "/chat/completions"
    return base.rstrip("/") + suffix


def token_count(value):
    return value if type(value) is int and 0 <= value <= 10_000_000 else None


def safe_id(value):
    return value if isinstance(value, str) and SAFE_LABEL.fullmatch(value) else None


def parse_reply(payload, adapter):
    usage = payload.get("usage") or {}
    if adapter == "anthropic":
        content = payload["content"]
        answer = "\n".join(block["text"] for block in content if block["type"] == "text")
        stop = payload["stop_reason"]
        return answer, stop, safe_id(payload.get("model")), token_count(usage.get("input_tokens")), token_count(usage.get("output_tokens"))
    choice = payload["choices"][0]
    content = choice["message"]
    stop = "refusal" if content.get("refusal") else choice["finish_reason"]
    return content.get("content"), stop, safe_id(payload.get("model")), token_count(usage.get("prompt_tokens")), token_count(usage.get("completion_tokens"))


def answer_record(text, stop, track):
    if stop in {"refusal", "content_filter"}:
        return "refusal", None
    if stop in {"length", "max_tokens"}:
        return "output_limit", None
    if stop not in {"stop", "end_turn", "stop_sequence"} or not isinstance(text, str) or not text.strip() or len(text) > 64000:
        return "invalid_output", None
    if track == "nonlean":
        return "answered", {"explanation": text}
    fenced = re.fullmatch(r"```(?:json)?\s*(.*?)\s*```", text.strip(), re.S)
    try:
        answer = json.loads(fenced[1] if fenced else text)
    except ValueError:
        return "invalid_output", None
    if track == "proof_study":
        if (type(answer) is not dict or answer.keys() != {"decision", "argument"}
                or answer["decision"] not in ("supported", "refuted", "abstain")
                or not isinstance(answer["argument"], str) or len(answer["argument"]) > 32000
                or (answer["decision"] != "abstain" and not answer["argument"].strip())):
            return "invalid_output", None
        return ("abstained" if answer["decision"] == "abstain" else "answered"), answer
    if (type(answer) is not dict or answer.keys() != {"decision", "explanation"}
            or answer["decision"] not in ("holds", "refuted", "abstain")
            or not isinstance(answer["explanation"], str) or not answer["explanation"].strip()):
        return "invalid_output", None
    return ("abstained", None) if answer["decision"] == "abstain" else ("answered", answer)


def request_answer(task, profile, url, key):
    return send_prompt(messages(task), profile, url, key, task["track"])


def send_prompt(prompt, profile, url, key, track):
    body = {"model": profile["model"], profile["token_field"]: profile["max_output_tokens"]}
    headers = {"Content-Type": "application/json"}
    if profile["adapter"] == "anthropic":
        headers.update({"x-api-key": key, "anthropic-version": "2023-06-01"})
        body.update(system=prompt[0]["content"], messages=prompt[1:])
    else:
        if key:
            headers["Authorization"] = "Bearer " + key
        body["messages"] = prompt
        if profile["reasoning_effort"] is not None:
            body["reasoning_effort"] = profile["reasoning_effort"]
    start = time.monotonic()
    row = {"kind": "transport_error", "http_code": None, "reported_model": None,
           "input_tokens": None, "output_tokens": None}
    answer = None
    try:
        req = Request(url, data=json.dumps(body, ensure_ascii=False).encode("utf-8"), headers=headers)
        with build_opener(NoRedirect).open(req, timeout=profile["timeout_seconds"]) as reply:
            row["http_code"] = reply.status
            raw = reply.read(1_000_001)
        if len(raw) > 1_000_000:
            raise ValueError("provider reply too large")
        response = json.loads(raw)
        value, stop, model, tokens_in, tokens_out = parse_reply(response, profile["adapter"])
        row.update(reported_model=model, input_tokens=tokens_in, output_tokens=tokens_out)
        row["kind"], answer = answer_record(value, stop, track)
        if key and (key in (row["reported_model"] or "") or answer and key in json.dumps(answer, ensure_ascii=False)):
            row.update(kind="invalid_output", reported_model=None)
            answer = None
    except HTTPError as error:
        row.update(kind="http_error", http_code=error.code)
        error.close()
    except (URLError, TimeoutError, OSError):
        pass
    except (ValueError, AttributeError, KeyError, IndexError, TypeError):
        row["kind"] = "invalid_output"
    row["elapsed_ms"] = round((time.monotonic() - start) * 1000)
    return row, answer


def load_run(registry, directory):
    manifest = read_json(directory / "manifest.json")
    plan = bounded_json(directory / "operator/api-plan.json", 64_000)
    return manifest, plan, bound_plan(registry, manifest, plan)


def collect(registry, directory, *, limit):
    manifest, plan, tasks = load_run(registry, directory)
    def submit(task, profile, url, key):
        telemetry, answer = request_answer(task, profile, url, key)
        response = response_template([task], manifest["run_id"])[0]
        response.update(status=OUTCOMES[telemetry["kind"]], answer=answer)
        return {"response": response, "telemetry": telemetry}

    issued = dispatch(directory / "operator/attempts.sqlite3", plan, tasks, limit, submit)
    return {"requests_reserved_now": issued, "suite": PILOT, "planned": len(tasks)}


def dispatch(journal_path, plan, tasks, limit, submit):
    """Bind a byte-stable plan and reserve each attempt durably before dispatch."""
    profile = validate_profile(plan["profile"])
    url = endpoint(os.environ.get("QCB_API_BASE_URL", ""), profile["adapter"])
    key = os.environ.get("QCB_API_KEY", "")
    if not key and (profile["adapter"] == "anthropic" or urlsplit(url).hostname not in {"localhost", "127.0.0.1", "::1"}):
        raise ValueError("set QCB_API_KEY for the selected endpoint")
    if not 1 <= limit <= len(tasks):
        raise ValueError("limit must be between one and the pilot task count")
    plan_hash = digest(plan)
    endpoint_binding = digest([plan_hash, url])
    with closing(sqlite3.connect(journal_path)) as journal:
        journal.execute("CREATE TABLE IF NOT EXISTS run (id INTEGER PRIMARY KEY CHECK (id=1), binding TEXT NOT NULL, plan_hash TEXT NOT NULL, started TEXT NOT NULL)")
        journal.execute("CREATE TABLE IF NOT EXISTS attempts (task TEXT PRIMARY KEY, result TEXT)")
        journal.execute("INSERT OR IGNORE INTO run VALUES (1, ?, ?, ?)",
                        (endpoint_binding, plan_hash, datetime.now(timezone.utc).isoformat()))
        if journal.execute("SELECT binding FROM run").fetchone()[0] != endpoint_binding:
            raise ValueError("provider endpoint or prepared configuration changed")
        journal.commit()
        issued = 0
        for task in tasks:
            if issued == limit:
                break
            command = journal.execute("INSERT OR IGNORE INTO attempts VALUES (?, NULL)", (task["task_id"],))
            journal.commit()
            if command.rowcount == 0:
                continue
            issued += 1
            result = submit(task, profile, url, key)
            telemetry = result["telemetry"]
            journal.execute("UPDATE attempts SET result=? WHERE task=?", (json.dumps(result, ensure_ascii=False), task["task_id"]))
            journal.commit()
            if telemetry["http_code"] in {400, 401, 403, 404, 429}:
                break
    return issued


def evidence(registry, directory):
    manifest, plan, tasks = load_run(registry, directory)
    journal_path = directory / "operator/attempts.sqlite3"
    if not journal_path.is_file():
        raise ValueError("API collection has not started")
    with closing(sqlite3.connect(journal_path)) as journal:
        started, plan_hash = journal.execute("SELECT started, plan_hash FROM run").fetchone()
        if plan_hash != digest(plan):
            raise ValueError("prepared configuration changed after collection began")
        attempts = dict(journal.execute("SELECT task, result FROM attempts"))
    if attempts.keys() - {t["task_id"] for t in tasks}:
        raise ValueError("attempt journal contains an unknown task")
    rows = []
    for response in response_template(tasks, manifest["run_id"]):
        key = response["task_id"]
        if attempts.get(key) is not None:
            rows.append(json.loads(attempts[key]))
            continue
        kind = "unknown_after_dispatch" if key in attempts else "not_started"
        response["status"] = OUTCOMES[kind]
        telemetry = dict(kind=kind, http_code=None, reported_model=None, input_tokens=None, output_tokens=None, elapsed_ms=None)
        rows.append({"response": response, "telemetry": telemetry})
    return {"schema_version": "qcb.api_submission.v1", "started_utc": started,
            "manifest": manifest, "api_plan": plan, "rows": rows}


def evaluate_submission(registry, submission, reviews=()):
    if submission.keys() != {"schema_version", "started_utc", "manifest", "api_plan", "rows"} or submission["schema_version"] != "qcb.api_submission.v1":
        raise ValueError("expected a QCB API submission")
    stamp = datetime.fromisoformat(submission["started_utc"])
    if stamp.utcoffset() != timezone.utc.utcoffset(stamp):
        raise ValueError("submission time must be in UTC")
    manifest, plan = submission["manifest"], submission["api_plan"]
    tasks = bound_plan(registry, manifest, plan)
    responses, telemetry = [], []
    for row in submission["rows"]:
        if row.keys() != {"response", "telemetry"}:
            raise ValueError("unexpected attempt data")
        raw, obs = row["response"], row["telemetry"]
        if (obs.keys() != {"kind", "http_code", "reported_model", "input_tokens", "output_tokens", "elapsed_ms"}
                or obs["kind"] not in OUTCOMES or raw["status"] != OUTCOMES[obs["kind"]]
                or obs["reported_model"] is not None and not safe_id(obs["reported_model"])
                or any(obs[k] is not None and token_count(obs[k]) is None for k in ("input_tokens", "output_tokens", "elapsed_ms"))
                or obs["http_code"] is not None and (type(obs["http_code"]) is not int or not 100 <= obs["http_code"] <= 599)):
            raise ValueError("invalid API attempt telemetry")
        pending = obs["kind"] in {"not_started", "unknown_after_dispatch"}
        if (pending and any(obs[k] is not None for k in obs.keys() - {"kind"})
                or not pending and obs["elapsed_ms"] is None
                or obs["kind"] == "answered" and obs["http_code"] != 200):
            raise ValueError("attempt timing differs from its dispatch status")
        responses.append(raw)
        telemetry.append(obs)
    if [row["task_id"] for row in responses] != [task["task_id"] for task in tasks]:
        raise ValueError("submission must account for all planned tasks in order")
    report = score(registry, manifest, responses, reviews)
    return manifest, plan, report, telemetry


def summary(registry, submission, reviews, steward):
    if not safe_id(steward):
        raise ValueError("declare a steward identity")
    manifest, plan, report, telemetry = evaluate_submission(registry, submission, reviews)
    if manifest["source_tree_dirty"] or not any(row["kind"] == "answered" for row in telemetry):
        raise ValueError("publication requires a clean checkout and at least one answered task")
    if any(row["kind"] == "not_started" for row in telemetry):
        raise ValueError("finish the planned pilot or record it outside the public results")
    outcomes = Counter(row["kind"] for row in telemetry)
    selected = pilot_tasks(registry, manifest["track"])
    return {
        "schema_version": "qcb.api_result.v1", "run_id": manifest["run_id"], "source_commit": manifest["source_commit"],
        "collector_commit": plan["collector_commit"],
        "suite": PILOT, "suite_hash": plan["suite_hash"], "split": manifest["split"], "track": manifest["track"],
        "exposure": manifest["exposure"], "profile": plan["profile"], "started_utc": submission["started_utc"],
        "evidence_kind": "community_api_report_recomputed", "steward": steward,
        "submission_hash": digest(submission), "review_hash": digest(reviews), "manifest_hash": manifest["manifest_hash"],
        "reported_models": sorted({row["reported_model"] for row in telemetry if row["reported_model"]}),
        "outcomes": dict(outcomes),
        "tasks": [{"id": task["task_id"], "outcome": obs["kind"], "decision_correct": row["decision_correct"],
                   "rubric_score": row["semantic_rubric_score"], "review_kind": row["reviewer"]["kind"] if row["reviewer"] else None,
                   "input_tokens": obs["input_tokens"], "output_tokens": obs["output_tokens"], "elapsed_ms": obs["elapsed_ms"]}
                  for task, obs, row in zip(selected, telemetry, report["rows"])],
    }


def public_result(registry, record):
    """Validate the steward-approved projection and derive all display metrics."""
    required = {"schema_version", "run_id", "collector_commit", "source_commit", "suite", "suite_hash", "split", "track",
                "exposure", "profile", "started_utc", "evidence_kind", "steward", "submission_hash",
                "review_hash", "manifest_hash", "reported_models", "outcomes", "tasks"}
    if (record.keys() != required or record["schema_version"] != "qcb.api_result.v1"
            or record["suite"] != PILOT or record["split"] != "test_public" or record["exposure"] != "closed_book"
            or record["evidence_kind"] != "community_api_report_recomputed" or not safe_id(record["steward"])
            or not HEX40.fullmatch(record["collector_commit"]) or record["source_commit"] != registry["source_commit"]
            or not HEX32.fullmatch(record["run_id"]) or not HEX40.fullmatch(record["source_commit"])
            or any(not HEX64.fullmatch(record[k]) for k in ("submission_hash", "review_hash", "manifest_hash"))):
        raise ValueError("invalid public API result")
    track = record["track"]
    if record["suite_hash"] != suite_identity(registry, track):
        raise ValueError("result uses a different pilot revision")
    profile = validate_profile(record["profile"])
    started = datetime.fromisoformat(record["started_utc"])
    if started.utcoffset() != timezone.utc.utcoffset(started):
        raise ValueError("result date must use UTC")
    models = record["reported_models"]
    if not isinstance(models, list) or any(not safe_id(v) for v in models) or models != sorted(set(models)):
        raise ValueError("invalid reported model identifiers")
    tasks = pilot_tasks(registry, track)
    rows = record["tasks"]
    if [row["id"] for row in rows] != [task["task_id"] for task in tasks]:
        raise ValueError("result task coverage differs from the registered pilot")
    for row in rows:
        if (set(row) != {"id", "outcome", "decision_correct", "rubric_score", "review_kind", "input_tokens", "output_tokens", "elapsed_ms"}
                or row["outcome"] not in OUTCOMES.keys() - {"not_started"}
                or row["review_kind"] not in {None, "human", "ai"}
                or any(row[k] is not None and token_count(row[k]) is None for k in ("input_tokens", "output_tokens", "elapsed_ms"))):
            raise ValueError("invalid public task result")
        answered = row["outcome"] == "answered"
        label = row["decision_correct"]
        if (type(label) is not bool if answered and track == "semantic" else label is not None):
            raise ValueError("decision labels apply only to answered contrast tasks")
        rubric = row["rubric_score"]
        if rubric is not None and (not answered or row["review_kind"] is None
                                  or type(rubric) not in (int, float) or not math.isfinite(rubric) or not 0 <= rubric <= 1):
            raise ValueError("invalid rubric score")
        if rubric is None and row["review_kind"] is not None:
            raise ValueError("review kind requires an actual rubric score")
    outcomes = Counter(row["outcome"] for row in rows)
    if outcomes != record["outcomes"] or not outcomes["answered"]:
        raise ValueError("result outcome counts disagree with its rows")
    reviewed = [r["rubric_score"] for r in rows if r["rubric_score"] is not None]
    paired = {}
    for task, row in zip(tasks, rows):
        if track == "semantic":
            paired.setdefault(task["pair_id"], []).append(row["decision_correct"] is True)

    def usage(field):
        observed = [row[field] for row in rows if row[field] is not None]
        return {"observed": len(observed), "sum": sum(observed) if observed else None}

    return {
        "run_id": record["run_id"], "track": track, "source_commit": record["source_commit"],
        "collector_commit": record["collector_commit"],
        "provider": profile["provider"], "model": profile["model"], "reported_models": models,
        "profile": profile, "date_utc": started.date().isoformat(),
        "planned": len(rows), "answered": outcomes["answered"], "reviewed": len(reviewed),
        "decision_correct": sum(row["decision_correct"] is True for row in rows) if paired else None,
        "pairs_correct": sum(all(pair) for pair in paired.values()) if paired else None,
        "pairs_planned": len(paired), "rubric_mean": sum(reviewed) / len(rows) if len(reviewed) == len(rows) else None,
        "usage": {field: usage(field) for field in ("input_tokens", "output_tokens", "elapsed_ms")},
        "outcomes": dict(outcomes), "tasks": [row | {"core_ids": task["core_ids"]} for task, row in zip(tasks, rows)],
    }
