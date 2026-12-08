"""Pending runtime inputs from an ACTUAL unchanged historical catalog export.

No loader/verifier/scorer is patched or called in historical mode. This module
does not execute Lean, accept references, or grant current semantic admission.
"""
from __future__ import annotations

from copy import deepcopy
import hashlib
import json
from pathlib import Path
import re

from qcb_core import digest, read_json
from qcb_proof_session import TASK_SCHEMA, UNIVERSE_TASK_SCHEMA, validate_task
from qcb_textbook_policy import CONTRACT_FIELDS
import qcb_runtime_association as association

R, B = association.R, association.B
VERSION = "runtime-lean433-inputs-v1"
DIRECTORY = B + "manifests/runtime-lean433-v1/inputs/"
HISTORY_FILE = DIRECTORY + "historical-projection.json"
INPUT_REVISION = 2
PREVIOUS_INPUT_DIGEST = "497a3542d32b81b262381b4d80e01a69cdc6da378d32371b036c29ca06255a80"
INPUT_FILE = DIRECTORY + "reference-inputs-002.json"
OBSERVATION_RECEIPT_SHA = "1bfa7d6ce836a779035936550ce5ad7042d9327dc94b94149cc6b0d7189c7d13"
OBSERVATION_RECEIPT_DIGEST = "e35187cf56418f877b5323bfaaf37803f66829b09ea120f71ef6c0b0028ef5d6"
INVENTORY_DIGEST = "1dd08a6e3f33b4b853dc0803ea5eb1e4b14c380e4aa297f0b470d89c05170668"
PREPARATION_DIGEST = "9a8adf5128f43574ff202d4c7bf8279f36616b045827f2d89370d3d10d3f7a82"
OLD_RUNTIME = "f2cba045611a0d11c5995c29607569726bf1d6c5"
PRIVATE_POINTER = "/reviews/0/provenance/reviewed_at_private_path"
PRIVATE_CORE = "qcb-core-plan-209"
COURSES = {
    "course-v1": ("graph-course-v1.json", 5, "course-v1.json"),
    "course-v2": ("graph-course-v2.json", 4, "course-v2.json"),
    "course-v3": ("graph-course-v3.json", 5, "course-v3.json"),
    "course-v4": ("graph-course-v4.json", 3, "course-v4.json"),
    "course-v5": ("graph-course-hamiltonian-v1.json", 2, "course-v5.json"),
    "course-v6": ("graph-course-linear-circuit-v1.json", 2, "course-v6.json"),
    "course-v7": ("graph-course-circuit-basics-v1.json", 4, "course-v7.json"),
}
PIPELINE = (B + "src/qcb_runtime_inputs.py", B + "scripts/runtime_inputs.py", B + "tests/test_runtime_inputs.py")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def _seal(value, field):
    result = deepcopy(value)
    result.pop(field, None)
    result[field] = digest(result)
    return result


def _unseal(value, field):
    copy = deepcopy(value); claimed = copy.pop(field, None)
    require(digest(copy) == claimed, "pending input content seal changed")


def pointer(value, path):
    current = value
    for part in path.lstrip("/").split("/"):
        part = part.replace("~1", "/").replace("~0", "~")
        current = current[int(part)] if isinstance(current, list) else current[part]
    return current


def _private_pointer_values(value, path=""):
    found = []
    if isinstance(value, dict):
        for key, child in value.items():
            p = path + "/" + key.replace("~", "~0").replace("/", "~1")
            if key == "reviewed_at_private_path" and isinstance(child, str) and re.match(r"^(?:[A-Za-z]:[\\/]|\\\\)", child):
                found.append((p, child))
            else:
                found.extend(_private_pointer_values(child, p))
    elif isinstance(value, list):
        for i, child in enumerate(value):
            found.extend(_private_pointer_values(child, path + "/" + str(i)))
    return found


def check_public(value):
    if isinstance(value, str):
        require(not re.match(r"^(?:[A-Za-z]:[\\/]|\\\\)", value), "local absolute metadata cannot be published")
    elif isinstance(value, dict):
        for key, child in value.items():
            check_public(key); check_public(child)
    elif isinstance(value, list):
        for child in value:
            check_public(child)


