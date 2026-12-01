"""One non-admitting Lean4.33 preparation packet; never a compatibility waiver.

No existing loader imports this module. Integrity of this packet is not source
equivalence, independent review, reference execution, or benchmark admission.
"""
from __future__ import annotations

from collections import Counter
from copy import deepcopy
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys

from qcb_core import digest, read_json
from qcb_snapshot import snapshot

R = Path(__file__).resolve().parents[3]
B = "benchmarks/quantumcomputingbench/"
VERSION = "runtime-lean433-v1"
SOURCE_COMMIT = "32a5cc29db08839cd2429e0d60ad3a386c4223d7"
AUTHORING_BASE_COMMIT = "4e83c962dfeb1a3202e0cfcee487876bf9bdba8b"
OLD_COMMIT = "b5373332e9cdc8e1b4cfe997ccd8966d95fcaed5"
PROOF_DIGEST = "88a2b07ab6ca13e7c19c4e84ef80660f724d20d438ca7b27770298c5c5cf305e"
OLD_PROOF_DIGEST = "1e65e7d2984e4542ca2747837d71c516847e4e987d3bbd6c48b8a803eb36806e"
SOURCE_CATALOG_HASH = "5269b9f2521e3bf14db293fea34895f6e44a387c2479c164407b4d16dd9a2247"
GATE = "_out/lean433/lean-gate.json"
PREPARATION_REVISION = 2
PREVIOUS_PREPARATION_DIGEST = "8364f8546a7d3caf7fc493c7be459301c095eeb556d865b2112afde2c0326f43"
MANIFEST = B + "manifests/" + VERSION + "/preparation-002.json"
OPERATIVE = re.compile(r"^/(?:source_checks|source_bindings|file_bindings)/|^/(?:items|views)/\d+/source_checks/")
PIPELINE = (B + "src/qcb_runtime_association.py", B + "scripts/runtime_association.py",
            B + "tests/test_runtime_association.py", B + "src/qcb_snapshot.py",
            B + "src/qcb_core.py", "website/scripts/proof_inputs.py",
            "website/scripts/lean_graph.py", "website/content.py",
            "scripts/generate-blueprint-catalog.py")
NATIVE_RELOCATIONS = {
    ("QuantumBlockEncoding/PrimitiveSemantics.lean", 116, 116): (116, 116),
    ("QuantumBlockEncoding/RealAmplitudePreparation.lean", 143, 143): (143, 143),
    ("QuantumBlockEncoding/RealAmplitudePreparation.lean", 204, 205): (208, 209),
    ("QuantumBlockEncoding/RealAmplitudePreparation.lean", 211, 211): (215, 215),
    ("QuantumBlockEncoding/AdjacentGivens.lean", 20, 25): (20, 25),
    ("QuantumBlockEncoding/TensorTrainCanonical.lean", 18, 18): (18, 18),
    ("QuantumBlockEncoding/TensorTrainCanonical.lean", 211, 212): (214, 215),
}
REFERENCE_SCOPES = (
    ("fixed-pack", "16 named roots and 3 generated warmups", "scripts/check_references.py"),
    ("native-formal", "3 native formal views", "scripts/native_views.py"),
    ("obligation-pilot", "2 existing cores; authored protocol conditions", "scripts/proof_session.py"),
    ("sequential-pilot", "2 existing cores; authored protocol conditions", "scripts/sequential_proofs.py"),
    ("course-v1", "5 additional existing cores", "scripts/lean_course.py"),
    ("course-v2", "4 additional existing cores", "scripts/lean_course_v2.py"),
    ("course-v3", "5 additional existing cores", "scripts/lean_course_v3.py"),
    ("course-v4", "3 additional existing cores", "scripts/lean_course_v4.py"),
    ("course-v5", "2 Hamiltonian cores", "scripts/lean_course_v5.py"),
    ("course-v6", "2 linear/circuit cores", "scripts/lean_course_v6.py"),
    ("course-v7", "4 circuit-foundations cores", "scripts/lean_course_v7.py"),
    ("learning-validity", "16 decision-polarity probes", "scripts/learning_validity.py"),
)


