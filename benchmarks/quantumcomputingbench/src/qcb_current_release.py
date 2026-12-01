"""Explicit current-release PREPARATION, not benchmark admission or execution.

Stage one deliberately has no admitting state.  Source-only observations and
pure protocol checks are reusable; independently reviewed release admission,
historical supplements and actual reference integration remain separate work.
"""
from __future__ import annotations

from copy import deepcopy
import hashlib
import math
from pathlib import Path
import re
from types import SimpleNamespace

from qcb_core import digest, read_json
from qcb_proof_session import APPROVED_AXIOMS, proof_sha, validate_task
import qcb_runtime_inputs as inputs

R, B = inputs.R, inputs.B
VERSION = "qcb-current-lean433-v1"
STATUS = "PENDING_RELEASE_NOT_ADMITTED"
INPUT_DIGEST = "dfb72782525b58552eeefa98c2dd6b9dde4f01f86a096cfd9baca73d39bc49bd"
PROJECTION_DIGEST = "4914dbb124d47364de2363d6c5c7cfa1a17d537d8533888216cf87661fc35576"
DIRECTORY = B + "manifests/runtime-lean433-v1/release/"
REQUIREMENTS_FILE = DIRECTORY + "requirements-001.json"
CANDIDATE_FILE = DIRECTORY + "candidate-001.json"
PIPELINE = (B + "src/qcb_current_release.py", B + "scripts/current_release.py",
            B + "tests/test_current_release.py")
SCOPES = (*inputs.COURSES, "obligation-pilot", "sequential-pilot", "learning-validity",
          "native-formal", "fixed-pack")
REVIEWS = ("source-association-forward-to-preparation002", "preparation002",
           "runtime-inputs002", "proof-successor-versions", "all-current-reference-protocols",
           "current-release-code-and-requirements", "historical-supplement-projection")
SUPPLEMENTS = ("runtime-v4", "course-v4-v5-v6-v7", "workbook", "assessment-v2",
               "assessment-v3", "sparse-assessment", "baseline-training", "family-holdout-profile",
               "v4-lean-downloads", "v5-v6-v7-companions", "stable-readiness-obligations")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def _version(version):
    require(version == VERSION, "unknown current release version")


def _seal(value, field):
    result = deepcopy(value)
    result[field] = digest(result)
    return result


def _read(root, relative):
    return read_json(inputs.association._path(Path(root).resolve(), relative))


def recorded_inputs(root=R):
    """Exact accepted input002 source relation, never .lake/_out or Lean."""
    root = Path(root).resolve()
    packet = _read(root, inputs.INPUT_FILE)
    inputs._unseal(packet, "input_bundle_digest")
    require(packet["input_bundle_digest"] == INPUT_DIGEST and packet == inputs.build_inputs(root),
            "current release requires exact source-validated input002")
    require(tuple(sorted(packet["scopes"])) == tuple(sorted(SCOPES)), "twelve exact reference scopes required")
    history = inputs.load_history(root)
    require(history["projection_bundle_digest"] == PROJECTION_DIGEST, "unknown historical projection")
    return packet, history


def case_id(case):
    return case.get("view_id", case.get("probe_id", case["task"]["core_id"]))


def proof_roles(case):
    """Exact authored proof/negative role inventory; no acceptance inference."""
    task = validate_task(case["task"])
    inputs.validate_pair(case["task_pair"])
    require(task == case["task_pair"]["runtime_task"], "case runtime task differs from its pair")
    root = task["root_id"]
    require(set(case["references"]) == {node["id"] for node in task["nodes"]},
            "every fixed obligation needs its original authored reference")
    roles = [{"role": "reference:" + key, "node_id": key, "proof": proof, "negative": False}
             for key, proof in case["references"].items()]
    roles += [{"role": "control:" + key, "node_id": root, "proof": proof, "negative": False}
              for key, proof in case.get("controls", {}).items()]
    roles += [{"role": "negative:" + key, "node_id": root, "proof": proof, "negative": True}
              for key, proof in case.get("negative_controls", {}).items()]
    if "wrong_reference" in case:
        wrong = case["wrong_reference"]
        roles.append({"role": "negative:wrong_reference", "node_id": wrong["node_id"],
                      "proof": wrong["proof"], "negative": True})
    expected = {node["id"]: set() for node in task["nodes"]}
    for role in roles:
        require(role["node_id"] in expected and isinstance(role["proof"], str)
                and 0 < len(role["proof"]) <= 16000, "invalid authored proof role")
        expected[role["node_id"]].add(proof_sha(role["proof"]))
    require(set(case["allowed_proofs"]) == set(expected)
            and all({proof_sha(p) for p in case["allowed_proofs"][key]} == values
                    for key, values in expected.items()), "allowlist must equal the exact authored role inventory")
    return roles


