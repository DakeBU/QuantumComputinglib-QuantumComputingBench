"""Closed-world independent coverage review of frozen evidence package001.

Not a universal runtime validator or an execution authenticator. No Lean is run.
Usage: --integration REPO --reader CLEAN_RUNTIME --work PRIVATE_WORK_ROOT
Writes only stdout; all source/package/record observations are read-only.
"""
from argparse import ArgumentParser
from collections import Counter
from contextlib import redirect_stdout, redirect_stderr
from copy import deepcopy
import gzip
import hashlib
from io import StringIO
import json
import os
from pathlib import Path, PurePosixPath
import re
import runpy
import subprocess
import sys
from types import SimpleNamespace

parser = ArgumentParser(description=__doc__)
for name in ("integration", "reader", "work"):
    parser.add_argument("--" + name, type=Path, required=True)
args = parser.parse_args()
integration, reader, work = args.integration.resolve(), args.reader.resolve(), args.work.resolve()
course, fixed, repair = (work / name for name in ("lean433-course-reference-20261201", "lean433-fresh-reference-20261201", "lean433-learning-repair-20261201"))
package = integration / "reports/lean-433-integration-20261201/fresh-reference-evidence/001"
os.environ.update(GIT_NO_LAZY_FETCH="1", GIT_OPTIONAL_LOCKS="0", PYTHONDONTWRITEBYTECODE="1")
sys.path[:0] = [str(course), str(reader / "benchmarks/quantumcomputingbench/src"), str(reader / "website/scripts")]
guard = {"writes": 0, "compiler_or_unapproved_processes": 0, "read_only_git_calls": 0}


def audit(event, values):
    if event == "subprocess.Popen":
        argv = values[1]
        commands = [["git", "-C", str(reader), *s] for s in (["rev-parse", "HEAD"], ["status", "--porcelain", "--untracked-files=no"])]
        allowed = (isinstance(argv, (list, tuple)) and list(argv) in commands) or (isinstance(argv, str) and argv in {subprocess.list2cmdline(c) for c in commands})
        if not allowed:
            guard["compiler_or_unapproved_processes"] += 1
            raise AssertionError("No compiler or unapproved process")
        guard["read_only_git_calls"] += 1
    if event == "open":
        mode, flags = values[1:3]
        if (isinstance(mode, str) and any(c in mode for c in "wax+")) or (isinstance(flags, int) and flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND)):
            guard["writes"] += 1
            raise AssertionError("No source/run/package writes")


sys.addaudithook(audit)
from qcb_core import digest
from qcb_authored_session import AuthoredReferenceVerifier
from qcb_proof_session import SessionLimits, validate_task
from qcb_lean import evaluate_report, build_harness, APPROVED_AXIOMS
from session_integrity_v2 import audit_course_sessions_v2
from qcb_course_third import PROFILE as V3_PROFILE
from qcb_course_hamiltonian import PROFILE as V5_PROFILE
from qcb_course_linear_circuit import PROFILE as V6_PROFILE
from qcb_course_circuit_basics import PROFILE as V7_PROFILE

