"""Explicit, fail-closed qualification of the frozen Lean4.33 benchmark epoch.

This is a recorded-evidence admission, not a compiler/provider replay or an
authenticated experiment. Latest-library publication has a SEPARATE gate.
Old pending packets, canonical questions, scoring and validators are untouched.
"""
from __future__ import annotations
from collections import Counter
from copy import deepcopy
import gzip
import hashlib
import json
from pathlib import Path
import re
import subprocess
import stat

from qcb_core import digest, read_json
from qcb_proof_session import APPROVED_AXIOMS, ProofSession, proof_sha
import qcb_current_release as preparation
import qcb_runtime_inputs as inputs

R, B = inputs.R, inputs.B
VERSION = preparation.VERSION
RUNTIME = inputs.association.SOURCE_COMMIT
HISTORICAL = inputs.association.OLD_COMMIT
PROOF = inputs.association.PROOF_DIGEST
AUTHOR = "agent-task:lean433-current-qa-map"
H = "reports/lean-433-migration/c413-current-main/historical-supplements/"
E = "reports/lean-433-integration-20261201/fresh-reference-evidence/001/"
P = "reports/lean-433-migration/c413-current-main/reference-repairs/complete-successors/003/"
FINAL_REVIEW = "reviews/lean-433-integration-20261201/current-runtime-admission/receipt.json"
COVERAGE_REVIEW = "reviews/lean-433-integration-20261201/recorded-reference-coverage/receipt.json"
PIPELINE = (B + "src/qcb_current_admission.py", B + "scripts/current_bench.py", B + "tests/test_current_admission.py")
PINS = {
    E + "index.json": "1a2f73597dab3fd72d644690dc42ffa941f4c40cc53ce55cab1045b657cff7fe",
    E + "evidence-corpus.json.gz": "a6d3faed0709871166c6058459eda3fb1495328810bca78a0bbc207d99904eed",
    H + "freeze-001.json": "2ac224f1339699bc71986f54e982615d48ac6e842f78e441ed12d69423195190",
    B + "manifests/runtime-lean433-v1/preparation-002.json": "f0376eb8355e17884e8a38fda2371f1ccf55650821c17baebc050f05a6a7f48e",
    B + "manifests/runtime-lean433-v1/inputs/reference-inputs-002.json": "6f6439188acb8d07d9f764b3f8908588c7d483edf5868fb6187ac1adcc11a15f",
    B + "manifests/runtime-lean433-v1/release/requirements-001.json": "af91273032f98adc87bf29fb30dacf53bb1152d10d6f93a9e4256a96a33bcd7b",
    B + "manifests/runtime-lean433-v1/release/candidate-001.json": "c5f1e68de309fa96bc633db3df0b9dd2fdfcb5a10f0204298fd8f14758facf4b",
    P + "repairs.json": "de9fd27e9eaa17d6a98f40b389677893a81ea4999ad55a4e4debb4670e690763",
    P + "candidate-inputs.json": "4019c2616ba98b4f4de443070e0a37c21b654b5c9a561ed422d81b3896489de0",
    "reviews/lean-433-integration-20261201/source-association/002/receipt.json": "b5ba27e74c81a2dd0644747e3fbcec64cc9bb18e452a34bd49614cc5d8b6eacb",
    "reviews/lean-433-integration-20261201/runtime-preparation-002/receipt.json": "81bbbbb8054773ce800f9f4e509e51d6cbd6808ef3f9e829b506e0a8bd112793",
    "reviews/lean-433-integration-20261201/runtime-inputs-002/receipt.json": "380f8b10f75e40c87fc78c2846be04069448ba59c3746cbea624a108ee46aa64",
    "reviews/lean-433-integration-20261201/current-release-preparation/receipt.json": "ce9f8ef076dee888f1c46e01eb8f644ad6356ced4fb9d2f7aa120534598cfbbd",
    "reviews/lean-433-integration-20261201/reference-compatibility/004-static/receipt.json": "a747182c172d6ce06f5e3ef18b88ce1bc8cf850c228fd8dd951724080467fc48",
    "reviews/lean-433-integration-20261201/corrected-reference-driver/additive-validator-v2/receipt.json": "48d8c6d70e958c089ef297f7054730b8b8e434e5fe0a69d9f649e8a2df881d44",
    "reviews/lean-433-integration-20261201/historical-supplements/001/receipt.json": "45875a2c91ff6a7b22c9725d0037efac0c5ef6605af2c97954fe0ba69bee34ca",
    COVERAGE_REVIEW: "b5c0a07c3193e7405ce75a6ce439f3171d5088ae5cd1d77aa1981aa561996ee7",
}
SCOPE_MAP = {"legacy-warmup": "fixed-pack", "native-v1": "native-formal",
             **{name: name for name in preparation.SCOPES if name not in {"fixed-pack", "native-formal"}}}