def prepare_proof_variant(case, replacements):
    """Prepare an UNAPPROVED proof successor; task/negative controls are immutable.

    Each replacement names one positive role and its exact original proof hash.
    This function cannot approve a proof or a review.  Its output is an explicit
    pending version requiring independent review AND fresh actual replay.
    """
    original_roles = proof_roles(case)
    by_role = {row["role"]: row for row in original_roles}
    require(isinstance(replacements, list) and len({r["role"] for r in replacements}) == len(replacements),
            "unique proof replacement roles required")
    selected = deepcopy(original_roles)
    selected_by_role = {row["role"]: row for row in selected}
    for replacement in replacements:
        require(set(replacement) == {"role", "original_proof_sha256", "replacement_proof"},
                "unknown proof successor fields")
        row = by_role.get(replacement["role"])
        require(row is not None and not row["negative"], "unknown or protected negative proof role")
        proof = replacement["replacement_proof"]
        require(replacement["original_proof_sha256"] == proof_sha(row["proof"])
                and isinstance(proof, str) and 0 < len(proof) <= 16000
                and proof != row["proof"], "proof successor must bind a changed exact original proof")
        selected_by_role[row["role"]]["proof"] = proof
    allowed = {node["id"]: [] for node in case["task"]["nodes"]}
    for row in selected:
        if row["proof"] not in allowed[row["node_id"]]:
            allowed[row["node_id"]].append(row["proof"])
    return _seal({"schema_version": "qcb.pending_proof_variant.v1", "status": STATUS,
        "approved": False, "case_id": case_id(case), "task_pair": deepcopy(case["task_pair"]),
        "original_case_digest": digest(case), "original_roles": original_roles, "selected_roles": selected,
        "allowed_proofs": allowed, "replacements": deepcopy(replacements),
        "required": ["distinct content-bound proof successor review", "actual full protocol replay",
                     "preserved failed predecessor outcomes"]}, "proof_variant_digest")


def paired_course(plan, cases, catalog, graph):
    """Narrow task-hash-only derived plan; reuse every unchanged course guard."""
    from qcb_lean_course import coverage, validate_course
    by_hash = {case["task_pair"]["original_task_hash"]: case for case in cases}
    require(len(by_hash) == len(cases) == len(plan["entries"])
            and set(by_hash) == {entry["task_hash"] for entry in plan["entries"]},
            "paired course requires exact original membership")
    runtime = deepcopy(plan); original_views = {}; runtime_views = {}; pairs = []
    for original, current in zip(plan["entries"], runtime["entries"]):
        case = by_hash[original["task_hash"]]; pair = case["task_pair"]
        task = inputs.validate_pair(pair)
        require(case["task"] == task and original["task_hash"] == pair["original_task_hash"]
                and original["core_id"] == task["core_id"]
                and ("view_id" not in case or original["view_id"] == case["view_id"]),
                "original plan task hash does not match its sealed pair")
        proof_roles(case)
        original_views[original["view_id"]] = {"task": deepcopy(pair["original_task"])}
        runtime_views[original["view_id"]] = {"task": deepcopy(task)}
        current["task_hash"] = pair["runtime_task_hash"]
        pairs.append({"view_id": original["view_id"], "core_id": original["core_id"],
                      "original_task_hash": pair["original_task_hash"], "runtime_task_hash": pair["runtime_task_hash"]})
    validate_course(plan, original_views, catalog, graph)
    validate_course(runtime, runtime_views, catalog, graph)
    restored = deepcopy(runtime)
    for original, current in zip(plan["entries"], restored["entries"]):
        current["task_hash"] = original["task_hash"]
    require(restored == plan, "runtime plan changed beyond entry task_hash")
    return {"status": STATUS, "admitted": False, "original_plan_digest": digest(plan),
            "runtime_plan_digest": digest(runtime), "changed_plan_fields": ["entries/*/task_hash"],
            "task_pairs": pairs, "plan": runtime, "views": runtime_views,
            "coverage": coverage(runtime, runtime_views, catalog, graph)}