def _contract(item):
    return {key: item[key] for key in CONTRACT_FIELDS}


def project_items(catalog, items, inventory, read_source):
    """Remove only the one nonsemantic absolute metadata field; never math."""
    cores = {c["core_id"]: c for c in catalog["cores"]}
    require(set(cores) == set(items), "historical core/item coverage differs")
    projected = {}
    for core_id, original in items.items():
        core = cores[core_id]
        require(digest(original) == core["item_digest"] and digest(_contract(original)) == core["contract_hash"],
                "historical original item/contract mismatch")
        value = deepcopy(original); redactions = []
        for path, private_value in _private_pointer_values(original):
            require(core_id == PRIVATE_CORE and path == PRIVATE_POINTER, "unknown metadata redaction scope")
            source = B + original["textbook_successor"]["review_record"]
            source_value = read_source(source)
            source_pointer = "/provenance/reviewed_at_private_path"
            require(pointer(source_value, source_pointer) == private_value and source_value == original["reviews"][0],
                    "private metadata source locator differs from historical review")
            del pointer(value, "/reviews/0/provenance")["reviewed_at_private_path"]
            redactions.append({"item_pointer": path, "source_artifact": source, "source_pointer": source_pointer,
                               "source_sha256_lf": inventory[source]["sha256_lf"],
                               "source_git_blob": inventory[source]["git_blob"],
                               "reason": "One inherited local absolute review-metadata value; no semantic field changed"})
        require(_contract(original) == _contract(value), "redaction changed a mathematical contract")
        projected[core_id] = {"original_item_digest": digest(original), "projection_digest": digest(value),
                              "contract_hash": core["contract_hash"], "redactions": redactions, "item": value}
    return projected


def import_historical_export(directory, root=R):
    """Read exact PRIVATE run002 once; emit only its checked public projection."""
    directory, root = Path(directory).resolve(), Path(root).resolve()
    receipt_raw = (directory / "receipt.json").read_bytes()
    require(sha(receipt_raw) == OBSERVATION_RECEIPT_SHA, "unknown historical export receipt")
    receipt = json.loads(receipt_raw)
    require(receipt["historical_source_commit"] == association.OLD_COMMIT
            and receipt["historical_proof_inputs_sha256"] == association.OLD_PROOF_DIGEST
            and receipt["source_catalog_hash"] == association.SOURCE_CATALOG_HASH
            and receipt["Lean_executed"] is False and receipt["current_runtime_admitted"] is False
            and receipt["historical_checkout_clean_before_after"] is True, "historical observation scope drift")
    payloads = {}
    for name in ("catalog.json", "items.json", "graph.json", "source-inventory.json"):
        raw = (directory / name).read_bytes()
        require(sha(raw) == receipt["files"][name], "historical export bytes differ: " + name)
        payloads[name] = json.loads(raw)
    catalog, items, graph, inventory = [payloads[n] for n in ("catalog.json", "items.json", "graph.json", "source-inventory.json")]
    cat = deepcopy(catalog); claimed = cat.pop("catalog_hash")
    require(claimed == digest(cat) == association.SOURCE_CATALOG_HASH and len(items) == 198
            and len(graph) == 5153 and len(inventory) == 2610, "historical source catalog identity differs")
    frozen = read_json(root / B / "manifests/release-v3/snapshot.json")
    require({n["id"]: n for n in frozen["nodes"]} == graph, "historical graph is not the frozen graph")
    def read_source(path):
        raw = association._bytes(root, path)
        require(sha(association._lf(raw)) == inventory[path]["sha256_lf"], "redaction source changed")
        return json.loads(raw)
    records = project_items(catalog, items, inventory, read_source)
    require(sum(len(r["redactions"]) for r in records.values()) == 1, "exactly one historical metadata redaction expected")
    output = {"schema_version": "qcb.historical_catalog_public_projection.v1", "version": VERSION,
              "status": "HISTORICAL_PROJECTION_NOT_CURRENT_ADMISSION", "current_runtime_admitted": False,
              "source_catalog_hash": claimed, "catalog": catalog, "items": records,
              "graph_reference": {"source": B + "manifests/release-v3/snapshot.json", "pointer": "/nodes",
                                  "digest": digest(graph), "node_count": len(graph)},
              "historical_observation_receipt": receipt, "historical_observation_receipt_sha256": sha(receipt_raw),
              "source_inventory": inventory,
              "projection_policy": "Only plan209 /reviews/0/provenance/reviewed_at_private_path removed; original whole-item digest and projection digest are distinct; canonical source locator reconstructs the original privately"}
    check_public(output)
    return _seal(output, "projection_bundle_digest")


