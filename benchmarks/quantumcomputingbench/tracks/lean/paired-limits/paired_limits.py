"""Compare formal run ceilings and measure requests in two offline fixture logs."""

import json
import re
from functools import wraps

from qcb_core import digest
from qcb_model_loop import _harness_sources, fixture_config, response_envelope, validate_config
from qcb_proof_session import ProofSession, SessionLimits, proof_sha, validate_task


def _guard(function):
    @wraps(function)
    def checked(*args, **kwargs):
        try:
            return function(*args, **kwargs)
        except (AttributeError, IndexError, KeyError, OSError, OverflowError, RecursionError, TypeError, ValueError):
            pass
        raise ValueError("Inconsistent or unsupported formal comparison")
    return checked


def _require(ok):
    if not ok:
        raise ValueError


def _same(a, b):
    # Compare JSON types too, including integer versus boolean.
    _require(digest(a) == digest(b))


def _json(data):
    # Match the driver's byte accounting, including spaces and UTF-8.
    return json.dumps(data, ensure_ascii=False, allow_nan=False)


def _size(data):
    return len(_json(data).encode("utf-8"))


@_guard
def matched_profiles(root_config, dag_config):
    """Check runtime config structure and equality except for the submission mode."""
    left, right = validate_config(root_config), validate_config(dag_config)
    _require(left["condition"]["purpose"] == "formal_proof")
    _require(left["condition"]["mode"] == "root_only")
    _require(right["condition"]["mode"] == "proof_dag")
    left["condition"]["mode"] = "proof_dag"  # validate_config returns a copy
    _same(left, right)
    return dict(matched_ceilings=True, max_request_bytes=left["limits"]["max_request_bytes"],
                matched_realized_compute_established=False, model_performance_measured=False)


def _messages(messages, public, prior, instructions):
    system, user = messages
    _require(set(system) == {"role", "content"} and system["role"] == "system")
    _require(isinstance(system["content"], str) and system["content"].strip())
    instructions.add(system["content"])
    _require(len(instructions) == 1)
    _require(set(user) == {"role", "content"} and user["role"] == "user")
    # The saved outer document sorts its keys. The inner string keeps its own order.
    body = json.loads(user["content"])
    _require(_json(body) == user["content"])
    _same(body, {"input": public, "history": prior})


def _plausible_cutoff(last, public, turns, ceiling):
    # The loop stores no rejected request. Reuse the last system instruction
    # and account for the full retained prefix. Token allocations can only
    # shrink with this synthetic provider. Its spend stays at zero.
    body = _json({"input": public, "history": turns})
    messages = [last["messages"][0], dict(role="user", content=body)]
    candidate = dict(last, call_index=len(turns), input=public, history=turns,
                     messages=messages, timeout_seconds=0)
    # Allow up to 24 bytes for the unrecorded positive binary64 timeout.
    _require(_size(candidate) - 1 + 24 > ceiling)


