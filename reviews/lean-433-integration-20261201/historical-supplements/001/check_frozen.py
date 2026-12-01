"""Read-only independent fixed-packet review. Never runs exporters/loaders/Lean.

Historical pure final producers are replayed on exact order-restored data.
Frozen exporter helpers are NOT treated as a general security boundary.
"""
from copy import deepcopy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import subprocess
import sys

WORK = Path(sys.argv[1]).resolve()
HISTORY = Path(sys.argv[2]).resolve()
PACKET = WORK / "lean433-qa-map-20261201"
SUPP = PACKET / "historical-supplements"
HEAD = "b5373332e9cdc8e1b4cfe997ccd8966d95fcaed5"
PROOF = "1e65e7d2984e4542ca2747837d71c516847e4e987d3bbd6c48b8a803eb36806e"
sha = lambda raw: hashlib.sha256(raw).hexdigest()
digest = lambda v: sha(json.dumps(v, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode())
read = lambda p: json.loads(p.read_bytes())
sys.dont_write_bytecode = True
env = {k: v for k, v in os.environ.items() if not re.fullmatch(r"GIT_CONFIG_(?:COUNT|PARAMETERS|KEY_\d+|VALUE_\d+)", k)}
env.update(GIT_NO_LAZY_FETCH="1", GIT_OPTIONAL_LOCKS="0")

def git(*args, data=None):
    return subprocess.run(["git", "-C", str(HISTORY), *args], input=data, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, env=env, check=True).stdout

assert sha((SUPP / "HANDOFF-001.md").read_bytes()) == "21d893d238b941ebd95e996a35346cb816f0594ea4e140b004eee02056c6138e"
freeze_raw = (SUPP / "freeze-001.json").read_bytes()
assert sha(freeze_raw) == "2ac224f1339699bc71986f54e982615d48ac6e842f78e441ed12d69423195190"
freeze = json.loads(freeze_raw)
for path, expected in freeze["files_sha256_raw"].items():
    assert sha((PACKET / path).read_bytes()) == expected
assert git("rev-parse", "HEAD").decode().strip() == HEAD
assert not git("status", "--porcelain", "--untracked-files=no")
receipts, receipt_hashes, checked_files = {}, {}, 0
for name, row in freeze["attempts"].items():
    folder = SUPP / name
    raw = (folder / "receipt.json").read_bytes()
    assert sha(raw) == row["receipt_sha256_raw"]
    receipt = json.loads(raw)
    assert receipt["status"] == row["status"] and receipt["current_runtime_admitted"] is False
    assert receipt["Lean_executed"] is False and receipt["private_assessment_loaded"] is False
    assert sha((folder / "helper.py").read_bytes()) == receipt["helper_sha256_raw"]
    for path, expected in receipt["files"].items():
        assert not Path(path).is_absolute() and ".." not in Path(path).parts and "\\" not in path
        assert (folder / path).resolve().is_relative_to(folder)
        assert sha((folder / path).read_bytes()) == expected
        checked_files += 1
    receipts[name], receipt_hashes[name] = receipt, sha(raw)
inventory = read(SUPP / "run-004/source-inventory.json")
assert len(inventory) == 2610
tree = {}
for line in git("ls-tree", "-rz", HEAD).split(b"\0"):
    if line:
        meta, path = line.split(b"\t", 1); mode, kind, oid = meta.decode().split()
        assert kind == "blob" and mode in {"100644", "100755"}
        tree[path.decode()] = (mode, oid)
assert set(tree) == set(inventory)
for path, row in inventory.items():
    assert tree[path] == (row["git_mode"], row["git_blob"])
    raw = (HISTORY / path).read_bytes()
    assert sha(raw) == row["sha256_raw"] and sha(raw.replace(b"\r\n", b"\n")) == row["sha256_lf"]
# One read-only batch checks actual retained Git object bytes, not only OID labels.
batch = git("cat-file", "--batch", data="".join(row["git_blob"] + "\n" for row in inventory.values()).encode())
offset = 0
for path, row in inventory.items():
    end = batch.index(b"\n", offset)
    oid, kind, size = batch[offset:end].decode().split(); size = int(size)
    blob = batch[end + 1:end + 1 + size]
    assert oid == row["git_blob"] and kind == "blob" and len(blob) == size
    assert sha(blob.replace(b"\r\n", b"\n")) == row["sha256_lf"]
    offset = end + size + 2
assert offset == len(batch)
command_counts = {}
for name in ("run-002", "run-003", "run-004"):
    receipt = receipts[name]
    assert read(SUPP / name / "source-inventory.json") == inventory
    assert receipt["tracked_source_inventory_digest"] == digest(inventory)
    for path, row in read(SUPP / name / "pipeline-sources.json").items():
        assert inventory[path] == row
    for command in read(SUPP / name / "commands.json"):
        argv = command["argv"] if isinstance(command, dict) else command
        index = 3 if argv[1:2] == ["-C"] else 1
        verb = argv[index]
        assert verb in {"rev-parse", "status", "ls-tree", "show", "cat-file", "check-attr", "merge-base"}
        assert not any(x.startswith(("--output", "--ext-diff", "--textconv", "--filters")) for x in argv)
        if verb == "merge-base":
            assert argv[index + 1] == "--is-ancestor"
        command_counts[verb] = command_counts.get(verb, 0) + 1
for argv in read(SUPP / "site-run-002/commands.json"):
    index = 3 if argv[1:2] == ["-C"] else 1
    verb = argv[index]
    assert verb in {"rev-parse", "status", "ls-tree", "show", "cat-file", "check-attr", "merge-base"}
    assert not any(x.startswith(("--output", "--ext-diff", "--textconv", "--filters")) for x in argv)
    if verb == "merge-base":
        assert argv[index + 1] == "--is-ancestor"
    command_counts[verb] = command_counts.get(verb, 0) + 1
for path, row in receipts["site-run-002"]["pipeline_sources"].items():
    assert inventory[path] == row

spec = importlib.util.spec_from_file_location("frozen_supplement", PACKET / "export_historical_supplements.py")
export = importlib.util.module_from_spec(spec); spec.loader.exec_module(export)
assert export.verify_observation(SUPP / "run-004")["verified_components"] == 17
assert sha((SUPP / "run-004/helper.py").read_bytes()) == sha((PACKET / "export_historical_supplements.py").read_bytes())
assert sha((SUPP / "run-004/test_historical_supplements.py").read_bytes()) == sha((PACKET / "test_historical_supplements.py").read_bytes())

def walk(value, pointer="", key=None):
    if isinstance(value, dict):
        for k, v in value.items():
            yield from walk(v, pointer + "/" + str(k).replace("~", "~0").replace("/", "~1"), k)
    elif isinstance(value, list):
        for i, v in enumerate(value):
            yield from walk(v, pointer + "/" + str(i), key)
    else:
        yield pointer, key, value

def at(value, pointer):
    current = value
    parts = pointer.split("/")[1:]
    for part in parts[:-1]:
        part = part.replace("~1", "/").replace("~0", "~")
        current = current[int(part)] if isinstance(current, list) else current[part]
    part = parts[-1].replace("~1", "/").replace("~0", "~")
    return current, int(part) if isinstance(current, list) else part

component_observations = {}
for name in export.COMPONENTS:
    original = read(SUPP / "run-004/private" / (name + ".json"))
    projection_path = SUPP / "run-004/public" / (name + ".json")
    projection = read(projection_path)
    frozen = freeze["components"][name]
    assert sha(projection_path.read_bytes()) == frozen["sha256_raw"]
    assert digest(original) == projection["original_payload_digest"] == frozen["original_payload_digest"]
    assert digest(projection["payload"]) == projection["projection_payload_digest"] == frozen["projection_payload_digest"]
    rebuilt = deepcopy(original)
    for transform in projection["transforms"]:
        parent, key = at(rebuilt, transform["pointer"])
        identity = parent[key]
        assert isinstance(identity, str) and re.fullmatch(r"/root(?:/[a-z0-9_]+)*", identity)
        assert key in export.IDENTITY_KEYS and sha(identity.encode()) == transform["original_utf8_sha256"]
        parent[key] = "sha256:" + sha(identity.encode())
    assert rebuilt == projection["payload"]
    expected_transforms = 54 if name == "workbook" else 2 if name in {"assessment-v2", "assessment-v3"} else 0
    assert len(projection["transforms"]) == frozen["transforms"] == expected_transforms
    # Follow prior-call receipt AND identical original file bytes to an actual
    # operation return. FAILED may be projection-only AFTER raw value was saved.
    chain = []; current = "run-004"
    while True:
        receipt = receipts[current]; row = receipt["components"][name]
        raw_path = "private/" + name + ".json"
        assert raw_path in receipt["files"]
        raw = (SUPP / current / raw_path).read_bytes()
        assert raw == (SUPP / "run-004" / raw_path).read_bytes()
        chain.append({"run": current, "receipt_sha256_raw": receipt_hashes[current], "component_status": row["status"]})
        origin = row.get("origin")
        if not origin:
            # Failed projection rows discarded their origin metadata, but the
            # retained helper and prior receipt expose the exact branch. Do
            # not relabel a reused raw result as a fresh run003 call.
            previous_hash = receipt.get("prior_actual_observation_receipt_sha256_raw")
            previous = next((k for k, v in receipt_hashes.items() if v == previous_hash), None)
            if previous and raw_path in receipts[previous]["files"]:
                helper = (SUPP / current / "helper.py").read_text()
                assert 'if previous and old_path in previous[1]["files"]:' in helper
                assert helper.index('receipt["files"][private] = write') < helper.index('validate_export_contract(name, value)', helper.index('receipt["files"][private] = write'))
                chain[-1]["origin_reconstructed_from_saved_helper_and_prior_raw_file"] = True
                assert sha(raw) == receipts[previous]["files"][raw_path]
                current = previous
                continue
        if not origin or origin["kind"] == "ACTUAL_UNCHANGED_LOADER_CALL_THIS_RUN":
            assert current in {"run-002", "run-003"}
            break
        previous = next(k for k, v in receipt_hashes.items() if v == origin["receipt_sha256_raw"])
        assert origin["payload_sha256_raw"] == receipts[previous]["files"][raw_path] == sha(raw)
        current = previous
    component_observations[name] = {"transforms": expected_transforms, "original_payload_digest": digest(original),
                                    "projection_payload_digest": digest(rebuilt), "actual_return_reuse_chain": chain}

site = SUPP / "site-run-002"
assert receipts["site-run-002"]["source_observation_receipt_sha256_raw"] == receipt_hashes["run-004"]
for name, frozen in freeze["site_payloads"].items():
    original = read(site / "private" / (name + ".json"))
    public_path = site / "public" / (name + ".json")
    public = read(public_path)
    assert sha(public_path.read_bytes()) == frozen["sha256_raw"]
    assert original == public["payload"] and public["transforms"] == []
    assert digest(original) == public["original_payload_digest"] == public["projection_payload_digest"] == frozen["original_payload_digest"] == frozen["projection_payload_digest"]
    export.validate_projection(original, public, assessment=name.startswith("assessment-v"))

# Independent finite output scan: every TeX-shaped drive exception is logged
# by pointer/hash, not silently treated as a general path-safety theorem.
drive_shapes = []
for folder in (SUPP / "run-004/public", site / "public"):
    for path in folder.glob("*.json"):
        for pointer, key, value in walk(read(path)):
            if not isinstance(value, str):
                continue
            assert not re.search(r"(?:^|[\s\"'(<])/(?:root|home|Users|etc|tmp|var)/", value)
            assert not re.search(r"\\\\[A-Za-z0-9_.-]+\\(?:share|Users|private|home)\\", value)
            for match in re.finditer(r"(?i)(?<![A-Za-z0-9_])[A-Z]:[\\/]", value):
                tail = value[match.start():]
                assert key in export.MATH_TEXT_KEYS
                assert re.match(r"[A-Za-z]:\\(?:(?:mathbb|mathcal|mathrm|mathbf|mathsf)(?:\{[A-Za-z]+\}| [A-Za-z])|[,;!:])", tail)
                assert not re.search(r"\\(?:private|Users|home|secret|tmp)(?:\\|/)", tail, re.I)
                drive_shapes.append({"file": path.relative_to(SUPP).as_posix(), "pointer": pointer, "string_sha256": sha(value.encode())})

# Only unchanged old PURE producers below; no constructor/loader/export write.
sys.path[:0] = [str(HISTORY), str(HISTORY / "website/scripts"), str(HISTORY / "benchmarks/quantumcomputingbench/src")]
from website.scripts.qcb_assessment_reader import publication_record, training_package
from website.scripts.qcb_lean_qa_reader import _artifacts
from qcb_assessment_training import apply_profile, core_bindings, training_fingerprint
from qcb_bench_runtime import verify_downloads
from qcb_nonlean_workbook import verify_downloads as verify_workbook
from proof_inputs import proof_input_digest
assert proof_input_digest(HISTORY) == PROOF

def audit(event, args):
    if event in {"subprocess.Popen", "socket.connect", "socket.bind", "socket.getaddrinfo"}:
        raise RuntimeError("No process/network during pure final-producer verification")
    if event == "open" and isinstance(args[0], (str, os.PathLike)):
        mode, flags = args[1:3]
        assert not (isinstance(mode, str) and any(c in mode for c in "wax+"))
        assert not (isinstance(flags, int) and flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND))