_TOKEN = object()
FIXED_ROOTS = {"QuantumComputingBench.ReferenceChecks." + name for name in (
    "ryZero", "halfAngle", "flipInvolution", "planeDet", "resourceWitness", "disjointDemandNotMax", "zeroSplit",
    "sparseNonnegative", "sparseHasZero", "sparsePositiveMass", "sparseNotStrictlyPositive", "sparsePrepared",
    "oracleAbstractGate", "oracleResourceTuple", "addressWidth", "addressBoundary")}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def _path(root, relative):
    require(isinstance(relative, str) and relative and "\\" not in relative and ":" not in relative
            and not relative.startswith("/") and all(part not in {"", ".", ".."} for part in relative.split("/")),
            "noncanonical admission artifact path")
    root = Path(root).resolve()
    path = root.joinpath(*relative.split("/"))
    require(path.resolve().is_relative_to(root), "admission artifact escapes release root")
    for node in [path, *path.parents]:
        if node == root:
            break
        require(not node.is_symlink() and not (node.exists() and getattr(node.stat(), "st_file_attributes", 0)
                & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)), "admission symlink/reparse ancestry forbidden")
    return path


def _bytes(root, relative):
    path = _path(root, relative)
    require(path.is_file(), "required admission artifact unavailable: " + relative)
    return path.read_bytes()


def _json(root, relative):
    return json.loads(_bytes(root, relative))


def _pinned(root, relative, expected):
    raw = _bytes(root, relative)
    require(sha(raw) == expected, "fixed admission artifact changed: " + relative)
    return raw


def _git_blobs(root, paths):
    """Read explicit immutable runtime objects, NEVER latest-proof fallback."""
    import os
    paths = sorted(set(paths))
    for path in paths:
        require(isinstance(path, str) and path and "\\" not in path and ":" not in path
                and not path.startswith("/") and all(part not in {"", ".", ".."} for part in path.split("/"))
                and "\n" not in path and "\r" not in path, "unsafe runtime object locator")
    env = dict(os.environ); env["GIT_NO_LAZY_FETCH"] = "1"; env["GIT_OPTIONAL_LOCKS"] = "0"
    process = subprocess.run(["git", "-C", str(root), "cat-file", "--batch"],
        input="".join(RUNTIME + ":" + path + "\n" for path in paths).encode(),
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, timeout=90, check=False)
    require(process.returncode == 0, "pinned runtime Git objects unavailable")
    output = process.stdout; position = 0; result = {}
    for path in paths:
        end = output.find(b"\n", position); header = output[position:end].split()
        require(end >= position and len(header) == 3 and header[1] == b"blob", "required runtime blob missing: " + path)
        size = int(header[2]); position = end + 1
        result[path] = output[position:position + size]; position += size
        require(output[position:position + 1] == b"\n", "malformed runtime object stream")
        position += 1
    require(position == len(output), "extra runtime object stream data")
    return result


def validate_runtime_objects(context, blobs):
    """Pinned Git source identity; raw execution/provider observations stay recorded."""
    require(len(context["sources"]) == 207 and set(blobs) >= set(context["sources"]), "complete runtime207 source context required")
    hashes = {}
    for path, record in context["sources"].items():
        hashes[path] = sha(blobs[path].replace(b"\r\n", b"\n"))
        require(hashes[path] == record["sha256_lf"], "pinned runtime source drift: " + path)
    require(sha(json.dumps(hashes, sort_keys=True, separators=(",", ":")).encode()) == PROOF
            == context["proof_inputs_sha256"], "pinned proof-input digest differs")
    modules = sorted(path[:-5].replace("/", ".") for path in hashes
                     if path.endswith(".lean") and path.split("/")[0] in {"QuantumBlockEncoding", "ABEISTests"})
    require(modules == context["compiled_modules"] and len(modules) == 202, "pinned module inventory differs")
    gate = context["gate"]["record"]
    require(gate["passed"] is True and gate["commit"] == RUNTIME and gate["proofInputsSha256"] == PROOF
            and gate["compiledModules"] == modules and gate["commands"] == ["lake build", "lake build Tests"]
            and gate["leanVersion"].startswith("Lean (version 4.33.0,"), "recorded actual runtime gate differs")
    require(len(context["local_provider_sha256_raw"]) == 204 and all(re.fullmatch(r"[0-9a-f]{64}", value)
            for value in context["local_provider_sha256_raw"].values()), "complete recorded provider inventory required")


def validate_producer_bindings(root, physical, runtime_recorded, runtime_blobs):
    """Current imported producers vs recorded runtime producers, explicitly split."""
    for path, expected in physical.items():
        require(sha(_bytes(root, path).replace(b"\r\n", b"\n")) == expected,
                "frozen imported producer drift: " + path)
    for path, expected in runtime_recorded.items():
        require(sha(runtime_blobs[path].replace(b"\r\n", b"\n")) == expected,
                "recorded runtime producer drift: " + path)