def _fixture(view, task, cfg, episode, instructions):
    cond = cfg["condition"]
    mode, exposure = cond["mode"], cond["exposure"]
    entry = view["entry"]
    limits = cfg["limits"]
    session = SessionLimits(**cfg["session_limits"])
    default = fixture_config()
    for key in ("model", "adapter"):
        _same(cfg[key], default[key])
    for key in ("model", "adapter", "sampling", "condition", "limits"):
        _same(episode[key], cfg[key])
    for key, want in (("allowed_modes", mode), ("allowed_exposures", exposure)):
        _require(isinstance(entry[key], list) and want in entry[key])
    _require(re.fullmatch("[0-9a-f]{64}", view["registry_digest"]))
    _require(entry["task_hash"] == digest(task) and isinstance(entry["view_id"], str) and entry["view_id"].strip())
    _require(episode["schema_version"] == "qcb.agentic_episode.v1")
    _require(episode["config_digest"] == digest(cfg) and episode["view_id"] == entry["view_id"])
    _require(episode["registry_digest"] == view["registry_digest"])
    _same(episode["reference_lineage"], view["reference_lineage"])
    _same(episode["harness_sources_sha256_lf"], _harness_sources())
    _require(episode["fixture"] is True and episode["usage_kind"] == "synthetic_fixture_values")
    _require(episode["provider_constructed"] is True and episode["endpoint_usage_unreconciled"] is False)
    _require(episode["formal_proof_success"] is False and episode["model_generation_observed"] is False)
    _require(episode["library_revision"] == task["library_revision"] and episode["snapshot_id"] == task["snapshot_id"])
    _same(episode["model_calls_confirmed"], 0)
    run = episode["run_id"]
    _require(re.fullmatch("[0-9a-f]{32}", run))

    report = episode["session_report"]
    _require(report["schema_version"] == "qcb.proof_session_report.v1" and report["execution_class"] == "fixture")
    _require(report["mode"] == mode and report["exposure"] == exposure)
    _same(report["limits"], cfg["session_limits"])
    _require(report["isolated"] is False and report["isolated_prediction_success"] is False)
    _require(report["formal_root_checked"] is False and report["matched_realized_compute_established"] is False)
    for log in (episode, report):
        _require(log["task_hash"] == entry["task_hash"])
        _require(log["knowledge_semantic_score"] is None and log["model_performance_measured"] is False)
        _same(log["new_mathematical_cores"], 0)
        for key in ("core_id", "contract_hash", "family", "split"):
            _require(log[key] == task[key])

    calls, turns, events = episode["calls"], episode["turns"], report["events"]
    _require(all(type(rows) is list for rows in (calls, turns, events)))
    count = len(calls)
    _require(count <= min(limits["max_calls"], session.max_actions,
                          limits["max_total_input_tokens"], limits["max_total_output_tokens"]))
    _same([episode["provider_calls"], episode["actions_attempted"], len(turns), len(events)], [count] * 4)
    _same(episode["totals"], dict(input_tokens=count, output_tokens=count, endpoint_cost_usd=0))
    public = ProofSession(task, mode=mode, exposure=exposure, limits=session).agent_input()
    sizes, checks, searches = [], 0, 0
    accepted = {}
    attempts = {node["id"]: [] for node in task["nodes"]}
    replay = None
    for i, (call, turn, event) in enumerate(zip(calls, turns, events, strict=True)):
        req = call["request"]
        _require(call["status"] == "fixture" and call["request_digest"] == digest(req))
        _require(type(req["timeout_seconds"]) in (int, float) and 0 < req["timeout_seconds"] <= limits["max_call_seconds"])
        reservation = dict(input_tokens=min(limits["max_call_input_tokens"], limits["max_total_input_tokens"] - i),
                           output_tokens=min(limits["max_call_output_tokens"], limits["max_total_output_tokens"] - i),
                           endpoint_cost_usd=limits["max_call_endpoint_cost_usd"])
        _same(call["reservation"], reservation)
        _same(req, dict(schema_version="qcb.agent_action_request.v1", run_id=run, call_index=i,
                        view_id=entry["view_id"], purpose="formal_proof", task_hash=entry["task_hash"],
                        adapter=cfg["adapter"], model=cfg["model"], sampling=cfg["sampling"],
                        messages=req["messages"], input=public, history=turns[:i],
                        max_input_tokens=reservation["input_tokens"], max_output_tokens=reservation["output_tokens"],
                        cost_ceiling_usd=reservation["endpoint_cost_usd"], timeout_seconds=req["timeout_seconds"]))
        _messages(req["messages"], public, turns[:i], instructions)
        sizes.append(_size(req))
        _require(sizes[-1] <= limits["max_request_bytes"])
        action, reply = turn["action"], turn["tool_response"]
        _require(action["state_id"] == public["observation"]["state_id"])
        expected = response_envelope(req, action, fixture=True)
        _same(call["response"], expected)
        _same(call["usage"], expected["usage"])
        _require(_size(expected) <= limits["max_response_bytes"])
        _same(event, dict(action=action, response=reply, observation_is_math_assumption=False))
        _require("feedback_truncated" not in reply)
        public["observation"] = reply["observation"]
        if action["kind"] in ("submit", "finish"):
            key = "final_replay" if action["kind"] == "finish" else "evidence"
            if key not in reply:
                # Protocol rejection occurs before the verifier is reached.
                _require(reply["status"] in ("rejected", "blocked") and reply["failure_class"] == "API_BLOCKED")
            else:
                evidence = reply[key]
                _require(evidence["kernel_checked"] is False and evidence["execution_class"] == "fixture")
                _same([evidence["status"], evidence["failure_class"]], [reply["status"], reply["failure_class"]])
                checks += 1
                if key == "evidence":
                    node = action["node_id"]
                    _require(node not in accepted and evidence["proof_sha256"] == proof_sha(action["proof"]))
                    attempts[node].append(evidence)
                    if evidence["status"] == "verified":
                        accepted[node] = evidence["proof_sha256"]
                else:
                    _require(accepted[task["root_id"]] == evidence["proof_sha256"])
                    replay = evidence
        if action["kind"] == "search" and reply["status"] == "returned":
            searches += 1
        _same(public["observation"]["state_id"],
              digest(dict(task_hash=entry["task_hash"], serial=i + 1, accepted=accepted)))
        _same(public["observation"]["remaining_actions"], session.max_actions - i - 1)
        _same(public["observation"]["remaining_verifier_calls"], session.max_verifier_calls - checks)
    _same(report["observation"], public["observation"])
    _same(report["attempt_evidence"], attempts)
    _same(report["final_replay"], replay)
    frontier = report["observation"]["nodes"]
    _same([node["id"] for node in frontier], list(attempts))
    for node in frontier:
        _same(node["attempts"], len(attempts[node["id"]]))
        _same(node["status"], "evidence_accepted" if node["id"] in accepted else "pending")
    metrics = report["metrics"]
    _same(metrics["accepted_obligations"], len(accepted))
    _same([metrics["actions"], metrics["verifier_calls"], metrics["retrieval_calls"]], [count, checks, searches])
    _require(checks <= session.max_verifier_calls and searches <= session.max_searches)

    complete = episode["status"] == "fixture_protocol_complete"
    byte_stop = "reason" in episode
    if complete:
        _require(not byte_stop and episode["failure_class"] is None and turns[-1]["action"]["kind"] == "finish")
        _require(turns[-1]["tool_response"]["status"] == "verified")
        _require(len(accepted) == (1 if mode == "root_only" else len(attempts)))
    else:
        _require(episode["status"] == episode["failure_class"] == "BUDGET_EXHAUSTED")
        _require(replay is None or replay["status"] != "verified")
        if byte_stop:
            _require(episode["reason"] == "Request byte ceiling reached; history was not silently truncated.")
            _require(count < min(limits["max_calls"], session.max_actions, limits["max_total_input_tokens"],
                                 limits["max_total_output_tokens"]) and checks < session.max_verifier_calls)
            if calls:
                _plausible_cutoff(calls[-1]["request"], public, turns, limits["max_request_bytes"])
    _require(report["protocol_complete"] is complete and report["observation"]["finished"] is complete)
    return dict(provider_calls=count, verifier_calls=checks, search_calls=searches,
                accepted_obligations=len(accepted), final_replay_sent=replay is not None,
                total_request_bytes=sum(sizes), peak_request_bytes=max(sizes, default=None),
                fixture_protocol_complete=complete, budget_exhausted=not complete, request_byte_stop_reported=byte_stop)


@_guard
def fixture_pair(view, root_config, dag_config, root_episode, dag_episode):
    """Compare two trusted, reconciled scripted episodes for the same evaluator view."""
    result = matched_profiles(root_config, dag_config)
    _require(root_config["provider_kind"] == "fixture")
    _require(root_episode["run_id"] != dag_episode["run_id"])
    task = validate_task(view["task"])
    instructions = set()
    result["root_only"] = _fixture(view, task, root_config, root_episode, instructions)
    result["proof_dag"] = _fixture(view, task, dag_config, dag_episode, instructions)
    return result