sys.addaudithook(audit)
raw_component = lambda name: read(SUPP / "run-004/private" / (name + ".json"))
registry_sorted = raw_component("runtime-v4")
orders = read(site / "registry-key-order.json"); used = set()
def restore(value, pointer=""):
    if isinstance(value, dict):
        keys = orders[pointer]; used.add(pointer)
        assert len(keys) == len(value) and set(keys) == set(value)
        return {k: restore(value[k], pointer + "/" + k.replace("~", "~0").replace("/", "~1")) for k in keys}
    if isinstance(value, list):
        return [restore(v, pointer + "/" + str(i)) for i, v in enumerate(value)]
    return value
registry = restore(registry_sorted)
assert registry == registry_sorted and used == set(orders)
downloads = raw_component("v4-lean-downloads")
baseline = training_package(registry, downloads["train-references.json"], HEAD)
assert baseline == read(site / "private/assessment-site-baseline.json")
profiles = raw_component("family-holdout-profile")["profile_registry"]
family = apply_profile(baseline, core_bindings(registry), profiles["profile"])
assert family == read(site / "private/assessment-site-family-holdout.json")
sorted_baseline = training_package(registry_sorted, downloads["train-references.json"], HEAD)
assert training_fingerprint(sorted_baseline) != training_fingerprint(baseline)
try:
    apply_profile(sorted_baseline, core_bindings(registry_sorted), profiles["profile"])