def _producer_dependencies(root):
    # Parse already hard-pinned metadata without invoking any of its producer
    # helpers first. Old pending objects remain byte-identical and non-admitting.
    physical, recorded = {}, {}
    for relative in (inputs.association.MANIFEST, inputs.INPUT_FILE, preparation.REQUIREMENTS_FILE):
        packet = _json(root, relative)
        for path, expected in packet["pipeline_sha256_lf"].items():
            destination = physical if path.startswith(B) else recorded
            require(path not in destination or destination[path] == expected, "contradictory producer binding")
            destination[path] = expected
    runtime_blobs = _git_blobs(root, recorded)
    validate_producer_bindings(root, physical, recorded, runtime_blobs)
    return {"imported_release_files_sha256_lf": physical, "recorded_runtime_producer_sha256_lf": recorded,
            "runtime_producers_reexecuted": False}


def _inputs(root):
    packet = _json(root, inputs.INPUT_FILE); inputs._unseal(packet, "input_bundle_digest")
    require(packet["input_bundle_digest"] == preparation.INPUT_DIGEST and packet["input_revision"] == 2
            and set(packet["scopes"]) == set(preparation.SCOPES), "exact input002 required")
    frozen = _json(root, inputs.association.MANIFEST)
    inputs._unseal(frozen, "runtime_association_digest")
    require(frozen["runtime_association_digest"] == inputs.PREPARATION_DIGEST, "exact preparation002 required")
    require(inputs.association.protected_artifacts(root) == frozen["protected_artifacts"], "protected1267 source corpus drift")
    for path, expected in packet["pipeline_sha256_lf"].items():
        require(sha(_bytes(root, path).replace(b"\r\n", b"\n")) == expected, "reviewed input constructor changed")
    for value in packet["scopes"].values():
        for case in value.get("cases", []):
            require(case["task"] == inputs.validate_pair(case["task_pair"]), "original/current task pair differs")
            preparation.proof_roles(case)
    history = inputs.load_history(root)
    require(history["projection_bundle_digest"] == preparation.PROJECTION_DIGEST, "historical item projection changed")
    paths = set(frozen["current_context"]["sources"]) | {pair["path"] for pair in frozen["source_pairs"]}
    cohort = _json(root, B + "tracks/lean/learning-validity/v1/cohort.json")
    paths.update(binding["path"] for binding in cohort["source_bindings"])
    blobs = _git_blobs(root, paths)
    validate_runtime_objects(frozen["current_context"], blobs)
    for pair in frozen["source_pairs"]:
        require(sha(blobs[pair["path"]].replace(b"\r\n", b"\n")) == pair["current_sha256_lf"], "reviewed source association drift")
    return packet, frozen, history, cohort, blobs


def apply_successors(packet, repair_packet):
    """Eleven EXACT positive-proof/allowlist replacements; no target/negative edits."""
    require(len(repair_packet["repairs"]) == 11, "exact eleven reviewed proof successors required")
    result = deepcopy(packet); seen = set()
    for repair in repair_packet["repairs"]:
        scope, category, key = (repair[k] for k in ("scope", "category", "key"))
        require(scope in result["scopes"] and category in {"references", "controls"}
                and repair["changed_task_fields"] == [], "unknown/protected successor role or task drift")
        matches = [case for case in result["scopes"][scope]["cases"] if case["task"] == repair["runtime_task"]]
        require(len(matches) == 1, "successor does not bind one exact runtime task")
        case = matches[0]; identity = (scope, preparation.case_id(case), category, key)
        require(identity not in seen, "duplicate proof successor")
        seen.add(identity)
        old, new = repair["original_proof"], repair["candidate_proof"]
        require(case[category][key] == old and old != new and proof_sha(old) == repair["original_proof_sha256"]
                and proof_sha(new) == repair["candidate_proof_sha256"] and digest(case["task"]) == repair["runtime_task_hash"],
                "successor original/task/proof hash mismatch")
        node = key if category == "references" else case["task"]["root_id"]
        require(case["allowed_proofs"][node].count(old) == 1, "exact original allowlist slot required")
        case[category][key] = new
        case["allowed_proofs"][node][case["allowed_proofs"][node].index(old)] = new
    require(sum(row[0] == "learning-validity" for row in seen) == 4, "exact four learning proof successors required")
    for scope in preparation.SCOPES:
        for before, after in zip(packet["scopes"][scope].get("cases", []), result["scopes"][scope].get("cases", [])):
            require(before["task"] == after["task"] and before["task_pair"] == after["task_pair"]
                    and before.get("negative_controls") == after.get("negative_controls")
                    and before.get("wrong_reference") == after.get("wrong_reference"), "protected task/control changed")
            preparation.proof_roles(after)
    return result