def _course_inputs(version, root, packet, history):
    """Pure projection after recorded_inputs; also used by disclosed unit data."""
    require(type(version) is int and 1 <= version <= 7, "unknown course version")
    cases = [case for scope in ("obligation-pilot", "sequential-pilot") for case in packet["scopes"][scope]["cases"]]
    cases += [case for number in range(1, version + 1)
             for case in packet["scopes"]["course-v" + str(number)]["cases"]]
    plan = _read(root, B + "tracks/lean/curriculum/course-v" + str(version) + ".json")
    frozen = _read(root, B + "manifests/release-v3/snapshot.json")
    graph = {node["id"]: node for node in frozen["nodes"]}
    return {"course_version": version, **paired_course(plan, cases, history["catalog"], graph)}


def prepare_course(version=7, *, root=R):
    """Strict source-checked pending data API, NOT a qualified course loader."""
    require(type(version) is int and 1 <= version <= 7, "unknown course version")
    packet, history = recorded_inputs(root)
    return _course_inputs(version, root, packet, history)


def export_prepared_course(course, *, split=None, mode="proof_dag", exposure="approved_interface",
                           root=R):
    """Original export algorithm; no proof references or admission flags added."""
    from qcb_lean_course import export_course
    packet, history = recorded_inputs(root)
    require(isinstance(course, dict) and course == _course_inputs(course.get("course_version"), root, packet, history),
            "prepared course is not an exact current input projection")
    graph = {n["id"]: n for n in _read(root, B + "manifests/release-v3/snapshot.json")["nodes"]}
    value = export_course(course["plan"], course["views"], history["catalog"], graph,
                          split=split, mode=mode, exposure=exposure)
    return {"status": STATUS, "admitted": False, "runtime_plan_digest": course["runtime_plan_digest"],
            "original_plan_digest": course["original_plan_digest"], "export": value}


def prepare_reader_inputs(version, *, root=R):
    """Operator-facing, non-admitting catalog/course/diagnostic/native data.

    Historical item identity wrappers MUST survive any later public projection.
    No current assessment/private qualification or published readiness is added.
    """
    _version(version)
    packet, history = recorded_inputs(root)
    result = {"version": version, "status": STATUS, "admitted": False, "current_benchmark_pass": False,
        "source_catalog_hash": inputs.association.SOURCE_CATALOG_HASH,
        "input_bundle_digest": INPUT_DIGEST, "qualification_digest": None,
        "runtime_revision": inputs.association.SOURCE_COMMIT,
        "historical_projection_digest": PROJECTION_DIGEST, "catalog": deepcopy(history["catalog"]),
        "items": deepcopy(history["items"]), "course": _course_inputs(7, root, packet, history),
        "diagnostics": deepcopy(packet["scopes"]["learning-validity"]),
        "native": deepcopy(packet["scopes"]["native-formal"]),
        "warmups": deepcopy(packet["scopes"]["fixed-pack"]),
        "historical_supplements": None, "stable": False,
        "feature_epochs": {"catalog": "HISTORICAL_UNCHANGED_CONTRACTS",
            "references": "CURRENT32_PENDING_NOT_QUALIFIED", "private_assessments": "HISTORICAL_NOT_REQUALIFIED"}}
    inputs.check_public(result)
    return result