class PreparationError(ValueError):
    """A refused preparation, never a negative mathematical verdict."""


def _require(condition, message):
    if not condition:
        raise PreparationError(message)


def _path(root, relative):
    _require(isinstance(relative, str) and relative and "\\" not in relative and ":" not in relative,
             "unknown or nonportable path")
    parts = PurePosixPath(relative).parts
    _require(PurePosixPath(relative).as_posix() == relative and not PurePosixPath(relative).is_absolute()
             and not {".", ".."} & set(parts), "external or noncanonical path")
    path = root / relative
    _require(path.resolve().is_relative_to(root.resolve()) and path.is_file() and not path.is_symlink(),
             "missing or external file: " + relative)
    cursor = path
    while cursor != root:
        attrs = getattr(cursor.lstat(), "st_file_attributes", 0)
        _require(not cursor.is_symlink() and not attrs & 0x400, "reparse/symlink ancestry forbidden")
        cursor = cursor.parent
    return path


def _bytes(root, relative):
    return _path(root, relative).read_bytes()


def _sha(raw):
    return hashlib.sha256(raw).hexdigest()


def _lf(raw):
    return raw.replace(b"\r\n", b"\n")


def _git(root, *args):
    # No lazy retrieval and no Git writes. Missing objects remain ENV_BLOCKED.
    import os
    env = {**os.environ, "GIT_NO_LAZY_FETCH": "1"}
    try:
        return subprocess.check_output(["git", "-C", str(root), *args], env=env,
                                       stderr=subprocess.PIPE, timeout=30)
    except (OSError, subprocess.SubprocessError) as error:
        raise PreparationError("ENV_BLOCKED: required pinned Git object unavailable") from error


def _tree(root, commit, *paths):
    records = {}
    for row in _git(root, "ls-tree", "-r", "-z", commit, "--", *paths).split(b"\0"):
        if row:
            metadata, path = row.split(b"\t", 1)
            mode, kind, oid = metadata.decode().split()
            _require(mode == "100644" and kind == "blob", "unsupported pinned file mode")
            records[path.decode("utf-8")] = oid
    _require(records, "empty pinned artifact inventory")
    return records