def _historical(root):
    frozen = _json(root, H + "freeze-001.json")
    require(frozen["current_runtime_admitted"] is False and frozen["verified_historical_components"] == 17,
            "historical supplement epoch changed")
    def payload(name, site=False):
        group = "site_payloads" if site else "components"
        directory = "site-run-002" if site else "run-004"
        record = frozen[group][name]
        value = json.loads(_pinned(root, H + directory + "/public/" + name + ".json", record["sha256_raw"]))
        require(value["historical_source_commit"] == HISTORICAL and value["current_runtime_admitted"] is False
                and value["epoch"] == "HISTORICAL_PINNED_SOURCE_NOT_CURRENT_RUNTIME"
                and value["original_payload_digest"] == record["original_payload_digest"]
                and digest(value["payload"]) == value["projection_payload_digest"] == record["projection_payload_digest"],
                "historical projection identity/epoch differs")
        return value["payload"]
    all_payloads = {name: payload(name) for name in frozen["components"]}
    site_payloads = {name: payload(name, True) for name in frozen["site_payloads"]}
    return frozen, all_payloads, site_payloads


def _corpus(root):
    index = _json(root, E + "index.json")
    raw = gzip.decompress(_bytes(root, E + "evidence-corpus.json.gz"))
    require(len(raw) == index["corpus"]["uncompressed_bytes"] and sha(raw) == index["corpus"]["uncompressed_sha256"],
            "reference transport decompression identity differs")
    entries = json.loads(raw)["entries"]
    require(len(entries) == 436 and set(entries) == set(index["original_file_bindings"]), "exact reference corpus coverage differs")
    for locator, entry in entries.items():
        require(entry["source_locator"] == locator and {k: v for k, v in entry.items() if k != "content"}
                == index["original_file_bindings"][locator]
                and sha((json.dumps(entry["content"], ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode())
                == entry["content_sha256_canonical"], "reference derivative/original binding differs")
    require(index["runtime_revision"] == RUNTIME and index["proof_inputs_sha256"] == PROOF
            and index["benchmark_admitted"] is False and index["qa_qualified"] is False
            and len(index["scopes"]) == 12 and {r["scope"] for r in index["scopes"]} == set(SCOPE_MAP),
            "exact twelve reference scopes/context required")
    return index, entries


def _content(entries, locator):
    require(locator in entries, "required reference corpus member missing: " + locator)
    return entries[locator]["content"]


def _scope_evidence(index, entries, original, selected):
    """Exact immutable scope attribution, NOT a universal raw-protocol parser.

    The separately required all12 review inspects the pinned actual protocols,
    including initial pilots/unrepaired cohorts not covered by the v2 review.
    """
    evidence = {}; nonces = set()
    for route in index["scopes"]:
        scope = SCOPE_MAP[route["scope"]]; manifest = _content(entries, route["manifest"])
        if scope in {"fixed-pack", "native-formal"}:
            require(manifest["status"] == "diagnostic_passed" and manifest["diagnostic_passed"] is True
                    and manifest["execution_class"] == "trusted_local_fixed_reference_diagnostic"
                    and manifest["proof_inputs_sha256"] == manifest["proof_inputs_sha256_after"] == PROOF
                    and manifest["benchmark_admitted"] is False and manifest["historical_reviews_relabelled"] is False,
                    "fixed/native actual diagnostic context differs")
            group = "native_v1" if scope == "native-formal" else "legacy_warmup_formal"
            views = [v for v in manifest["views"] if v["group"] == group]
            expected = selected["scopes"][scope]
            source = expected["batch"]["views"] if scope == "native-formal" else expected["warmups"]
            by_id = {v["view_id"] if scope == "native-formal" else v["key"]: v for v in source}
            require(len(views) == 3 and {v["id"] for v in views} == set(by_id), "native/warmup exact identities differ")
            for view in views:
                item = by_id[view["id"]]
                formal = item["formal_context"] if scope == "native-formal" else item["formal"]
                expected_proof = item["reference_proof"] if scope == "native-formal" else formal["reference_proof"]
                require(view["formal_context"] == {k: formal[k] for k in ("imports", "target")}
                        and view["reference_proof"] == expected_proof and view["proof_sha256"] == proof_sha(expected_proof)
                        and view["positive_diagnostic_passed"] is True and view["canonical_admitted"] is False
                        and set(view["negative_controls"]) == {"sorry", "wrong_type"}
                        and all(v["expected_rejection_observed"] is True for v in view["negative_controls"].values()),
                        "native/warmup target/proof/control scope differs")
                require(view["diagnostic_evaluator_outcome"]["status"] == "certified"
                        and set(view["diagnostic_evaluator_outcome"]["axioms"]) <= APPROVED_AXIOMS
                        and view["negative_controls"]["sorry"]["outcome"]["reason"] == "sorry_axiom"
                        and view["negative_controls"]["wrong_type"]["outcome"]["reason"] == "unproven"
                        and all(p["own_provider_selected"] is True for p in view["direct_imports"].values()),
                        "native/warmup compiler/axiom/provider controls differ")
            require(manifest["fixed_pack"]["passed"] is True and manifest["fixed_pack"]["type_audit_passed"] is True
                    and len(manifest["fixed_pack"]["type_audits"]) == 16 and manifest["ambient_type_audit_passed"] is True
                    and set(manifest["fixed_pack"]["expected_roots"]) == FIXED_ROOTS
                    and {row["name"] for row in manifest["fixed_pack"]["type_audits"]} == FIXED_ROOTS
                    and all(row["type"] and set(row["axioms"]) <= APPROVED_AXIOMS for row in manifest["fixed_pack"]["type_audits"])
                    and len(manifest["providers"]) == 5 and len(manifest["inherited_project_providers"]) == 137
                    and all(v["fresh_compile_claimed"] is False for v in manifest["inherited_project_providers"]),
                    "fixed root/provider/type inventory differs")
            evidence[scope] = {"manifest_digest": digest(manifest), "execution_class": manifest["execution_class"],
                "fresh_native_provider_results_reused_from_run003": 5, "inherited_not_fresh": 137}
            continue
        cases = selected["scopes"][scope]["cases"]
        observed = _content(entries, route["runtime_input"])
        if scope == "learning-validity":
            expected_tasks = {c["probe_id"]: c["task"] for c in cases}
            require(observed["library_revision"] == RUNTIME and len(observed["probes"]) == 16,
                    "actual learning runtime packet differs")
            from qcb_learning_validity import challenge_task
            require({p["probe_id"]: challenge_task(p, p["gold"]["decision"], snapshot_id=observed["snapshot_id"],
                    library_revision=observed["library_revision"]) for p in observed["probes"]} == expected_tasks,
                    "actual learning task/target membership differs")
            require(all(p["gold"]["reference_proof"] == next(c for c in cases if c["probe_id"] == p["probe_id"])
                        ["references"]["assessment_root"] for p in observed["probes"]), "actual learning proof successor differs")
        else:
            require(len(observed) == len(cases), "actual task case count differs")
            by_task = {digest(c["task"]): c for c in cases}
            require({digest(c["task"]) for c in observed} == set(by_task), "actual task/target membership differs")
            for case in observed:
                expected = by_task[digest(case["task"])]
                require(all(case.get(k) == expected.get(k) for k in ("references", "controls", "negative_controls", "wrong_reference", "allowed_proofs")),
                        "actual inspected proof/allowlist/control differs")
        if "additive_integrity_v2" in route:
            check = _content(entries, route["additive_integrity_v2"])
            require(check["integrity_checks_passed"] is True and check["qa_qualified"] is False
                    and check["execution_status_not_admitted"] is True
                    and check["canonical_original_tasks_and_approved_proof_only_successors_rechecked"] is True
                    and manifest["execution_status"] == "full_corrected_diagnostic_passed"
                    and manifest["runtime_revision"] == RUNTIME and manifest["runtime_clean_after"] is True,
                    "completed corrected scope/v2 integrity differs")
            result = manifest
        else:
            result = _content(entries, route["actual_api_result"])
            require(result["passed"] is True and result["library_revision"] == RUNTIME and result["proof_inputs_sha256"] == PROOF
                    and manifest["status"] == "diagnostic_partial", "selected original scope result/context differs")
        require(result.get("proof_inputs_sha256", PROOF) == PROOF, "scope proof context differs")
        raw = _content(entries, route["raw_sessions"])
        declared_raw_digest = digest(raw)
        if scope in {"obligation-pilot", "sequential-pilot"}:
            # These unchanged API entrypoints return complete sessions/replays
            # IN their result; the unused driver raw-list is exactly empty.
            # This is explicit schema dispatch, never an error fallback.
            require(raw == [], "pilot unused raw-list convention changed")
            raw = result["results"]
            expected_conditions = Counter((digest(c["task"]), condition) for c in cases
                for condition in [*c["controls"], "provided_dag_repair"])
            require(Counter((r["session"]["task_hash"], r["condition"]) for r in raw) == expected_conditions
                    and all(r["checks_passed"] is True and r["checks"] and all(v is True for v in r["checks"])
                            and r["session"]["formal_root_checked"] is True for r in raw),
                    "pilot exact API session/condition coverage differs")
        require(isinstance(raw, list) and raw, "actual raw scope sessions required")
        # Replays may be nested under scope-specific rows. All occurrences must
        # bind the actual scientific runtime. Repeated correlated copies are not
        # falsely counted as new processes; detailed protocols require review.
        def walk(value):
            if isinstance(value, dict):
                if "runtime_checkout_commit" in value:
                    require(value["runtime_checkout_commit"] == RUNTIME and value["proof_inputs_sha256"] == PROOF
                            and value["execution_class"] == "trusted_local_authored_reference" and value["isolated"] is False
                            and type(value["final_replay"]) is bool and value["failure"] is None
                            and re.fullmatch(r"[0-9a-f]{32}", value["execution_id"]), "actual raw replay context/flags differ")
                    nonces.add(value["execution_id"])
                for child in value.values(): walk(child)
            elif isinstance(value, list):
                for child in value: walk(child)
        walk(raw)
        evidence[scope] = {"manifest_digest": digest(manifest), "selected_result_digest": digest(result),
            "actual_input_digest": digest(observed), "actual_raw_digest": digest(raw),
            "declared_raw_list_digest": declared_raw_digest,
            "execution_class": "trusted_local_authored_reference", "temporal_request_metadata_exported": route["raw_temporal_request_metadata_exported"],
            "v2_integrity": route.get("additive_integrity_v2"), "execution_packet": observed if scope == "learning-validity" else None}
    require(set(evidence) == set(preparation.SCOPES), "reference scope omission or extra admission")
    return evidence


def _approval(root, relative, subject_digest, scopes):
    """Independent repository review record, not cryptographic identity auth."""
    record = _json(root, relative)
    require(record.get("schema_version") == "qcb.current_runtime_admission_review.v1"
            and record.get("verdict") == "ACCEPT_CURRENT_RUNTIME_QUALIFICATION"
            and record.get("subject_digest") == subject_digest
            and isinstance(record.get("reviewer_identity"), str) and bool(record["reviewer_identity"].strip())
            and record["reviewer_identity"] != AUTHOR
            and set(record.get("scope_acceptance", {})) == set(scopes)
            and all(value is True for value in record["scope_acceptance"].values())
            and record.get("opaque_course_temporal_metadata_limit_preserved") is True
            and record.get("historical_private_assessment_not_requalified") is True,
            "independent exact-subject admission review missing or stale")
    return record


def _provider_snapshots(root, original, history):
    """Capture every later consumer input while its producer/data bytes are checked."""
    graph = {node["id"]: node for node in _json(root, B + "manifests/release-v3/snapshot.json")["nodes"]}
    require(digest(graph) == history["graph_reference"]["digest"], "frozen graph snapshot differs")
    return {"graph": graph,
        "courses": {number: preparation._course_inputs(number, root, original, history) for number in (4, 7)},
        "warmup_review": _json(root, B + "reports/textbook-v1/formal-view-review.json")}


def admission_subject(version, *, benchmark_root=R):
    require(version == VERSION, "unknown current admission version")
    root = Path(benchmark_root).resolve()
    for path, expected in PINS.items(): _pinned(root, path, expected)
    dependencies = _producer_dependencies(root)
    original, frozen, history, cohort, blobs = _inputs(root)
    repairs = _json(root, P + "repairs.json")
    selected = apply_successors(original, repairs)
    historical, supplements, site = _historical(root)
    index, entries = _corpus(root)
    evidence = _scope_evidence(index, entries, original, selected)
    snapshots = _provider_snapshots(root, original, history)
    # Refuse any source change across data construction. Publication/consumer
    # calls later use only snapshots, never restamp changed files under this ID.
    require(inputs.association.protected_artifacts(root) == frozen["protected_artifacts"], "protected source changed during qualification")
    require(_producer_dependencies(root) == dependencies, "producer dependencies changed during qualification")
    source_hashes = {path: sha(_bytes(root, path).replace(b"\r\n", b"\n")) for path in PIPELINE}
    subject = {"schema_version": "qcb.current_runtime_admission_subject.v1", "version": version,
        "runtime_revision": RUNTIME, "proof_inputs_sha256": PROOF,
        "source_catalog_hash": inputs.association.SOURCE_CATALOG_HASH,
        "runtime_association_digest": inputs.PREPARATION_DIGEST, "input_bundle_digest": preparation.INPUT_DIGEST,
        "proof_successor_digest": digest(repairs), "fixed_artifacts_sha256_raw": deepcopy(PINS),
        "producer_sources_sha256_lf": source_hashes,
        "producer_dependency_bindings": dependencies,
        "reference_scope_digests": {k: {a: b for a, b in v.items() if a != "execution_packet"} for k, v in evidence.items()},
        "historical_projection_freeze_sha256_raw": PINS[H + "freeze-001.json"],
        "source_observation_class": "PINNED_RUNTIME_GIT32_RECORDED_EVIDENCE_NOT_LATEST_LIBRARY",
        "local_provider_replayed": False, "course_temporal_hash_authentication_claimed": False,
        "private_assessment_requalified_current": False, "canonical_admissions_changed": False}
    subject_digest = digest(subject)
    return subject, {"root": root, "original": original, "selected": selected, "preparation": frozen,
        "history": history, "cohort": cohort, "blobs": blobs, "supplements": supplements, "site": site,
        "evidence": evidence, "subject_digest": subject_digest,
        "producer_sources": deepcopy(source_hashes), **snapshots}


def load_current_admission(version, *, benchmark_root=R):
    subject, data = admission_subject(version, benchmark_root=benchmark_root)
    # Coverage review is distinct from code review and must explicitly inspect
    # all12 source/action schemas. Its exact frozen receipt is bound by the final
    # subject review, never inferred from old partial/diagnostic success flags.
    coverage_raw = _bytes(benchmark_root, COVERAGE_REVIEW)
    coverage = json.loads(coverage_raw)
    require(coverage.get("schema_version") == "qcb.independent_all12_recorded_reference_coverage.v1"
            and coverage.get("index_sha256_raw") == PINS[E + "index.json"]
            and coverage.get("corpus_sha256_raw") == PINS[E + "evidence-corpus.json.gz"]
            and set(coverage.get("accepted_scopes", [])) == set(SCOPE_MAP)
            and coverage.get("canonical_input002_scope_aliases") == SCOPE_MAP
            and coverage.get("coverage_complete_for_exact_selected_package") is True
            and coverage.get("runtime_revision") == RUNTIME and coverage.get("proof_inputs_sha256") == PROOF
            and coverage.get("admitted") is False and coverage.get("qa_qualified") is False
            and coverage.get("verdict") == "ACCEPT_RECORDED_REFERENCE_COVERAGE_WITH_EXPLICIT_LIMITS",
            "all12 independent recorded-reference coverage review required")
    subject["coverage_review_sha256_raw"] = sha(coverage_raw)
    subject_digest = digest(subject)
    review = _approval(benchmark_root, FINAL_REVIEW, subject_digest, preparation.SCOPES)
    require(review.get("producer_sources_sha256_lf") == subject["producer_sources_sha256_lf"], "admission code review is stale")
    data["identity"] = {"version": VERSION, "admitted": True, "runtime_revision": RUNTIME,
        "qualification_digest": digest({"subject_digest": subject_digest, "review_sha256_raw": sha(_bytes(benchmark_root, FINAL_REVIEW))}),
        "source_catalog_hash": inputs.association.SOURCE_CATALOG_HASH, "runtime_association_digest": inputs.PREPARATION_DIGEST,
        "input_bundle_digest": preparation.INPUT_DIGEST, "proof_inputs_sha256": PROOF,
        "historical_projection_digest": preparation.PROJECTION_DIGEST,
        "evidence_index_sha256_raw": PINS[E + "index.json"], "historical_supplement_digest": PINS[H + "freeze-001.json"],
        "validation_class": "RECORDED_REVIEWED_EVIDENCE_NOT_EXECUTION", "canonical_admissions_changed": False,
        "local_provider_replayed": False, "candidate_isolated_execution_qualified": False}
    return QualifiedProvider(_TOKEN, data)


class QualifiedProvider:
    def __init__(self, token, data):
        require(token is _TOKEN, "qualified provider must be constructed by the accepting loader")
        self._data = deepcopy(data)

    @property
    def identity(self):
        return deepcopy(self._data["identity"])

    @property
    def item_identities(self):
        return {key: {field: row[field] for field in ("original_item_digest", "projection_digest", "contract_hash")}
                for key, row in self._data["history"]["items"].items()}

    def catalog(self):
        history = self._data["history"]
        graph = deepcopy(self._data["graph"])
        return deepcopy(history["catalog"]), {key: deepcopy(row["item"]) for key, row in history["items"].items()}, graph

    def course_reader(self):
        data = self._data
        course = deepcopy(data["courses"][7])
        views = deepcopy(data["supplements"]["course-v7"]["views"])
        for entry in course["plan"]["entries"]:
            view = views[entry["view_id"]]
            view["task"] = deepcopy(course["views"][entry["view_id"]]["task"])
            view["entry"] = deepcopy(entry)
            view["historical_reference_lineage"] = view.pop("reference_lineage", None)
            view["reference_lineage"] = {"runtime_revision": RUNTIME, "qualification_digest": self.identity["qualification_digest"],
                                         "recorded_reference_execution": True, "candidate_isolated_execution": False}
        report = deepcopy(course["coverage"])
        report.update(reference_qualification=deepcopy(data["evidence"]), runtime_admission=self.identity)
        report["reference_qualification"]["learning-validity"].pop("execution_packet", None)
        return deepcopy(course["plan"]), views, report

    def diagnostic_reader(self):
        data = self._data; packet = deepcopy(data["evidence"]["learning-validity"]["execution_packet"])
        execution_digest = digest(packet)
        for binding in packet["source_bindings"]:
            binding["sha256_lf"] = sha(data["blobs"][binding["path"]].replace(b"\r\n", b"\n"))
        qualification = {"status": "PUBLIC_SEMANTIC_REFERENCE_PILOT_QUALIFIED", "cohort_digest": digest(packet),
            "reference_receipt_digest": data["evidence"]["learning-validity"]["manifest_digest"], "reference_replay_count": 38,
            "formal_coverage": "decision_polarity_only", "actual_model_performance_measured": False,
            "learning_gain": None, "hidden_holdout": False, "canonical_admissions_changed": False,
            "original_cohort_digest": digest(data["cohort"]), "actual_execution_packet_digest": execution_digest,
            "runtime_source_binding_forward_association": inputs.PREPARATION_DIGEST, "runtime_admission": self.identity}
        return packet, qualification

    def formal_warmups(self):
        items = self._data["selected"]["scopes"]["fixed-pack"]["warmups"]
        review = self._data["warmup_review"]
        return [(deepcopy(item), deepcopy(next(row for row in review["reviews"] if row["key"] == item["key"]))) for item in items]

    def historical_supplements(self):
        supplements, site = self._data["supplements"], self._data["site"]
        return {"epoch": "HISTORICAL_PINNED_SOURCE_NOT_CURRENT_RUNTIME", "historical_source_commit": HISTORICAL,
            "final_payloads": {"workbook": deepcopy(supplements["workbook"]["workbook"]),
                "assessment-v2": deepcopy(site["assessment-v2-publication"]), "assessment-v3": deepcopy(site["assessment-v3-publication"]),
                "assessment-train": deepcopy(site["assessment-site-baseline"]),
                "assessment-train-family-holdout": deepcopy(site["assessment-site-family-holdout"]),
                "assessment-training-profiles": deepcopy(supplements["family-holdout-profile"]["profile_registry"])},
            "observation_digests": {"historical_freeze": PINS[H + "freeze-001.json"]}}

    def lean_downloads(self):
        return deepcopy(self._data["supplements"]["v4-lean-downloads"])

    def companion(self, name):
        require(name in {"v5", "v6", "v7"}, "unknown historical companion")
        return tuple(deepcopy(self._data["supplements"][name + "-companion"]))

    def readiness(self, browser=None):
        return {"stable": False, "historical_obligations": deepcopy(self._data["supplements"]["stable-readiness-obligations"]),
                "current_browser_qualification_claimed": False, "runtime_admission": self.identity}

    def registry(self):
        registry = deepcopy(self._data["supplements"]["runtime-v4"])
        # Preserve the exact historical task roster/splits. Only current formal
        # task pins/proof-reference versions and versioned provenance change.
        course = self._data["courses"][4]
        current_views = course["views"]
        probes = {p["probe_id"]: p for p in self.diagnostic_reader()[0]["probes"]}
        for row in registry["tasks"]:
            if row["track"] == "lean":
                row["input"] = ProofSession(current_views[row["view_id"]]["task"], exposure="approved_interface").agent_input()
                row["reference"]["historical_reference_lineage"] = row["reference"].pop("recorded_reference_lineage")
                row["reference"]["recorded_reference_lineage"] = self.identity
            elif row["track"] == "semantic":
                row["reference"]["proof"] = probes[row["view_id"]]["gold"]["reference_proof"]
            row.pop("task_hash")
            row["task_hash"] = digest({k: v for k, v in row.items() if k not in {"reference", "pair_id"}})
        registry["source_commit"] = RUNTIME
        registry["source_tree_dirty"] = False
        registry["source_identities"].update(course_digest=course["runtime_plan_digest"],
            semantic_receipt_digest=self._data["evidence"]["learning-validity"]["manifest_digest"],
            proof_inputs_sha256=PROOF, production_lean_revision=RUNTIME, lean_toolchain="leanprover/lean4:v4.33.0",
            runtime_qualification_digest=self.identity["qualification_digest"],
            scientific_source_status_scope="immutable_runtime32_git_tree_not_latest_authoring_checkout",
            producer_execution_at_runtime32_claimed=False,
            new_producer_sources_sha256_lf=deepcopy(self._data["producer_sources"]))
        registry["producer_context"] = {"epoch": "LATER_REVIEWED_RELEASE_PRODUCERS_NOT_RUNTIME32_EXECUTION",
            "sources_sha256_lf": deepcopy(registry["source_identities"]["new_producer_sources_sha256_lf"]),
            "latest_authoring_checkout_clean_claimed": False, "scientific_runtime_revision": RUNTIME}
        registry["source_tree_status_scope"] = "immutable_runtime32_git_tree_only_not_authoring_checkout"
        for path in PIPELINE:
            registry["runtime_sources"][path] = self._data["producer_sources"][path]
        registry["registry_hash"] = digest({"tasks": registry["tasks"], "sources": registry["source_identities"],
                                             "runtime_sources": registry["runtime_sources"]})
        require(Counter(t["track"] for t in registry["tasks"]) == {"nonlean": 198, "lean": 21, "semantic": 16},
                "current runtime registry membership changed")
        return registry