def load_history(root=R):
    root = Path(root).resolve()
    history = read_json(association._path(root, HISTORY_FILE))
    _unseal(history, "projection_bundle_digest")
    require(set(history) == {"schema_version", "version", "status", "current_runtime_admitted", "source_catalog_hash",
        "catalog", "items", "graph_reference", "historical_observation_receipt", "historical_observation_receipt_sha256",
        "source_inventory", "projection_policy", "projection_bundle_digest"}
        and history["schema_version"] == "qcb.historical_catalog_public_projection.v1"
        and history["status"] == "HISTORICAL_PROJECTION_NOT_CURRENT_ADMISSION", "unknown historical projection fields")
    require(history["version"] == VERSION and history["current_runtime_admitted"] is False
            and history["source_catalog_hash"] == association.SOURCE_CATALOG_HASH
            and history["historical_observation_receipt_sha256"] == OBSERVATION_RECEIPT_SHA,
            "historical projection provenance changed")
    receipt = history["historical_observation_receipt"]
    require(digest(receipt) == OBSERVATION_RECEIPT_DIGEST and digest(history["source_inventory"]) == INVENTORY_DIGEST,
            "historical observation provenance changed")
    # Re-encoded receipt bytes are not claimed to reproduce its original bytes.
    # The public catalog itself independently retains the exact known identity.
    cat = deepcopy(history["catalog"]); require(cat.pop("catalog_hash") == association.SOURCE_CATALOG_HASH
                                               and digest(cat) == association.SOURCE_CATALOG_HASH, "source catalog hash changed")
    cores = {c["core_id"]: c for c in history["catalog"]["cores"]}
    require(set(cores) == set(history["items"]) and len(cores) == receipt["historical_items"] == 198,
            "historical projection coverage changed")
    for core_id, row in history["items"].items():
        require(set(row) == {"original_item_digest", "projection_digest", "contract_hash", "redactions", "item"},
                "unknown projected item fields")
        item = deepcopy(row["item"])
        require(digest(item) == row["projection_digest"] and digest(_contract(item)) == row["contract_hash"]
                == cores[core_id]["contract_hash"] and row["original_item_digest"] == cores[core_id]["item_digest"],
                "projection mathematical identity changed")
        for redaction in row["redactions"]:
            require(core_id == PRIVATE_CORE and redaction["item_pointer"] == PRIVATE_POINTER
                    and redaction["source_pointer"] == "/provenance/reviewed_at_private_path"
                    and redaction["source_artifact"] == B + row["item"]["textbook_successor"]["review_record"]
                    and redaction["source_git_blob"] == history["source_inventory"][redaction["source_artifact"]]["git_blob"],
                    "unknown redaction pointer")
            raw = association._bytes(root, redaction["source_artifact"])
            require(sha(association._lf(raw)) == redaction["source_sha256_lf"]
                    == history["source_inventory"][redaction["source_artifact"]]["sha256_lf"], "redaction source binding changed")
            private_value = pointer(json.loads(raw), redaction["source_pointer"])
            pointer(item, "/reviews/0/provenance")["reviewed_at_private_path"] = private_value
        require(digest(item) == row["original_item_digest"], "original item cannot be reconstructed from exact source locator")
    require(sum(len(r["redactions"]) for r in history["items"].values()) == 1, "historical redaction count differs")
    graph_source = B + "manifests/release-v3/snapshot.json"
    graph_raw = association._bytes(root, graph_source)
    require(sha(association._lf(graph_raw)) == history["source_inventory"][graph_source]["sha256_lf"],
            "frozen historical graph source changed")
    graph = {n["id"]: n for n in json.loads(graph_raw)["nodes"]}
    require(history["graph_reference"] == {"source": B + "manifests/release-v3/snapshot.json", "pointer": "/nodes",
        "digest": digest(graph), "node_count": 5153}, "historical graph locator changed")
    check_public(history)
    return history