def validate_replay_binding(task, allowed_proofs, request, replay, *, pipeline_sha256_raw,
                            seen_execution_ids, expected_status="verified"):
    """Pure artifact consistency, NOT authentication or execution/admission.

    The actual request must be retained, not fabricated from summary counters.
    Complete dependency targets/proofs are reassembled by the unchanged authored
    verifier source generator. Cross-session nonce uniqueness is caller-owned.
    Full protocol coverage and distinct review remain additional obligations.
    """
    from qcb_authored_session import AuthoredReferenceVerifier
    task = validate_task(task); nodes = {n["id"]: n for n in task["nodes"]}
    replay_fields = {"node_id", "request_hash", "execution_id", "final_replay", "proof_sha256", "source_sha256",
        "runtime_checkout_commit", "proof_inputs_sha256", "actual_lean_version", "pipeline_sha256", "exit_code",
        "status", "axioms", "failure", "elapsed_seconds", "execution_class", "isolated"}
    require(isinstance(replay, dict) and replay_fields <= set(replay)
            and set(replay) <= replay_fields | {"request_metadata", "pipeline_source_sha256_lf"},
            "complete actual replay record required")
    require(set(allowed_proofs) == set(nodes) and all(isinstance(v, list) and v for v in allowed_proofs.values()),
            "exact proof allowlist node coverage required")
    require(task["library_revision"] == inputs.association.SOURCE_COMMIT, "old or unknown replay runtime pin")
    fields = {"schema_version", "task_hash", "request_id", "node_id", "imports", "target", "universe_parameters",
              "library_revision", "proof", "dependency_order", "dependencies", "final_replay",
              "timeout_seconds", "deadline_monotonic"}
    require(set(request) == fields and request["schema_version"] == "qcb.obligation_check.v1",
            "complete actual request required")
    key = request["node_id"]
    require(key in nodes and request["task_hash"] == digest(task) and request["imports"] == task["imports"]
            and request["target"] == nodes[key]["target"]
            and request["universe_parameters"] == task.get("universe_parameters", [])
            and request["library_revision"] == task["library_revision"], "replay request/task identity drift")
    require(type(request["final_replay"]) is bool and isinstance(request["request_id"], str)
            and request["request_id"].isdigit() and all(type(request[k]) in (int, float)
            and math.isfinite(request[k]) and request[k] > 0 for k in ("timeout_seconds", "deadline_monotonic"))
            and request["timeout_seconds"] <= 300, "typed bounded request metadata required")
    require(request["proof"] in allowed_proofs[key], "unapproved selected proof")
    order = request["dependency_order"]; deps = request["dependencies"]
    require(isinstance(order, list) and len(set(order)) == len(order) and set(order) == set(deps)
            and key not in deps and set(order) <= set(nodes), "invalid supplied dependency inventory")
    ancestors = set()
    def visit(node):
        for child in nodes[node]["depends_on"]:
            if child not in ancestors:
                ancestors.add(child); visit(child)
    visit(key)
    require(set(order) <= ancestors, "extra dependency admission")
    done = set()
    for node in order:
        require(set(nodes[node]["depends_on"]) <= done, "incomplete supplied dependency AND tail")
        dep = deps[node]
        require(set(dep) == {"target", "proof", "receipt_hash", "proof_sha256"}
                and dep["target"] == nodes[node]["target"] and dep["proof"] in allowed_proofs[node]
                and dep["proof_sha256"] == proof_sha(dep["proof"])
                and isinstance(dep["receipt_hash"], str) and re.fullmatch(r"[0-9a-f]{64}", dep["receipt_hash"]),
                "dependency proof/target/receipt identity drift")
        done.add(node)
    require(isinstance(replay["execution_id"], str) and re.fullmatch(r"[0-9a-f]{32}", replay["execution_id"])
            and replay["execution_id"] not in seen_execution_ids, "fresh actual execution nonce required")
    require(replay["runtime_checkout_commit"] == task["library_revision"]
            and replay["proof_inputs_sha256"] == inputs.association.PROOF_DIGEST
            and "version 4.33.0," in replay["actual_lean_version"]
            and replay["pipeline_sha256"] == pipeline_sha256_raw
            and replay["execution_class"] == "trusted_local_authored_reference" and replay["isolated"] is False,
            "stale actual runtime/pipeline/provider context")
    require(replay["request_hash"] == digest(request) and replay["proof_sha256"] == proof_sha(request["proof"])
            and replay["node_id"] == key and type(replay["final_replay"]) is bool
            and replay["final_replay"] is request["final_replay"], "proof/request/final evidence mismatch")
    context = SimpleNamespace(task=task, nodes=nodes,
        allowlist={node: frozenset(proof_sha(proof) for proof in proofs) for node, proofs in allowed_proofs.items()})
    source = AuthoredReferenceVerifier._source(context, request, replay["execution_id"])
    require(replay["source_sha256"] == hashlib.sha256(source.encode()).hexdigest(), "generated source hash mismatch")
    require(replay["failure"] is None and type(replay["elapsed_seconds"]) in (int, float)
            and math.isfinite(replay["elapsed_seconds"]) and replay["elapsed_seconds"] >= 0
            and isinstance(replay["axioms"], list) and all(isinstance(a, str) for a in replay["axioms"])
            and type(replay["exit_code"]) is int and replay["status"] == expected_status,
            "failed or malformed replay is not a successful observation")
    if expected_status == "verified":
        require(replay["exit_code"] == 0 and set(replay["axioms"]) <= APPROVED_AXIOMS,
                "forbidden axiom or compiler failure")
    elif expected_status == "compile_error":
        require(request["final_replay"] is False and ((replay["exit_code"] == 1 and not replay["axioms"])
                or (replay["exit_code"] == 0 and "sorryAx" in replay["axioms"]
                    and set(replay["axioms"]) <= APPROVED_AXIOMS | {"sorryAx"})),
                "negative control needs actual type/axiom rejection, not environment failure")
    else:
        raise ValueError("unknown expected replay status")
    seen_execution_ids.add(replay["execution_id"])
    return {"consistency_only": True, "authenticated_execution": False,
            "admitted": False, "request_hash": digest(request), "source_sha256": replay["source_sha256"]}