except ValueError as error:
    assert str(error) == "training profile does not match the exact baseline export"
else:
    raise AssertionError("canonical-sort predecessor must remain rejected")
assert read(SUPP / "site-run-001/private/failure.json")["message"] == "training profile does not match the exact baseline export"
for number in (2, 3):
    assert publication_record(raw_component("assessment-v" + str(number)), HEAD) == read(site / "private" / ("assessment-v" + str(number) + "-publication.json"))
v5 = raw_component("v5-companion")
assert _artifacts(v5[0], v5[2]) == read(site / "private/v5-companion-artifacts.json")
assert verify_downloads(site / "private/runtime-downloads", registry)["passed"] is True
verify_workbook(site / "private/workbook-downloads", raw_component("workbook")["workbook"])
download_index = read(site / "download-index.json")
for group, files in download_index.items():
    assert set(files) == {p.name for p in (site / "private" / group).iterdir()}
    for name, row in files.items():
        raw = (site / "private" / group / name).read_bytes()
        assert len(raw) == row["bytes"] and sha(raw) == row["sha256_raw"]
        if name.endswith(".pdf"):
            assert inventory[row["pinned_public_source"]]["sha256_raw"] == sha(raw)

guard_probe = {"question": r"Use C:\mathbb{C}\private\secret.txt"}
assert export.project_public(guard_probe)["payload"] == guard_probe
export.validate_git_read(["git", "show", "--output=synthetic-file", "HEAD"])
assessment2 = raw_component("assessment-v2"); assessment3 = raw_component("assessment-v3")
assert raw_component("stable-readiness-obligations")["stable"] is False
for path, row in inventory.items():
    assert sha((HISTORY / path).read_bytes()) == row["sha256_raw"]