def _preparation(root, live=False):
    packet = read_json(association._path(root, association.MANIFEST))
    _unseal(packet, "runtime_association_digest")
    require(packet["runtime_association_digest"] == PREPARATION_DIGEST and packet["admitted"] is False
            and packet["current_benchmark_pass"] is False and packet["preparation_revision"] == 2,
            "unknown or admitted preparation packet")
    _verify_recorded_context(root, packet["current_context"])
    # Imported historical Python constructors are inputs too. This source-only
    # comparator reads the pinned corpus/attributes, never providers or _out.
    protected = association.protected_artifacts(root)
    require(len(protected) == 1267 and protected == packet["protected_artifacts"],
            "recorded protected historical helper/source corpus changed")
    if live:
        association.validate_preparation(packet, root)
    return packet


def validate_recorded_observation(context, sources, proof_digest, modules, toolchain):
    """Pure metadata comparison, NOT compiler/provider execution evidence."""
    require(len(context["sources"]) == len(sources) == 207 and sources == context["sources"],
            "current source/configuration binding changed")
    require(proof_digest == context["proof_inputs_sha256"] == association.PROOF_DIGEST
            and modules == context["compiled_modules"] and len(modules) == 202
            and toolchain == context["toolchain"] == "leanprover/lean4:v4.33.0", "current recorded proof context changed")
    gate = context["gate"]["record"]
    require(gate["passed"] is True and gate["commit"] == association.SOURCE_COMMIT
            and gate["proofInputsSha256"] == proof_digest and gate["compiledModules"] == modules,
            "recorded gate metadata is stale")


def _verify_recorded_context(root, context):
    import sys
    sys.path.insert(0, str(root / "website/scripts"))
    from proof_inputs import proof_input_digest, lean_module_targets
    sources = {}
    for path in context["sources"]:
        raw = association._bytes(root, path)
        sources[path] = {"sha256_lf": sha(association._lf(raw)), "sha256_raw": sha(raw)}
    # Source-only functions: no .lake provider, runtime checkout, or _out gate
    # is read. Missing sources raise, not a fallback to recorded success.
    validate_recorded_observation(context, sources, proof_input_digest(root), lean_module_targets(root),
                                  association._bytes(root, "lean-toolchain").decode().strip())


def _source_bytes(root, path, preparation):
    raw = association._bytes(root, path)
    record = preparation["protected_artifacts"].get(path)
    require(record is not None, "unprotected reference input path")
    canonical = raw if record["hash_policy"] == "raw" else association._lf(raw)
    require(sha(canonical) == record["sha256"], "protected reference input changed")
    return raw


def _source(root, path, preparation):
    return json.loads(_source_bytes(root, path, preparation))


def pair_task(original, runtime_revision=association.SOURCE_COMMIT):
    validate_task(original)
    require(runtime_revision == association.SOURCE_COMMIT and original["library_revision"] == OLD_RUNTIME,
            "unknown runtime or original task pin")
    runtime = deepcopy(original); runtime["library_revision"] = runtime_revision
    validate_task(runtime)
    return {"original_task_hash": digest(original), "runtime_task_hash": digest(runtime),
            "original_task": deepcopy(original), "runtime_task": runtime,
            "changed_task_fields": ["library_revision"], "semantic_association": "PENDING"}


def validate_pair(pair):
    expected = pair_task(pair["original_task"])
    require(pair == expected, "runtime task changed beyond the sole library_revision substitution")
    return pair["runtime_task"]


def _core_task(task, history, original_item_digest):
    item = history["items"][task["core_id"]]
    core = next(c for c in history["catalog"]["cores"] if c["core_id"] == task["core_id"])
    require(item["original_item_digest"] == original_item_digest == core["item_digest"], "reference source item changed")
    for key in ("core_id", "contract_hash", "family", "split", "snapshot_id"):
        require(task[key] == core[key], "reference core/family/split/contract changed")
    require(all(task[k] == item["item"][k] for k in ("question", "assumptions", "conventions")),
            "reference mathematical question changed")