def validate_fresh_root_pair(task, allowed_proofs, observations, *, pipeline_sha256_raw, seen_execution_ids):
    """Check two bound root observations, not all case protocols or admission.

    Raw submitted and final requests/replays/replies remain required. This does
    not accept a summary 'passed' flag, prove actual execution, or substitute for
    all registered negative/control sessions and independent receipt review.
    """
    require(isinstance(observations, list) and len(observations) == 2
            and all(set(o) == {"request", "replay", "reply"} for o in observations),
            "submitted and fresh final root observations required")
    require([o["request"]["final_replay"] for o in observations] == [False, True],
            "submitted/final order or fresh final flag changed")
    require(all(o["request"]["node_id"] == task["root_id"] for o in observations)
            and observations[0]["request"]["proof"] == observations[1]["request"]["proof"]
            and observations[0]["request"]["dependencies"] == observations[1]["request"]["dependencies"]
            and observations[0]["request"]["dependency_order"] == observations[1]["request"]["dependency_order"],
            "final root must replay the same proof and supplied dependency receipts")
    checked_ids = set(seen_execution_ids)
    for observation in observations:
        request, replay, reply = (observation[k] for k in ("request", "replay", "reply"))
        validate_replay_binding(task, allowed_proofs, request, replay, pipeline_sha256_raw=pipeline_sha256_raw,
                                seen_execution_ids=checked_ids)
        require(isinstance(reply, dict) and reply.get("kernel_checked") is True
                and reply.get("failure_class") is None
                and all(reply.get(k) == replay[k] for k in ("request_hash", "proof_sha256", "execution_id",
                                                           "status", "axioms", "execution_class", "isolated")),
                "root reply lacks actual bound kernel-check evidence")
    seen_execution_ids.update(checked_ids)
    return {"consistency_only": True, "authenticated_execution": False, "admitted": False,
            "root_task_hash": digest(task), "execution_ids": [o["replay"]["execution_id"] for o in observations]}


def _case_requirement(case):
    roles = proof_roles(case)
    return {"case_id": case_id(case), "core_id": case["task"]["core_id"],
        "original_task_hash": case["task_pair"]["original_task_hash"],
        "runtime_task_hash": case["task_pair"]["runtime_task_hash"],
        "original_case_digest": digest(case), "task_node_ids": [n["id"] for n in case["task"]["nodes"]],
        "root_id": case["task"]["root_id"], "supplied_and_tails": {n["id"]: n["depends_on"] for n in case["task"]["nodes"]},
        "roles": [{k: v for k, v in row.items() if k != "proof"} | {"proof_sha256": proof_sha(row["proof"])} for row in roles],
        "allowlist_sha256": {key: [proof_sha(p) for p in values] for key, values in case["allowed_proofs"].items()},
        "required_protocols": ["supplied_dag_submit_and_distinct_fresh_final", "every_registered_whole_root_control",
                               "every_registered_negative_role_in_exact_role_inventory",
                               "original_ordered_node_and_proof_accounting", "all_repair_attempts_retained"],
        "actual_reference_receipt": None, "proof_successor_review": None}


