"""Audit reported proof revisions in memory. Never run Lean, a provider or a verifier."""

import math
import re
from collections import Counter
from types import SimpleNamespace

from qcb_core import digest
from qcb_lean import APPROVED_AXIOMS
from qcb_proof_session import ProofSession, SessionLimits, _FAILURES, proof_sha


def _require(condition):
    if not condition:
        raise ValueError("Inconsistent proof session")


def _bounded_json(value):
    """Require plain JSON values before hashing or copying anything untrusted."""
    remaining = 10 * 1024 * 1024

    def visit(item, depth):
        nonlocal remaining
        remaining -= 8
        _require(remaining >= 0 and depth <= 32)
        if type(item) is dict:
            for key, child in item.items():
                _require(type(key) is str)
                visit(key, depth + 1)
                visit(child, depth + 1)
        elif type(item) is list:
            for child in item:
                visit(child, depth + 1)
        elif type(item) is str:
            _require(len(item) <= remaining)
            remaining -= len(item.encode("utf-8"))
            _require(remaining >= 0)
        elif type(item) is int:
            _require(item.bit_length() <= 63)
        elif type(item) is float:
            _require(math.isfinite(item))
        else:
            _require(item is None or type(item) is bool)

    visit(value, 0)


def _seconds(value):
    _require(type(value) in (int, float) and value >= 0)
    return value


class _AuditSession(ProofSession):
    """Reuse the v1 action and observation rules, replacing only the check boundary."""

    def __init__(self, task, report, mode, exposure, execution_class, limits):
        _require(type(limits) is SessionLimits)
        # The object supplies policy metadata only. It has no verify method.
        policy = SimpleNamespace(execution_class=execution_class, isolated=False)
        super().__init__(task, policy, mode=mode, exposure=exposure, limits=limits)
        self.reported = report
        self.wall = _seconds(report["metrics"]["wall_seconds"])
        self.elapsed_checks = 0
        self.seen_requests = set()
        self._started = math.inf  # No real-time expiry while replaying recorded actions.
        events = report["events"]
        _require(type(events) is list and len(events) <= limits.max_actions)
        self.last_finish = max(
            (i for i, e in enumerate(events) if "final_replay" in e["response"]),
            default=-1,
        )

    def _validate_reply(self, receipt, proof):
        status = receipt["status"]
        _require(status == "verified" or status in _FAILURES)
        _require(receipt["failure_class"] == _FAILURES.get(status))
        _require(type(receipt["diagnostics"]) is str and len(receipt["diagnostics"]) <= 4000)
        self.elapsed_checks += _seconds(receipt["seconds"])
        basic = {"status", "failure_class", "diagnostics", "seconds"}
        if set(receipt) == basic:
            # An exception raised before the verifier returned has no binding.
            _require(status in {"timeout", "api_error", "verifier_error"})
            if status == "timeout":
                _require(receipt["diagnostics"] == "Verification timed out.")
            return
        _require(set(receipt) == basic | {
            "execution_id", "request_hash", "proof_sha256", "execution_class",
            "isolated", "kernel_checked", "axioms",
        })
        kind = self.verifier.execution_class
        _require(receipt["execution_class"] == kind and receipt["isolated"] is False)
        _require(kind != "blocked" or status == "verifier_error")
        _require(receipt["proof_sha256"] == proof_sha(proof))
        request = receipt["request_hash"]
        execution = receipt["execution_id"]
        _require(re.fullmatch(r"[a-f0-9]{64}", request) and request not in self.seen_requests)
        _require(type(execution) is str and 0 < len(execution) <= 128 and execution not in self._execution_ids)
        self.seen_requests.add(request)
        self._execution_ids.add(execution)
        expected_kernel = status == "verified" and kind == "trusted_local_authored_reference"
        _require(receipt["kernel_checked"] is expected_kernel)
        axioms = receipt["axioms"]
        _require(type(axioms) is list and len(axioms) <= 64 and all(type(a) is str for a in axioms))
        if status == "verified":
            _require(set(axioms) <= APPROVED_AXIOMS)

    async def _check(self, node_id, proof, *, final_replay=False):
        if final_replay:
            # Only the last replay is also saved in full. An earlier, truncated
            # replay cannot be reconstructed safely from a receipt digest.
            if self.index == self.last_finish:
                receipt = self.reported["final_replay"]
            else:
                receipt = self.reported["events"][self.index]["response"]["final_replay"]
        else:
            receipt = self.reported["attempt_evidence"][node_id][len(self._attempts[node_id])]
        if receipt == {"status": "blocked", "failure_class": "BUDGET_EXHAUSTED"}:
            if self._checks < self.limits.max_verifier_calls:
                _require(self.wall >= self.limits.wall_seconds)
                self._started = -math.inf
        else:
            _require(self._checks < self.limits.max_verifier_calls)
            self._checks += 1
            self._validate_reply(receipt, proof)
        return receipt

    async def validate(self):
        for self.index, event in enumerate(self.reported["events"]):
            response = event["response"]
            # Wall expiry before dispatch consumes no action. Search and check
            # ceilings are reached after dispatch and still consume an action.
            if (response.get("failure_class") == "BUDGET_EXHAUSTED"
                    and response["observation"]["remaining_actions"] == self.limits.max_actions - self._actions):
                _require(self.wall >= self.limits.wall_seconds)
                self._started = -math.inf
            _require(self._started < 0 or self.elapsed_checks < self.limits.wall_seconds)
            await self.act(event["action"])
            _require(digest(self.events[-1]) == digest(event))
        _require(self.elapsed_checks <= self.wall or math.isclose(self.elapsed_checks, self.wall))
        expected = self.report()
        expected["metrics"]["wall_seconds"] = self.wall
        # Also compare all counters, untouched nodes, explanations, limits,
        # final replay and non-claim flags. Canonical JSON distinguishes 1/true.
        _require(digest(expected) == digest(self.reported))