def _course_cases(scope, root, preparation, history):
    filename, count, plan_name = COURSES[scope]
    source = B + "tracks/lean/fixtures/" + filename
    packet = _source(root, source, preparation)
    plan = _source(root, B + "tracks/lean/curriculum/" + plan_name, preparation)
    entries = {e["view_id"]: e for e in plan["entries"]}
    require(packet["catalog_hash"] == plan["catalog_hash"] == association.SOURCE_CATALOG_HASH
            and len(packet["cases"]) == count, "sealed cohort scope changed")
    cases = []
    for candidate in packet["cases"]:
        original = candidate["task"]; entry = entries[candidate["view_id"]]
        _core_task(original, history, candidate["source_item_digest"])
        require(entry["task_hash"] == digest(original) and entry["source_item_digest"] == candidate["source_item_digest"],
                "sealed original task hash changed")
        pair = pair_task(original)
        refs, controls, negatives = (deepcopy(candidate[k]) for k in ("references", "controls", "negative_controls"))
        require(set(refs) == {n["id"] for n in original["nodes"]} and set(negatives) == {"wrong_target", "sorry_axiom"},
                "reference proof/control coverage differs")
        allowed = {k: [p] for k, p in refs.items()}
        allowed[original["root_id"]].extend([*controls.values(), *negatives.values()])
        cases.append({"task": pair["runtime_task"], "task_pair": pair, "view_id": candidate["view_id"],
                      "references": refs, "controls": controls, "negative_controls": negatives,
                      "allowed_proofs": allowed, "source_item_digest": candidate["source_item_digest"]})
    return cases, {"fixture_source": source, "fixture_digest": digest(packet), "plan_digest": digest(plan)}


def _pilot_cases(scope, root, preparation, history):
    sequential = scope == "sequential-pilot"
    filename = "sequential-pilot-v1.json" if sequential else "obligation-pilot-v1.json"
    source = B + "tracks/lean/fixtures/" + filename
    packet = _source(root, source, preparation)
    require(packet["catalog_hash"] == association.SOURCE_CATALOG_HASH and len(packet["cases"]) == 2, "pilot scope drift")
    checkpoint_path = ("reports/lean-agentic-capabilities-v1/sequential-execution.json" if sequential
                       else "reports/lean-agentic-v1/execution-summary.json")
    checkpoint = _source(root, B + checkpoint_path, preparation)
    hashes = {row["core_id"]: row["task_hash"] for row in checkpoint["conditions"]}
    cases = []
    for candidate in packet["cases"]:
        core_id = candidate["core_id"]
        core = next(c for c in history["catalog"]["cores"] if c["core_id"] == core_id)
        item = history["items"][core_id]["item"]
        task = {"schema_version": UNIVERSE_TASK_SCHEMA if sequential else TASK_SCHEMA,
                **{k: core[k] for k in ("core_id", "contract_hash", "family", "split", "snapshot_id")},
                "library_revision": packet["library_commit" if sequential else "source_commit"],
                "imports": candidate["imports"], **{k: item[k] for k in ("question", "assumptions", "conventions")},
                "root_id": candidate["root_id"],
                "nodes": [{k: n[k] for k in ("id", "target", "depends_on")} for n in candidate["nodes"]],
                "interfaces": candidate["interfaces"],
                "alignment_status": ("exact_root_semantic_alignment_reviewed; experimental_sidecar_not_canonical_formal_admission; whole_question_coverage_partial"
                                     if sequential else "existing_root_reviewed; provided_obligation_decomposition_experimental")}
        if sequential:
            task["universe_parameters"] = ["u"]
        require(digest(validate_task(task)) == hashes[core_id], "pilot task is not the actually sealed historical task")
        _core_task(task, history, candidate["binding"]["item_digest"])
        renames = {n["helper_name"]: "qcb_step_" + n["id"] for n in candidate["nodes"]}
        def rewrite(proof):
            for old, new in sorted(renames.items(), key=lambda kv: -len(kv[0])):
                proof = proof.replace(old, new)
            require("QuantumComputingBench.PilotMath." not in proof and "QuantumComputingBench.SequentialMath." not in proof,
                    "unresolved authored helper name")
            return proof
        refs = {k: rewrite(p) for k, p in candidate["references"].items()}
        controls = {"library_control" if sequential else "library_application": rewrite(candidate["baseline_control"]["proof"]),
                    "constructed_whole_root": rewrite(candidate["independent_root_reference"])}
        wrong = deepcopy(candidate["wrong_reference"]); wrong["proof"] = rewrite(wrong["proof"])
        if "repair_proof" in wrong:
            wrong["repair_proof"] = rewrite(wrong["repair_proof"])
        allowed = {k: [p] for k, p in refs.items()}
        if sequential:
            allowed[task["root_id"]].extend([*controls.values(), wrong["proof"]])
        else:
            allowed[wrong["node_id"]].append(wrong["proof"])
            allowed[task["root_id"]].extend(controls.values())
        pair = pair_task(task)
        case = {"task": pair["runtime_task"], "task_pair": pair, "references": refs, "controls": controls,
                "wrong_reference": wrong, "allowed_proofs": allowed}
        if sequential:
            comparison = _source(root, B + "reports/lean-agentic-sequential-v1/comparison.json", preparation)
            review = next(v for v in comparison["views"] if v["core_id"] == core_id)
            case.update(library_control_one_call=candidate["baseline_control"]["one_call"],
                        semantic_coverage=review["whole_canonical_question_formal_coverage"])
        cases.append(case)
    return cases, {"fixture_source": source, "fixture_digest": digest(packet), "historical_checkpoint": B + checkpoint_path}