def build_requirements(version, *, root=R):
    _version(version); root = Path(root).resolve()
    packet, history = recorded_inputs(root)
    scopes = {}
    for scope in SCOPES:
        value = packet["scopes"][scope]
        if value["kind"] == "authored_reference_cases":
            scopes[scope] = {"kind": value["kind"], "scope_input_digest": digest(value),
                             "cases": [_case_requirement(case) for case in value["cases"]]}
        else:
            scopes[scope] = {"kind": value["kind"], "scope_input_digest": digest(value),
                             "actual_reference_receipt": None}
    courses = {"course-v" + str(n): _course_inputs(n, root, packet, history) for n in range(1, 8)}
    native = packet["scopes"]["native-formal"]
    fixed = packet["scopes"]["fixed-pack"]
    require(len(courses["course-v7"]["task_pairs"]) == 29, "exact cumulative course membership changed")
    # 25 newly added cohort tasks + 4 original pilot views = 29 cumulative
    # course-v7 tasks. The same four pilots remain in every cumulative plan.
    require(sum(len(packet["scopes"][scope]["cases"]) for scope in SCOPES[:9]) == 29
            and len(packet["scopes"]["learning-validity"]["cases"]) == 16,
            "authored batch or diagnostic membership changed")
    return _seal({"schema_version": "qcb.current_release_requirements.v1", "version": version,
        "stage": "NON_ADMITTING_PREPARATION_001", "status": STATUS, "admitted": False,
        "source_catalog_hash": inputs.association.SOURCE_CATALOG_HASH,
        "historical_source_commit": inputs.association.OLD_COMMIT,
        "runtime_revision": inputs.association.SOURCE_COMMIT, "proof_inputs_sha256": inputs.association.PROOF_DIGEST,
        "runtime_association_digest": inputs.PREPARATION_DIGEST, "input_bundle_digest": INPUT_DIGEST,
        "historical_projection_digest": PROJECTION_DIGEST, "reference_scopes": scopes,
        "course_plan_pairs": {key: {k: value[k] for k in ("original_plan_digest", "runtime_plan_digest", "task_pairs")}
                              for key, value in courses.items()},
        "native_view_ids": [view["view_id"] for view in native["batch"]["views"]],
        "native_blind_packet_digest": digest(native["literal_blind_packet"]),
        "native_locator_digest": digest(native["batch"]), "warmup_keys": [item["key"] for item in fixed["warmups"]],
        "historical_supplements": {name: {"epoch": "HISTORICAL_PINNED_SOURCE_ONLY", "observation": None}
                                   for name in SUPPLEMENTS},
        "required_reviews": {name: None for name in REVIEWS},
        "feature_epochs": {"catalog": "HISTORICAL_5269_UNCHANGED_CONTRACTS",
            "course_diagnostics_native": "CURRENT32_PENDING_ACTUAL_REPLAY_AND_REVIEW",
            "sealed_assessments_and_family_profiles": "HISTORICAL_NOT_CURRENT_PRIVATE_QUALIFICATION"},
        "readiness": {"stable": False, "original_conditions_required": ["content_bound_second_pass",
            "reader_withdrawals_resolved", "rendered_browser_checks", "cross_cohort_semantic_reconciliation",
            "shared_view_admission"], "current_browser_receipt": None},
        "local_provider_check_performed": False, "repository_gate_replayed": False,
        "validation_class": "RECORDED_INPUT_SOURCE_CHECK_NO_EXECUTION",
        "pipeline_sha256_lf": {path: inputs.sha(inputs.association._lf(inputs.association._bytes(root, path))) for path in PIPELINE},
        "remaining_stage": "Distinct review and a separately versioned admitting implementation; no stage-one candidate can activate"},
        "requirements_digest")


def candidate(requirements):
    return _seal({"schema_version": "qcb.current_release_candidate.v1", "version": VERSION,
        "candidate_revision": 1, "status": STATUS, "admitted": False, "current_benchmark_pass": False,
        "source_catalog_hash": requirements["source_catalog_hash"],
        "runtime_association_digest": requirements["runtime_association_digest"],
        "requirements_digest": requirements["requirements_digest"], "qualification_digest": None,
        "missing": ["reference:" + name for name in SCOPES] + ["review:" + name for name in REVIEWS]
                   + ["historical-supplement:" + name for name in SUPPLEMENTS]
                   + ["separately-reviewed-admission-implementation", "publication-context-and-full-publication-gates"],
        "stable": False, "current_selection_changed": False}, "candidate_digest")


def audit_release(version, *, root=R):
    """Validate exact frozen first-stage packet; every outcome remains pending."""
    _version(version)
    expected = build_requirements(version, root=root)
    recorded = _read(root, REQUIREMENTS_FILE)
    require(recorded == expected, "current release requirements/source drift")
    value = _read(root, CANDIDATE_FILE)
    require(value == candidate(expected), "current release candidate changed or tried to admit")
    return {"status": STATUS, "admitted": False, "current_benchmark_pass": False,
            "requirements_digest": expected["requirements_digest"], "candidate_digest": value["candidate_digest"],
            "source_catalog_hash": expected["source_catalog_hash"], "qualification_digest": None,
            "validation_class": expected["validation_class"], "missing": value["missing"],
            "stable": False, "local_provider_check_performed": False, "repository_gate_replayed": False}


def load_current_release(version, *, root=R):
    audit_release(version, root=root)
    raise ValueError("current release PENDING: stage one cannot admit or publish any benchmark")