read = lambda p: json.loads(p.read_text(encoding="utf-8"))
h = lambda b: hashlib.sha256(b).hexdigest()
encoded = lambda x: (json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode()
index_bytes, gz = (package / "index.json").read_bytes(), (package / "evidence-corpus.json.gz").read_bytes()
assert h(index_bytes) == "1a2f73597dab3fd72d644690dc42ffa941f4c40cc53ce55cab1045b657cff7fe"
assert h(gz) == "a6d3faed0709871166c6058459eda3fb1495328810bca78a0bbc207d99904eed"
index = json.loads(index_bytes); unpacked = gzip.decompress(gz); corpus = json.loads(unpacked)
assert h(unpacked) == index["corpus"]["uncompressed_sha256"] and len(unpacked) == index["corpus"]["uncompressed_bytes"]
entries, omitted = corpus["entries"], index["omitted_binary_and_raw_log_bindings"]
assert len(entries) == 436 and len(omitted) == 479 and set(entries) == set(index["original_file_bindings"])
roots = [(course, "observations/course"), (fixed, "observations/fixed-native"), (repair, "observations/proof-successors"),
         (integration, "integration"), (reader, "runtime-source"), (work, "private-work")]
replacements = sorted([(s, "<" + label + ">") for path, label in roots for s in (str(path), path.as_posix())], key=lambda p: len(p[0]), reverse=True)
prefix = re.compile(r"(?i)(?<![A-Za-z0-9_])[A-Z]:[\\/](?:[^\\/\r\n\"'<>]+[\\/])*")


def neutral_text(value):
    for path, token in replacements:
        value = value.replace(path, token)
    return prefix.sub("<local-path>/", value)


def neutral(value):
    if isinstance(value, dict):
        converted = {neutral_text(k): neutral(v) for k, v in value.items()}
        assert len(converted) == len(value), "neutralized key collision"
        return converted
    if isinstance(value, list):
        return [neutral(v) for v in value]
    return neutral_text(value) if isinstance(value, str) else value


def locate(name):
    p = PurePosixPath(name)
    assert not p.is_absolute() and p.as_posix() == name and not {".", ".."} & set(p.parts)
    for root, label in roots:
        if name.startswith(label + "/"):
            result = root / name[len(label) + 1:]
            assert result.resolve().is_relative_to(root.resolve())
            return result
    raise AssertionError("unknown source locator")


def raw_hashes(path):
    raw_hash, lf_hash, size, tail = hashlib.sha256(), hashlib.sha256(), 0, b""
    with path.open("rb") as file:
        while chunk := file.read(1024 * 1024):
            raw_hash.update(chunk); size += len(chunk); value = tail + chunk
            if value.endswith(b"\r"):
                value, tail = value[:-1], b"\r"
            else:
                tail = b""
            lf_hash.update(value.replace(b"\r\n", b"\n"))
    lf_hash.update(tail)
    return {"original_sha256_bytes": raw_hash.hexdigest(), "original_sha256_lf": lf_hash.hexdigest(), "original_bytes": size}


before = {}; changed_paths = 0; original_bytes = 0
for name, row in {**entries, **omitted}.items():
    path = locate(name); observed = raw_hashes(path); before[name] = observed
    assert all(row[k] == value for k, value in observed.items())
    assert row["source_locator"] == name
    original_bytes += observed["original_bytes"]
    if name in entries:
        assert {k: v for k, v in row.items() if k != "content"} == index["original_file_bindings"][name]
        original_text = path.read_bytes().decode("utf-8-sig")
        value = json.loads(original_text) if path.suffix.lower() == ".json" else original_text
        projected = neutral(value)
        assert projected == row["content"] and (projected != value) is row["path_neutralization_applied"], name
        assert h(encoded(projected)) == row["content_sha256_canonical"]
        changed_paths += int(projected != value)
    else:
        assert row["content_omitted"] is True
assert h((course / "package_public_evidence.py").read_bytes()) == index["packager_sha256"]
assert not index["qa_qualified"] and not index["benchmark_admitted"]

def data(locator):
    return read(locate(locator))


def run_cli(path, argv):
    out, err = StringIO(), StringIO()
    original_argv = sys.argv
    try:
        sys.argv = [path.name, *map(str, argv)]
        with redirect_stdout(out), redirect_stderr(err):
            runpy.run_path(str(path), run_name="__main__")
    finally:
        sys.argv = original_argv
    assert not err.getvalue()
    return json.loads(out.getvalue())


packet = read(integration / "benchmarks/quantumcomputingbench/manifests/runtime-lean433-v1/inputs/reference-inputs-002.json")
assert packet["input_bundle_digest"] == "dfb72782525b58552eeefa98c2dd6b9dde4f01f86a096cfd9baca73d39bc49bd"
original_scopes = {s["scope"]: s for s in index["scopes"]}
aliases = {name: name for name in (*["course-v" + str(n) for n in range(1, 8)], "obligation-pilot", "sequential-pilot", "learning-validity")}
aliases.update({"legacy-warmup": "fixed-pack", "native-v1": "native-formal"})
assert set(original_scopes) == set(aliases) and len(index["scopes"]) == 12
shared = data("observations/course/run-001/public/manifest.json")
assert shared["status"] == "diagnostic_partial"
original_statuses = {row["cohort"]: row["status"] for row in shared["cohorts"]}
assert all(original_statuses[x] == "diagnostic_failed" for x in ("course-v1", "course-v2", "course-v4"))
assert data("observations/course/learning-run-001/public/manifest.json")["status"] == "diagnostic_partial"
scopes, seen_nonces = {}, set()


def collect_nonces(raw):
    values = [r["execution_id"] for s in raw for r in s["replays"]]
    assert len(values) == len(set(values)) and not seen_nonces.intersection(values)
    seen_nonces.update(values)


for label in ("course-v1", "course-v2", "course-v4", "learning-validity"):
    selection = original_scopes[label]
    result = run_cli(course / "validate_full_corrected_v2.py", ["--root", reader, "--run", locate(selection["selected_run"] + "/public/manifest.json").parents[1], "--no-write"])
    assert result["integrity_checks_passed"] is True and result["no_write"] is True
    manifest = data(selection["manifest"]); raw = data(selection["raw_sessions"])
    receipt = data(selection["additive_integrity_v2"])
    assert receipt["actual_raw_session_hashes"]["sha256_bytes"] == before[selection["raw_sessions"]]["original_sha256_bytes"]
    assert manifest["execution_status"] == "full_corrected_diagnostic_passed" and manifest["qa_qualified"] is False
    collect_nonces(raw)
    scopes[label] = {"canonical_scope": aliases[label], "source": selection["manifest"], "case_count": 16 if label == "learning-validity" else {"course-v1":5,"course-v2":4,"course-v4":3}[label],
        "recorded_native_executions": result["native_executions"], "schema": "corrected full cohort over original strict authored APIs",
        "execution_class": "trusted_local_authored_reference", "temporal_requests_reconstructed": label == "learning-validity", "old_predecessor_still_failed": True}
assert sum(scopes[s]["recorded_native_executions"] for s in scopes) == 144

profiles = {"course-v3": V3_PROFILE, "course-v5": V5_PROFILE, "course-v6": V6_PROFILE, "course-v7": V7_PROFILE}
for label, profile in profiles.items():
    selection = original_scopes[label]; cases, actual, raw = (data(selection[k]) for k in ("runtime_input", "actual_api_result", "raw_sessions"))
    old = data(selection["original_task_input"])
    expected_cases = {c["task"]["core_id"]: c for c in packet["scopes"][label]["cases"]}
    assert original_statuses[label] == "diagnostic_passed" and actual["passed"] is True
    for original, case in zip(old, cases, strict=True):
        altered = deepcopy(original); altered["task"]["library_revision"] = index["runtime_revision"]; assert altered == case
        expected = expected_cases[case["task"]["core_id"]]
        assert all(case[k] == expected[k] for k in ("task", "references", "controls", "negative_controls", "allowed_proofs"))
    assert actual["authored_reference_profile"] == profile
    # Original check_references consumed the in-memory fixture dictionaries;
    # diagnostic JSON serialization sorted object keys only AFTER that. Restore
    # the frozen fixture's negative-role iteration order for action comparison,
    # not a different proof/task or a purported universal schema substitution.
    fixture_names = {"course-v3":"graph-course-v3.json", "course-v5":"graph-course-hamiltonian-v1.json",
                     "course-v6":"graph-course-linear-circuit-v1.json", "course-v7":"graph-course-circuit-basics-v1.json"}
    fixture = read(reader / "benchmarks/quantumcomputingbench/tracks/lean/fixtures" / fixture_names[label])
    fixture_cases = {c["task"]["core_id"]:c for c in fixture["cases"]}
    action_cases = deepcopy(cases)
    for case in action_cases:
        roles = fixture_cases[case["task"]["core_id"]]["negative_controls"]
        assert roles == case["negative_controls"]
        case["negative_controls"] = deepcopy(roles)
    counts = audit_course_sessions_v2(reader, action_cases, raw, actual["results"], profile)
    collect_nonces(raw)
    scopes[label] = {"canonical_scope": label, "source": selection["actual_api_result"], "case_count": len(cases), "recorded_native_executions": counts["actual_native_executions"],
        "schema": "unchanged lean_course.check_references", "execution_class": "trusted_local_authored_reference", "temporal_requests_reconstructed": False,
        "shared_manifest_remains": "diagnostic_partial", "selected_scope_status": "diagnostic_passed", "standalone_controls_have_fresh_final": False}


def pilot_scope(label):
    selection = original_scopes[label]; actual, cases = data(selection["actual_api_result"]), data(selection["runtime_input"])
    original_cases = data(selection["original_task_input"])
    for old, current in zip(original_cases, cases, strict=True):
        paired = deepcopy(old); paired["task"]["library_revision"] = index["runtime_revision"]
        assert paired == current
    assert data(selection["raw_sessions"]) == [], "pilot sessions reside in actual API results, not outer raw accumulator"
    copy = deepcopy(actual); claimed = copy.pop("receipt_digest"); assert digest(copy) == claimed
    assert actual["passed"] is True and actual["execution_class"] == "trusted_local_authored_reference" and actual["isolated"] is False
    by_core = {c["task"]["core_id"]: c for c in cases}; expected_cases = {c["task"]["core_id"]: c for c in packet["scopes"][label]["cases"]}
    controls = ("library_application", "constructed_whole_root", "provided_dag_repair") if label == "obligation-pilot" else ("library_control", "constructed_whole_root", "provided_dag_repair")
    sessions = actual["results"]
    assert Counter((s["session"]["core_id"], s["condition"]) for s in sessions) == Counter((c, n) for c in by_core for n in controls)
    count, negatives = 0, 0
    for saved in sessions:
        report, replays = saved["session"], saved["replays"]; case = by_core[report["core_id"]]; task = validate_task(case["task"])
        other = expected_cases[task["core_id"]]
        assert all(case[k] == other[k] for k in ("task", "references", "controls", "allowed_proofs"))
        assert all(case["wrong_reference"][k] == other["wrong_reference"][k] for k in ("node_id", "proof"))
        assert saved["checks_passed"] is True and all(saved["checks"])
        condition = saved["condition"]; is_dag = condition == "provided_dag_repair"
        assert report["task_hash"] == digest(task) and report["mode"] == ("proof_dag" if is_dag else "root_only")
        assert report["formal_root_checked"] is True and report["protocol_complete"] is True and report["exposure"] == "approved_interface"
        assert report["limits"] == vars(SessionLimits(wall_seconds=300))
        expected = []
        if is_dag:
            query = ("sqrt sum" if task["core_id"] == "qcb-core-sp-005" else "det updateRow") if label == "obligation-pilot" else "Matrix"
            expected.append(("search", None, query))
            if label == "obligation-pilot":
                expected += [("submit", case["wrong_reference"]["node_id"], case["wrong_reference"]["proof"]), ("explain", None, "Authored smoke only; semantic response not evaluated.")]
            pending = {n["id"]: n for n in task["nodes"]}; done = set()
            while pending:
                for node in [n for n in pending.values() if set(n["depends_on"]) <= done]:
                    if label == "sequential-pilot" and node["id"] == case["wrong_reference"]["node_id"]:
                        expected.append(("submit", node["id"], case["wrong_reference"]["proof"]))
                    expected.append(("submit", node["id"], case["references"][node["id"]])); done.add(node["id"]); del pending[node["id"]]
        else:
            expected.append(("submit", task["root_id"], case["controls"][condition]))
        expected.append(("finish", None, None))
        events = report["events"]
        assert [(e["action"]["kind"], e["action"].get("node_id"), e["action"].get("proof", e["action"].get("query", e["action"].get("answer")))) for e in events] == expected
        nodes = {n["id"]: n for n in task["nodes"]}; accepted = {}; replay_index = 0
        context = SimpleNamespace(task=task, nodes=nodes, allowlist={k:frozenset(hashlib.sha256(p.encode()).hexdigest() for p in v) for k,v in case["allowed_proofs"].items()})
        for event in events:
            action, response = event["action"], event["response"]
            if action["kind"] == "search":
                assert response["status"] == "returned"; continue
            if action["kind"] == "explain":
                assert response["semantic_score"] is None; continue
            final = action["kind"] == "finish"; node = task["root_id"] if final else action["node_id"]
            proof = accepted[task["root_id"]] if final else action["proof"]
            evidence = response["final_replay" if final else "evidence"]; replay = replays[replay_index]; replay_index += 1
            assert replay["node_id"] == node and type(replay["final_replay"]) is bool and replay["final_replay"] is final
            assert replay["pipeline_sha256"] == h((reader / "benchmarks/quantumcomputingbench/src/qcb_authored_session.py").read_bytes())
            assert replay["runtime_checkout_commit"] == task["library_revision"] == index["runtime_revision"] and replay["proof_inputs_sha256"] == index["proof_inputs_sha256"]
            assert replay["execution_class"] == evidence["execution_class"] == "trusted_local_authored_reference" and replay["isolated"] is evidence["isolated"] is False and replay["failure"] is None
            assert all(replay[k] == evidence[k] for k in ("request_hash","proof_sha256","execution_id","status","axioms"))
            order = []
            def ancestors(key):
                for dep in nodes[key]["depends_on"]:
                    if dep in accepted and dep not in order:
                        ancestors(dep); order.append(dep)
            ancestors(node)
            generated = AuthoredReferenceVerifier._source(context, {"target":nodes[node]["target"], "proof":proof, "dependency_order":order, "dependencies":{k:{"target":nodes[k]["target"],"proof":accepted[k]} for k in order}}, replay["execution_id"])
            assert h(generated.encode()) == replay["source_sha256"] and h(proof.encode()) == replay["proof_sha256"]
            evaluated = evaluate_report(replay["exit_code"], evidence["diagnostics"], "", replay["execution_id"])
            wrong = proof == case["wrong_reference"]["proof"]
            assert evidence["status"] == ("compile_error" if wrong else "verified") and evidence["kernel_checked"] is (not wrong)
            assert evaluated["status"] == ("rejected" if wrong else "certified") and set(replay["axioms"]) <= APPROVED_AXIOMS
            if wrong: negatives += 1
            elif not final: accepted[node] = proof
            count += 1
        assert replay_index == len(replays) and report["final_replay"]["execution_id"] != replays[-2]["execution_id"]
        assert report["metrics"]["verifier_calls"] == len(replays)
    collect_nonces(sessions)
    return {"canonical_scope":label,"source":selection["actual_api_result"],"case_count":len(cases),"sessions":len(sessions),"recorded_native_executions":count,"wrong_target_controls":negatives,
            "schema":"unchanged pilot API including search/explain where registered and fresh final for all three conditions","execution_class":"trusted_local_authored_reference","temporal_requests_reconstructed":False,"authoritative_sessions_in_actual_api_results":True,"shared_manifest_remains":"diagnostic_partial"}


for label in ("obligation-pilot", "sequential-pilot"):
    scopes[label] = pilot_scope(label)

fixed_run = fixed / "run-004"; fixed_receipt = read(fixed_run / "receipt.json")
native_check = run_cli(fixed / "validate_observation.py", ["--root", reader, "--run", fixed_run])
assert native_check["integrity_checks_passed"] is True
assert len(fixed_receipt["providers"]) == 5 and len(fixed_receipt["inherited_project_providers"]) == 137
assert all(p["compiled_in_this_run"] is False and p["compile_observation_run"] == "run-003" for p in fixed_receipt["providers"])
assert all(p["fresh_compile_claimed"] is False for p in fixed_receipt["inherited_project_providers"])
sys.path.insert(0, str(fixed))
from fresh_reference_probe import audit_source, PACK_ROOTS
native_cases = packet["scopes"]["native-formal"]["batch"]["views"]
warmups = packet["scopes"]["fixed-pack"]["warmups"]
assert {v["id"] for v in fixed_receipt["views"] if v["group"] == "native_v1"} == {v["view_id"] for v in native_cases}
assert {v["id"] for v in fixed_receipt["views"] if v["group"] == "legacy_warmup_formal"} == {v["key"] for v in warmups}
for number, view in enumerate(fixed_receipt["views"]):
    candidate = next(v for v in native_cases if v["view_id"] == view["id"]) if view["group"] == "native_v1" else next(v for v in warmups if v["key"] == view["id"])["formal"]
    context = candidate.get("formal_context", {"imports":candidate.get("imports"),"target":candidate.get("target")})
    assert context == view["formal_context"] and candidate["reference_proof"] == view["reference_proof"]
    source, root_name = build_harness(view, view["reference_proof"], "freshReference20261201_" + str(number))
    assert (fixed_run / view["harness"]).read_text() == source + audit_source([root_name, view["reference_proof"].removeprefix("by exact ")])
assert h((fixed_run / "harnesses/ReferenceChecks.lean").read_bytes()) == packet["scopes"]["fixed-pack"]["source_sha256_lf"]
assert set(fixed_receipt["fixed_pack"]["expected_roots"]) == {"QuantumComputingBench.ReferenceChecks." + n for n in PACK_ROOTS}
for label, group in (("legacy-warmup", "legacy_warmup_formal"), ("native-v1", "native_v1")):
    selected = [v for v in fixed_receipt["views"] if v["group"] == group]
    scopes[label] = {"canonical_scope":aliases[label],"source":original_scopes[label]["manifest"],"formal_views":len(selected),"fixed_roots":16 if label=="legacy-warmup" else 0,
        "positive_diagnostic_views":3,"negative_type_axiom_controls":6,"execution_class":"trusted_local_fixed_reference_diagnostic","strict_clean_authored_runtime_claimed":False,
        "own_provider_compilations":5,"own_provider_results_reused_from":"run-003","own_providers_freshly_compiled_in_run004":0,"inherited_project_providers_not_fresh":137,"source_pin":fixed_receipt["source_commit"]}

# Exact final11 proof-only versions vs input002; no theorem target or pairing drift.
repairs = data(index["proof_successor_packet"]); assert len(repairs["repairs"]) == 11
expected = deepcopy(packet)
base_cases = {c["task"]["core_id"]: c for s in expected["scopes"].values() for c in s.get("cases",[])}
for change in repairs["repairs"]:
    case = base_cases[change["runtime_task"]["core_id"]]; assert case["task"] == change["runtime_task"] and digest(case["task"]) == change["runtime_task_hash"] and not change["changed_task_fields"]
    category,key = change["category"],change["key"]; old,new = change["original_proof"],change["candidate_proof"]
    assert case[category][key] == old and h(old.encode()) == change["original_proof_sha256"] and h(new.encode()) == change["candidate_proof_sha256"]
    case[category][key] = new; node = key if category == "references" else case["task"]["root_id"]
    assert case["allowed_proofs"][node].count(old) == 1
    case["allowed_proofs"][node] = [new if p==old else p for p in case["allowed_proofs"][node]]
for label in ("course-v1", "course-v2", "course-v4"):
    cases = data(original_scopes[label]["runtime_input"])
    assert all(all(c[k] == base_cases[c["task"]["core_id"]][k] for k in ("task","references","controls","negative_controls","allowed_proofs")) for c in cases)
static_path = "integration/reviews/lean-433-integration-20261201/reference-compatibility/004-static/receipt.json"
assert before[static_path]["original_sha256_bytes"] == "a747182c172d6ce06f5e3ef18b88ce1bc8cf850c228fd8dd951724080467fc48"
assert data(static_path)["candidate_repairs_sha256_raw"] == before[index["proof_successor_packet"]]["original_sha256_bytes"]
assert len(scopes) == 12 and set(scopes) == set(aliases)
after = {name:raw_hashes(locate(name)) for name in before}; assert before == after
assert (package/"index.json").read_bytes() == index_bytes and (package/"evidence-corpus.json.gz").read_bytes() == gz
assert guard["writes"] == guard["compiler_or_unapproved_processes"] == 0
print(json.dumps({"reviewer_identity":"agent-task:recorded-reference-coverage-review","index_sha256_raw":h(index_bytes),"corpus_sha256_raw":h(gz),"uncompressed_sha256":h(unpacked),
    "transport":{"entries_verified":len(entries),"omitted_hash_bindings_verified_against_originals":len(omitted),"original_bytes_hashed":original_bytes,"path_neutralized_entries":changed_paths,"all_originals_and_package_unchanged":True,"raw_bindings_map_digest":digest(before)},
    "scopes":scopes,"scope_aliases":aliases,"corrected_four_recorded_executions":144,"strict_selected_execution_nonces_globally_unique":len(seen_nonces),
    "shared_original_status":"diagnostic_partial","original_scope_statuses":original_statuses,"original_learning_status":"diagnostic_partial",
    "all11_proof_task_pairs_match002_and_static_review":True,"static_review_receipt_sha256":"a747182c172d6ce06f5e3ef18b88ce1bc8cf850c228fd8dd951724080467fc48",
    "native_fixed_source_and_provider_diagnostic_check":native_check,"guards":guard,"Lean_executed":False,"originals_modified":False,"execution_authenticated":False,
    "course_temporal_requests_reconstructed":False,"learning_temporal_requests_reconstructed":38,"admitted":False,"qa_qualified":False},indent=2))