def validate_learning_seals(packet, reference, original_tasks):
    """Bind constructor output to all sixteen ACTUAL historical identity rows.

    Historical success/status remains historical. No current proof acceptance
    is produced by this relation, even if every identity matches.
    """
    require(packet.get("schema_version") == "qcb.learning_validity_cohort.v1"
            and packet.get("catalog_hash") == association.SOURCE_CATALOG_HASH
            and packet.get("library_revision") == OLD_RUNTIME
            and packet.get("proof_inputs_sha256") == association.OLD_PROOF_DIGEST
            and packet.get("lean_toolchain") == "leanprover/lean4:v4.29.1", "unknown historical learning cohort context")
    require(reference.get("schema_version") == "qcb.learning_validity_references.v1"
            and reference.get("cohort_digest") == digest(packet)
            and reference.get("execution_class") == "trusted_local_authored_reference"
            and reference.get("isolated") is False and reference.get("passed") is True,
            "historical learning reference/cohort seal mismatch")
    probes, rows = packet["probes"], reference.get("results", [])
    require(len(probes) == len(rows) == len(original_tasks) == 16
            and len({p["probe_id"] for p in probes}) == 16
            and [r["probe_id"] for r in rows] == [p["probe_id"] for p in probes],
            "exact ordered sixteen-probe historical seal coverage required")
    seals = []
    for probe, row, task in zip(probes, rows, original_tasks):
        require(row.get("probe_digest") == digest(probe) and row.get("task_hash") == digest(task)
                and row.get("formal_target_sha256") == digest(task["nodes"][0]["target"])
                and row.get("gold_polarity") == probe["gold"]["decision"]
                and row.get("formal_root_checked") is True
                and row.get("submitted_status") == row.get("finish_status") == "verified",
                "original learning task/probe/polarity does not match its sealed historical reference row")
        seals.append({"probe_id": probe["probe_id"], "original_task_hash": row["task_hash"],
                      "original_probe_digest": row["probe_digest"], "historical_row_digest": digest(row),
                      "formal_target_sha256": row["formal_target_sha256"], "gold_polarity": row["gold_polarity"],
                      "meaning": "Historical identity only; not current reference success"})
    return seals