print(json.dumps({"reviewer_identity": "agent-task:lean433-publication-audit",
                  "status": "FIXED_HISTORICAL_PACKET_VERIFIED_NOT_GENERAL_HELPER_SECURITY_OR_CURRENT_ADMISSION",
                  "handoff_sha256_raw": "21d893d238b941ebd95e996a35346cb816f0594ea4e140b004eee02056c6138e",
                  "freeze_sha256_raw": sha(freeze_raw), "historical_commit": HEAD, "historical_proof_digest": PROOF,
                  "tracked_raw_lf_and_actual_git_blobs_checked": len(inventory), "receipt_bound_files_checked": checked_files,
                  "actual_saved_git_command_verbs_checked": command_counts,
                  "component_observations": component_observations,
                  "receipt_hashes": receipt_hashes,
                  "order_sensitive_pure_final_producers_replayed": True, "dictionary_order_entries_restored": len(orders),
                  "historical_stable_flag_false_preserved": True,
                  "canonical_sorted_profile_rejection_reproduced": True,
                  "actual_mathematical_drive_lexemes_inspected": drive_shapes,
                  "historical_epochs": {"v2_reference_commit": assessment2["qualification"]["tested_code_commit"],
                      "v3_extension_commit": assessment3["extension_qualification"]["source_commit"],
                      "sparse_reference_commit": raw_component("sparse-assessment")["qualification"]["source_commit"]},
                  "generic_guard_findings": ["TeX-masked synthetic drive path accepted", "Git show --output accepted by verb-only guard; never executed"],
                  "helper_general_safety_approved": False, "private_dirs_or_PDF_approved_for_copy": False,
                  "private_bank_loaded": False, "Lean_invoked": False, "current_runtime_admitted": False,
                  "new_actual_loader_execution_claim": False}, indent=2))