def _counts(report):
    failed = {}
    feedback = {}
    accepted = set()
    checked = set()
    counts = Counter()
    for event in report["events"]:
        response = event["response"]
        status = response["status"]
        if response["failure_class"] == "BUDGET_EXHAUSTED":
            counts["budget_blocks"] += 1
            continue
        if "final_replay" in response:
            counts["replay_" + status] += 1
            continue
        if "evidence" not in response:
            if response["failure_class"] == "API_BLOCKED":
                counts["action_api_blocks"] += 1
            continue
        node = event["action"]["node_id"]
        key = proof_sha(event["action"]["proof"])
        counts["submit_" + status] += 1
        if status == "compile_error":
            failed.setdefault(node, set()).add(key)
            feedback[node] = bool(response["evidence"].get("diagnostics", "").strip())
        elif status == "verified":
            accepted.add(node)
            if node not in checked:
                counts["first_check_verified"] += 1
            elif node not in failed:
                counts["verified_after_api_or_environment_only"] += 1
            elif key in failed[node]:
                counts["previously_failed_text_verified"] += 1
            else:
                counts["revised_text_verified"] += 1
                counts["revised_with_diagnostic_text"] += int(feedback[node])
        checked.add(node)

    statuses = ("verified", "compile_error", "timeout", "verifier_error", "api_error")
    return {
        "schema_version": "qcb.repair_audit.v1",
        "execution_class": report["execution_class"],
        "submit_checks": {s: counts["submit_" + s] for s in statuses},
        "replay_checks": {s: counts["replay_" + s] for s in statuses},
        "action_api_blocks": counts["action_api_blocks"],
        "budget_blocks": counts["budget_blocks"],
        "first_check_verified": counts["first_check_verified"],
        "verified_after_api_or_environment_only": counts["verified_after_api_or_environment_only"],
        "nodes_with_compile_error": len(failed),
        "revised_text_verified": counts["revised_text_verified"],
        "revised_with_diagnostic_text": counts["revised_with_diagnostic_text"],
        "previously_failed_text_verified": counts["previously_failed_text_verified"],
        "unresolved_after_compile_error": len(failed.keys() - accepted),
        "execution_authenticated": False,
        "formal_certificate_issued": False,
        "model_performance_measured": False,
        "progress_label": None,
    }


async def audit_repair(task, report, *, mode, exposure, execution_class, limits):
    """Return aggregate counts for one report under independently pinned settings."""
    try:
        _bounded_json(report)
        session = _AuditSession(task, report, mode, exposure, execution_class, limits)
        await session.validate()
        return _counts(report)
    except (AttributeError, IndexError, KeyError, OverflowError, RuntimeError, TypeError, ValueError):
        pass
    # Discard original exception context. Neither payload text nor paths belong
    # in caller-visible error messages.
    raise ValueError("Invalid or unsupported proof session")