def _learning_cases(root, preparation):
    from qcb_learning_validity import challenge_task
    source = B + "tracks/lean/learning-validity/v1/cohort.json"
    packet = _source(root, source, preparation)
    require(packet["catalog_hash"] == association.SOURCE_CATALOG_HASH and len(packet["probes"]) == 16,
            "learning cohort changed")
    reference_source = B + "reports/learning-validity-v1/reference-checks.json"
    reference = _source(root, reference_source, preparation)
    originals = [challenge_task(probe, probe["gold"]["decision"], snapshot_id=packet["snapshot_id"],
                               library_revision=packet["library_revision"]) for probe in packet["probes"]]
    seals = validate_learning_seals(packet, reference, originals)
    cases = []; seen_imports = set()
    for probe, original, seal in zip(packet["probes"], originals, seals):
        pair = pair_task(original); proof = probe["gold"]["reference_proof"]
        negative = tuple(original["imports"]) not in seen_imports
        seen_imports.add(tuple(original["imports"]))
        controls = {"wrong_target": "by exact True.intro", "sorry_axiom": "by sorry"} if negative else {}
        cases.append({"task": pair["runtime_task"], "task_pair": pair, "probe_id": probe["probe_id"],
                      "references": {"assessment_root": proof}, "negative_controls": controls,
                      "allowed_proofs": {"assessment_root": [proof, *controls.values()]},
                      "original_probe_digest": digest(probe), "formal_coverage": "decision_polarity_only",
                      "historical_identity_seal": seal})
    return cases, {"fixture_source": source, "fixture_digest": digest(packet),
                   "historical_reference_source": reference_source, "historical_reference_digest": digest(reference),
                   "historical_identity_seals": seals}


def _native(root, preparation):
    original = _source(root, B + "tracks/lean/views/native-v1.json", preparation)
    batch = deepcopy(original)
    relocations = preparation["native_decoder_relocation"]
    for view in batch["views"]:
        rows = [r for r in relocations["locators"] if r["view_id"] == view["view_id"]]
        require(len(rows) == len(view["ambient_definitions"]), "native locator coverage changed")
        for excerpt, row in zip(view["ambient_definitions"], rows):
            require(excerpt["path"] == row["source"] and excerpt["lines"] == row["frozen_lines"], "native original locator changed")
            excerpt["lines"] = row["current_lines"]
    for binding in batch["source_bindings"]:
        current = sha(association._lf(association._bytes(root, binding["path"])))
        require(current == preparation["current_context"]["sources"][binding["path"]]["sha256_lf"],
                "current native source drift")
        binding["sha256_lf"] = current
    packet = {"schema_version": "qcb.source_blind_decode_packet.v1", "views": []}
    for view in batch["views"]:
        snippets = []
        for excerpt in view["ambient_definitions"]:
            first, last = excerpt["lines"]
            lines = association._bytes(root, excerpt["path"]).decode("utf-8").splitlines()
            snippets.append("\n".join(lines[first-1:last]))
        packet["views"].append({"anonymous_id": view["anonymous_id"], "formal_context": view["formal_context"],
                                "ambient_definitions": snippets})
    require(packet == relocations["literal_packet"] and digest(packet) == relocations["historical_packet_digest"],
            "current native text no longer equals the historical blind packet")
    return {"kind": "native_batch", "batch": batch, "original_batch_digest": digest(original),
            "runtime_batch_digest": digest(batch), "literal_blind_packet": packet,
            "historical_decoder_record_digest": relocations["historical_decoder_record_digest"],
            "new_decoder_run": False, "current_association_review": "PENDING"}