def _blob_hash(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def _git_attributes(root, paths):
    """Resolve pinned Git attributes, never infer raw policy from observed bytes."""
    import os
    pinned = _git(root, "show", AUTHORING_BASE_COMMIT + ":.gitattributes")
    _require(_lf(_bytes(root, ".gitattributes")) == _lf(pinned), "pinned attribute context changed")
    info = Path(_git(root, "rev-parse", "--git-path", "info/attributes").decode().strip())
    if not info.is_absolute():
        info = root / info
    if info.is_file():
        active = [line for line in info.read_bytes().splitlines() if line.strip() and not line.lstrip().startswith(b"#")]
        _require(not active, "ENV_BLOCKED: repository info attributes would override the pinned policy")
    env = {**os.environ, "GIT_NO_LAZY_FETCH": "1", "GIT_ATTR_NOSYSTEM": "1",
           "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull}
    argv = ["git", "-C", str(root), "-c", "core.attributesFile=" + os.devnull,
            "check-attr", "--source=" + AUTHORING_BASE_COMMIT, "-z", "--stdin", "text", "eol"]
    try:
        result = subprocess.run(argv, input=b"\0".join(p.encode() for p in paths) + b"\0",
                                capture_output=True, env=env, check=True, timeout=30)
    except (OSError, subprocess.SubprocessError) as error:
        raise PreparationError("ENV_BLOCKED: pinned Git attribute resolution unavailable") from error
    tokens = result.stdout.split(b"\0")
    _require(tokens[-1] == b"" and (len(tokens) - 1) % 3 == 0, "malformed Git attribute output")
    attributes = {p: {} for p in paths}
    for i in range(0, len(tokens) - 1, 3):
        path, key, value = (t.decode("utf-8") for t in tokens[i:i+3])
        _require(path in attributes and key in {"text", "eol"} and key not in attributes[path],
                 "unknown or duplicate Git attribute result")
        attributes[path][key] = value
    _require(all(set(v) == {"text", "eol"} for v in attributes.values()), "incomplete pinned attribute map")
    return attributes


def _hash_policy(path, attributes):
    # Explicit -text/-eol remains raw even when the pinned blob happens to be LF.
    # PDF is conservatively raw too; do not normalize binary payloads.
    return "raw" if (attributes["text"] == "unset" or attributes["eol"] == "unset"
                     or path.lower().endswith(".pdf")) else "sha256-lf-text-v1"


def _pinned_current_files(root, paths):
    inventory = _tree(root, SOURCE_COMMIT, *paths)
    _require(set(inventory) == set(paths), "current context contains an unknown pinned path")
    attributes = _git_attributes(root, paths)
    for path in paths:
        raw = _bytes(root, path)
        canonical = raw if _hash_policy(path, attributes[path]) == "raw" else _lf(raw)
        _require(_blob_hash(canonical) == inventory[path],
                 "current source differs from the exact pinned integration: " + path)


def protected_artifacts(root):
    """Bind ALL existing tracked QCB files, not a hand-picked question subset."""
    result = {}
    inventory = _tree(root, SOURCE_COMMIT, B)
    attributes = _git_attributes(root, sorted(inventory))
    for path, oid in sorted(inventory.items()):
        raw = _bytes(root, path)
        policy = _hash_policy(path, attributes[path])
        canonical = raw if policy == "raw" else _lf(raw)
        _require(_blob_hash(canonical) == oid, "protected historical artifact changed: " + path)
        result[path] = {"git_blob": oid, "sha256": _sha(canonical), "hash_policy": policy,
                        "pinned_git_attributes": attributes[path]}
    return result


def proof_context(root):
    sys.path.insert(0, str(root / "website/scripts"))
    from proof_inputs import CONFIG, SOURCE_DIRS, lean_module_targets, proof_input_digest
    paths = list(CONFIG)
    for directory in SOURCE_DIRS:
        paths += [p.relative_to(root).as_posix() for p in (root / directory).rglob("*.lean")]
    _pinned_current_files(root, paths)
    sources = {p: {"sha256_lf": _sha(_lf(_bytes(root, p))), "sha256_raw": _sha(_bytes(root, p))}
               for p in sorted(paths)}
    _require(len(sources) == 207 and proof_input_digest(root) == PROOF_DIGEST, "current proof-input drift")
    modules = lean_module_targets(root)
    _require(len(modules) == 202, "current compiled-module inventory drift")
    gate_raw = _bytes(root, GATE)
    gate = json.loads(gate_raw)
    _require(gate.get("schemaVersion") == 1 and gate.get("passed") is True
             and gate.get("commit") == SOURCE_COMMIT and gate.get("proofInputsSha256") == PROOF_DIGEST
             and gate.get("compiledModules") == modules
             and gate.get("commands") == ["lake build", "lake build Tests"]
             and gate.get("additionalCommand") == "lake build <every compiledModules entry, batches of 40>"
             and isinstance(gate.get("leanVersion"), str)
             and gate["leanVersion"].startswith("Lean (version 4.33.0,")
             and isinstance(gate.get("completedAtUtc"), str), "stale or incomplete full Lean gate")
    providers = {}
    for module in sorted(modules + ["QuantumBlockEncoding", "Tests"]):
        path = ".lake/build/lib/lean/" + module.replace(".", "/") + ".olean"
        providers[path] = _sha(_bytes(root, path))
    return {"source_commit": SOURCE_COMMIT, "proof_inputs_sha256": PROOF_DIGEST,
            "toolchain": _bytes(root, "lean-toolchain").decode().strip(),
            "sources": sources, "compiled_modules": modules,
            "gate": {"path": GATE, "sha256_raw": _sha(gate_raw), "sha256_lf": _sha(_lf(gate_raw)),
                     "record": gate, "replayed_during_preparation": False},
            "local_provider_sha256_raw": providers,
            "provider_scope": "Observed local .olean bytes after the pinned gate; not authentication of build execution or transitive package provenance"}


def source_pairs(root, frozen):
    pairs = []
    changed = [p for p, old in frozen["input_hashes"].items() if _sha(_lf(_bytes(root, p))) != old]
    _require(len(changed) == 59 and "website/scripts/build_site.py" in changed, "frozen source delta differs")
    _pinned_current_files(root, changed)
    # The existing organizer-only case remains evidence, never a new exception.
    from qcb_migration import equivalent
    organizer_path = "website/scripts/build_site.py"
    ledger = read_json(_path(root, B + "manifests/integration-20261022/compatibility.json"))["inputs"][organizer_path]
    organizer_old = _lf(_git(root, "show", ledger["original_commit"] + ":" + organizer_path))
    organizer_current = _bytes(root, organizer_path)
    _require(ledger["kind"] == "source" and ledger["original_sha256"] == frozen["input_hashes"][organizer_path]
             and _sha(organizer_old) == ledger["original_sha256"]
             and _sha(_lf(organizer_current)) == ledger["current_sha256"]
             and equivalent(organizer_old.decode(), organizer_current.decode(), organizer_path),
             "existing organizer compatibility no longer verifies")
    for path in sorted(set(changed) - {"website/scripts/build_site.py"}):
        before = _lf(_git(root, "show", OLD_COMMIT + ":" + path))
        old, now = frozen["input_hashes"][path], _sha(_lf(_bytes(root, path)))
        _require(_sha(before) == old and old != now, "old/current source pair does not match pinned context")
        pairs.append({"pair_id": "source-pair:" + digest([path, old, now]), "path": path,
                      "old_commit": OLD_COMMIT, "old_sha256_lf": old, "current_sha256_lf": now,
                      "semantic_association": "PENDING_DISTINCT_INDEPENDENT_REVIEW"})
    _require(len(pairs) == 58, "exact 58 source pairs required")
    return pairs


def operative_bindings(root, pairs):
    policy = read_json(_path(root, B + "shared/current-policy.json"))
    artifacts = {B + "reports/textbook-v1/formal-view-review.json",
                 B + "tracks/lean/views/native-v1.json", B + "reports/textbook-v1/formal-native/comparison.json"}
    def refs(row):
        for key in ("repair", "review"):
            if key in row:
                artifacts.add(B + row[key])
        if row.get("prior_withdrawal"):
            refs(row["prior_withdrawal"])
    for key in ("answer_successors", "question_successors", "withdrawals"):
        for row in policy.get(key, []):
            refs(row)
    artifacts.update(p.relative_to(root).as_posix() for p in
                     (root / B / "reports/textbook-v1/reader-reviews").glob("*.json"))
    by_path = {p["path"]: p for p in pairs}
    rows = []
    def visit(value, artifact, pointer="", scope=None):
        if isinstance(value, dict):
            scope = dict(scope or {})
            for key in ("core_id", "view_id", "key"):
                if isinstance(value.get(key), str):
                    scope[key] = value[key]
            path = value.get("path", value.get("file"))
            expected = value.get("sha256_lf")
            if isinstance(path, str) and isinstance(expected, str) and OPERATIVE.match(pointer):
                current = _sha(_lf(_bytes(root, path)))
                if expected != current:
                    pair = by_path.get(path)
                    _require(pair is not None and pair["old_sha256_lf"] == expected
                             and pair["current_sha256_lf"] == current, "unreviewed source pair at operative use-site")
                    rows.append({"artifact": artifact, "pointer": pointer, **scope,
                                 "source": path, "pair_id": pair["pair_id"],
                                 "expected_sha256_lf": expected, "current_sha256_lf": current,
                                 "association_review": "PENDING"})
            for key, child in value.items():
                visit(child, artifact, pointer + "/" + key, scope)
        elif isinstance(value, list):
            for i, child in enumerate(value):
                visit(child, artifact, pointer + "/" + str(i), scope)
    for artifact in sorted(artifacts):
        visit(read_json(_path(root, artifact)), artifact)
    counts = Counter(r["source"] for r in rows)
    _require(len(rows) == 339 and len(counts) == 31 and len({r["artifact"] for r in rows}) == 135,
             "operative source-association scope drift")
    return {"use_sites": rows, "source_groups": [{"source": s, "pair_id": by_path[s]["pair_id"],
              "use_site_count": counts[s]} for s in sorted(counts)]}


def graph_crosswalk(root, frozen):
    current = snapshot(root)
    _pinned_current_files(root, list(current["input_hashes"]))
    old, new = ({n["id"]: n for n in s["nodes"]} for s in (frozen, current))
    _require(len(old) == 5153 and len(new) == 5233 and not old.keys() - new.keys(), "graph identity drift")
    for identity, record in old.items():
        _require({k: v for k, v in record.items() if k != "line"}
                 == {k: v for k, v in new[identity].items() if k != "line"},
                 "non-line frozen graph node change: " + identity)
    _require(frozen["hyperedges"] == current["hyperedges"], "changed or missing AND hyperedge tail")
    _require(all(e in current["edges"] for e in frozen["edges"]), "frozen graph edge removed")
    used = set()
    for name in ("data/public/nl-v12/release.json", "data/public/release-v3/items.json"):
        for item in read_json(_path(root, B + name)):
            used.update(item["target_nodes"] + item["supporting_nodes"])
    _require(len(used) == 472 and not used - new.keys(), "QA graph association changed")
    return {"mapping": "identity_for_every_frozen_node_id", "identity_node_ids_digest": digest(sorted(old)),
            "frozen_snapshot_id": frozen["snapshot_id"], "current_snapshot_id": current["snapshot_id"],
            "current_graph_digest": digest({k: current[k] for k in ("nodes", "edges", "hyperedges", "input_hashes")}),
            "frozen_edges_digest": digest(frozen["edges"]), "and_hyperedges_digest": digest(frozen["hyperedges"]),
            "frozen_node_count": len(old), "current_node_count": len(new),
            "added_node_ids": sorted(new.keys() - old.keys()), "new_node_admissions": [],
            "qa_nodes": [{"id": i, "source": old[i]["source"], "frozen_line": old[i].get("line"),
                          "current_line": new[i].get("line")} for i in sorted(used)],
            "review_status": "PENDING", "compiled_by_this_extractor": False}


def native_locators(root):
    batch = read_json(_path(root, B + "tracks/lean/views/native-v1.json"))
    old_packet, current_packet, locators = [], [], []
    for view in batch["views"]:
        old_texts, current_texts = [], []
        for excerpt in view["ambient_definitions"]:
            path, (first, last) = excerpt["path"], excerpt["lines"]
            _require((path, first, last) in NATIVE_RELOCATIONS, "unknown native source locator")
            start, end = NATIVE_RELOCATIONS[path, first, last]
            before = _git(root, "show", OLD_COMMIT + ":" + path).decode("utf-8").splitlines()
            after = _bytes(root, path).decode("utf-8").splitlines()
            original, now = "\n".join(before[first-1:last]), "\n".join(after[start-1:end])
            _require(original == now and not any(x in now for x in ("/-", "--")), "native literal decoder text changed")
            old_texts.append(original); current_texts.append(now)
            locators.append({"view_id": view["view_id"], "source": path, "frozen_lines": [first, last],
                             "current_lines": [start, end], "literal_text": now, "text_sha256": _sha(now.encode())})
        base = {"anonymous_id": view["anonymous_id"], "formal_context": view["formal_context"]}
        old_packet.append({**base, "ambient_definitions": old_texts})
        current_packet.append({**base, "ambient_definitions": current_texts})
    packet = {"schema_version": "qcb.source_blind_decode_packet.v1", "views": old_packet}
    current = {"schema_version": "qcb.source_blind_decode_packet.v1", "views": current_packet}
    decoder = read_json(_path(root, B + "reports/textbook-v1/formal-native/decoder.json"))
    _require(len(locators) == 7 and packet == current and decoder["packet_digest"] == digest(packet),
             "historical blinded packet does not equal relocated current context")
    return {"locators": locators, "historical_packet_digest": digest(packet),
            "current_literal_packet_digest": digest(current), "historical_decoder": decoder["decoder"],
            "historical_decoder_record_digest": digest(decoder), "new_decoder_run": False,
            "historical_verdict_promoted_to_current": False, "current_association_comparison": "PENDING",
            "literal_packet": current}


def pending_evidence(pairs):
    return {"independent_code_review": "PENDING", "graph_and_anchor_association_review": "PENDING",
            "native_current_association_comparison": "PENDING", "warmup_current_association_review": "PENDING",
            "source_pair_reviews": [{"pair_id": p["pair_id"], "status": "PENDING"} for p in pairs],
            "current_reference_runs": [{"id": name, "scope": scope, "runner": B + runner,
                                        "status": "NOT_RUN", "receipt": None} for name, scope, runner in REFERENCE_SCOPES],
            "historical_support_receipts": "Retained historical only; three optional support replays are not current observations"}


def prepare(root=R, version=VERSION):
    _require(version == VERSION, "unknown runtime association version")
    root = Path(root).resolve()
    protected = protected_artifacts(root)
    frozen = read_json(_path(root, B + "manifests/release-v3/snapshot.json"))
    context = proof_context(root)
    pairs = source_pairs(root, frozen)
    payload = {"schema_version": "qcb.runtime_association_preparation.v1", "version": VERSION,
               "preparation_revision": PREPARATION_REVISION,
               "previous_preparation_digest": PREVIOUS_PREPARATION_DIGEST,
               "status": "PREPARATION_ONLY_PENDING", "admitted": False, "current_benchmark_pass": False,
               "new_mathematical_cores": 0, "old_artifacts_modified": False,
               "authoring_base_commit": AUTHORING_BASE_COMMIT,
               "revision_boundary": "Runtime and actual gate remain pinned to32a5cc29; later authoring/integration commits are not relabelled runtime execution. New preparation code is bound by its pipeline hashes, pending distinct review.",
               "attribute_policy": {"source_commit": AUTHORING_BASE_COMMIT,
                   "root_gitattributes_sha256_lf": _sha(_lf(_bytes(root, ".gitattributes"))),
                   "resolution": "git check-attr --source; user/system attributes disabled; active info/attributes refused; no observed-newline inference"},
               "source_catalog_hash": SOURCE_CATALOG_HASH,
               "source_catalog_hash_scope": "Original catalog identity retained from sealed course fixtures; no current loader admission inferred",
               "historical_context": {"source_commit": OLD_COMMIT, "proof_inputs_sha256": OLD_PROOF_DIGEST,
                                      "toolchain": "leanprover/lean4:v4.29.1", "snapshot_id": frozen["snapshot_id"]},
               "protected_artifacts": protected, "current_context": context, "source_pairs": pairs,
               "operative_bindings": operative_bindings(root, pairs), "graph_crosswalk": graph_crosswalk(root, frozen),
               "native_decoder_relocation": native_locators(root), "pending_evidence": pending_evidence(pairs),
               "pipeline_sha256_lf": {p: _sha(_lf(_bytes(root, p))) for p in PIPELINE},
               "limitations": ["No historical loader, source check, verifier or scoring rule changed",
                               "No independent semantic review or new reference execution performed",
                               "No CURRENT pointer, loader/site/CI dispatch, admission API or benchmark pass",
                               "Protected canonical tasks/questions/answers/cores/splits/scores remain historical bytes"]}
    payload["runtime_association_digest"] = digest(payload)
    return payload


def validate_preparation(packet, root=R, version=VERSION):
    _require(version == VERSION, "unknown runtime association version")
    _require(isinstance(packet, dict), "malformed preparation packet")
    payload = deepcopy(packet)
    claimed = payload.pop("runtime_association_digest", None)
    _require(claimed == digest(payload), "preparation digest changed")
    expected = prepare(root, version)
    _require(packet == expected, "preparation content/context drift; no evidence may be promoted by editing metadata")
    return {"status": "PREPARATION_ONLY_PENDING", "version": VERSION,
            "runtime_association_digest": claimed, "source_catalog_hash": SOURCE_CATALOG_HASH,
            "admitted": False, "current_benchmark_pass": False, "new_mathematical_cores": 0,
            "pending_source_pair_reviews": 58, "pending_operative_use_sites": 339,
            "pending_current_reference_runs": len(REFERENCE_SCOPES),
            "meaning": "Preparation integrity only; independent reviews and current reference receipts remain absent"}