def build_inputs(root=R, history=None, live=False):
    root = Path(root).resolve(); history = load_history(root) if history is None else history
    preparation = _preparation(root, live)
    scopes = {}
    for scope in [*COURSES, "obligation-pilot", "sequential-pilot", "learning-validity"]:
        if scope in COURSES:
            cases, provenance = _course_cases(scope, root, preparation, history)
        elif scope == "learning-validity":
            cases, provenance = _learning_cases(root, preparation)
        else:
            cases, provenance = _pilot_cases(scope, root, preparation, history)
        scopes[scope] = {"kind": "authored_reference_cases", "cases": cases, "source_provenance": provenance}
    scopes["native-formal"] = _native(root, preparation)
    repairs = _source(root, B + "data/authored/repairs-v3.json", preparation)
    warmup_review = _source(root, B + "reports/textbook-v1/formal-view-review.json", preparation)
    formal = [i for i in repairs if i.get("formal")]
    require(len(formal) == 3 and all(any(r["key"] == i["key"] and r["raw_record_digest"] == digest(i)
                for r in warmup_review["reviews"]) for i in formal), "fixed warmup record changed")
    scopes["fixed-pack"] = {"kind": "fixed_reference_pack", "source": B + "lean/ReferenceChecks.lean",
        "source_sha256_lf": sha(association._lf(_source_bytes(root, B + "lean/ReferenceChecks.lean", preparation))),
        "warmups": formal, "historical_warmup_review_digest": digest(warmup_review),
        "current_warmup_association_review": "PENDING"}
    output = {"schema_version": "qcb.pending_runtime_reference_inputs.v1", "version": VERSION,
              "input_revision": INPUT_REVISION, "previous_input_bundle_digest": PREVIOUS_INPUT_DIGEST,
              "status": "PENDING_INPUTS_NOT_ADMITTED", "admitted": False, "current_benchmark_pass": False,
              "source_catalog_hash": association.SOURCE_CATALOG_HASH, "runtime_association_digest": PREPARATION_DIGEST,
              "historical_projection_digest": history["projection_bundle_digest"], "runtime_revision": association.SOURCE_COMMIT,
              "scopes": scopes, "new_mathematical_cores": 0, "new_reference_execution": False,
              "validation_class": "RECORDED_INPUT_SOURCE_CHECK_NO_EXECUTION",
              "recorded_source_scope": "All207 raw/LF source/config bindings, actual source digest/toolchain/module list; gate and provider hashes remain recorded evidence, not replayed",
              "protected_source_scope": "Exact1267 pinned historical artifacts, including imported task helpers, recomputed without .lake/_out",
              "live_gate_and_provider_check_required_before_execution": True,
              "pipeline_sha256_lf": {p: sha(association._lf(association._bytes(root, p))) for p in PIPELINE},
              "boundary": "Historical catalog/reviews remain historical. Only task library_revision is substituted; all semantic association and current receipt admission stays pending. No model output is executable here."}
    check_public(output)
    return _seal(output, "input_bundle_digest")


def load_reference_input(scope, root=R):
    """Return one fixed pending scope and its identity, never an acceptance."""
    root = Path(root).resolve()
    packet = read_json(association._path(root, INPUT_FILE))
    _unseal(packet, "input_bundle_digest")
    require(packet == build_inputs(root), "pending runtime inputs differ from their exact sources")
    require(scope in packet["scopes"], "unknown reference scope")
    identity = {"status": "PENDING_INPUTS_NOT_ADMITTED", "admitted": False, "current_benchmark_pass": False,
                "validation_class": "RECORDED_INPUT_SOURCE_CHECK_NO_EXECUTION", "local_provider_check_performed": False,
                "repository_gate_replayed": False,
                "source_catalog_hash": packet["source_catalog_hash"], "runtime_association_digest": PREPARATION_DIGEST,
                "input_bundle_digest": packet["input_bundle_digest"], "scope": scope,
                "library_revision": association.SOURCE_COMMIT, "proof_inputs_sha256": association.PROOF_DIGEST}
    return deepcopy(packet["scopes"][scope]), identity


def load_reference_cases(scope, root=R):
    """Return authored cases + identity for existing strict verifier APIs.

    Their original tasks are checked against controlled fixtures/plans/actual
    historical checkpoints by build_inputs, not accepted from caller JSON.
    """
    value, identity = load_reference_input(scope, root)
    require(value["kind"] == "authored_reference_cases", "scope is not an authored-task case cohort")
    cases = value["cases"]
    for case in cases:
        require(case["task"] == validate_pair(case["task_pair"]), "runtime task/pair differs")
    return cases, identity


def load_native_views(root=R):
    value, identity = load_reference_input("native-formal", root)
    require(value["kind"] == "native_batch", "native pending view kind changed")
    return value["batch"], identity
