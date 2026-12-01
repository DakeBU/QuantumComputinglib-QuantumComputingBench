"""Actual unchanged historical supplementary loaders; metadata only, no Lean.

All data is first stored privately. Public copying is a separate fail-closed
projection, preserving original/projection identities and historical epochs.
No private assessment bank loader, full historical items export, or current
qualification is supported. Failed runs are immutable observations too.
"""
from __future__ import annotations
import argparse
from copy import deepcopy
import hashlib
import importlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time

HEAD = "b5373332e9cdc8e1b4cfe997ccd8966d95fcaed5"
PROOF = "1e65e7d2984e4542ca2747837d71c516847e4e987d3bbd6c48b8a803eb36806e"
CATALOG = "5269b9f2521e3bf14db293fea34895f6e44a387c2479c164407b4d16dd9a2247"
IDENTITY_KEYS = {"author_identity", "reviewer_identity", "decoder_identity", "source_comparer_identity",
                 "reviewer", "author", "source_reviewer_identity", "answer_reviewer_identity"}
PRIVATE_KEYS = {"private_bank", "private_questions", "assessment_questions", "neutral_questions",
                "authored_reference_private", "private_qualification", "private_owned_qualification",
                "private_items", "full_items", "api_key", "access_token", "password", "secret"}
ASSESSMENT_CONTENT_KEYS = {"question", "reference_answer", "reference_proof", "gold", "formal_context", "proposition",
                           "answer", "statement", "neutral_statement", "target"}
COMPONENTS = ("runtime-v4", "workbook", "assessment-v2", "assessment-v3", "sparse-assessment",
              "baseline-training", "family-holdout-profile", "course-v4", "course-v5", "course-v6", "course-v7",
              "v4-lean-downloads", "v5-companion", "v6-companion", "v7-companion", "sparse-training",
              "stable-readiness-obligations")
MATH_TEXT_KEYS = {"question", "reference_answer", "claim", "tex", "criterion", "explanation", "answer", "content"}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def digest(value):
    return sha(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode())


def encoded(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode()


def write(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(encoded(value))
    return sha(path.read_bytes())


def pointer_part(key):
    return str(key).replace("~", "~0").replace("/", "~1")


def project_public(value, *, assessment=False):
    """Only known role-ID encoding is allowed; unknown sensitivity is refused.

    Values themselves never enter a rejection message. Source value hashes,
    exact JSON pointers and lossless equality-preserving hash identities expose
    what changed, without copying a path-shaped review role into public output.
    """
    transforms = []
    def visit(current, pointer="", key=None):
        if isinstance(current, dict):
            require(not ({str(k).casefold() for k in current} & PRIVATE_KEYS), "unknown sensitive field in export")
            require(all(isinstance(k, str) and not re.search(r"(?i)(?:[A-Z]:[\\/]|^/(?:root|home|Users)/|^\\\\)", k)
                        for k in current), "absolute/sensitive metadata key is forbidden")
            for field in ("private_files_sha256", "private_files_sha256_lf"):
                if field in current:
                    require(isinstance(current[field], dict) and all(isinstance(v, str) and re.fullmatch(r"[0-9a-f]{64}", v)
                            for v in current[field].values()), "private file commitments must contain hashes only")
            if assessment:
                require(not (set(current) & ASSESSMENT_CONTENT_KEYS), "private assessment content is forbidden")
            return {k: visit(v, pointer + "/" + pointer_part(k), k) for k, v in current.items()}
        if isinstance(current, (list, tuple)):
            return [visit(v, pointer + "/" + str(i), key) for i, v in enumerate(current)]
        if not isinstance(current, str):
            return current
        # Exact agent identities are metadata, not local machine paths. Hashing
        # is explicit, equality-preserving and separately bound to original data.
        if re.fullmatch(r"/root(?:/[a-z0-9_]+)*", current):
            require(key in IDENTITY_KEYS, "unrecognized path-shaped identity field")
            transformed = "sha256:" + sha(current.encode())
            transforms.append({"pointer": pointer, "original_utf8_sha256": sha(current.encode()),
                               "projection": "sha256_utf8_of_exact_historical_role_identity"})
            return transformed
        scan = current
        if key in MATH_TEXT_KEYS:
            # A typed mathematical domain such as V:\mathbb{C} is not a drive.
            # Only this explicit TeX grammar is classified; payload bytes are
            # NEVER rewritten. Unknown paths, including inside math, still fail.
            scan = re.sub(r"([A-Za-z]):\\(?:mathbb|mathcal|mathrm|mathbf|mathsf)(?:\{[A-Za-z]+\}| [A-Za-z])",
                          r"\1:<TeX-domain>", scan)
            scan = re.sub(r"([A-Za-z]):\\[,;!:]", r"\1:<TeX-spacing>", scan)
        require(not re.search(r"(?i)(?:(?<![A-Za-z0-9_])[A-Z]:[\\/]|\\\\[A-Za-z0-9_.-]+[\\/][A-Za-z0-9_.$ -]+)", scan),
                "local drive or network path is forbidden")
        require(not re.search(r"(?:^|[\s\"'(<])/(?:[A-Za-z0-9_.-]+/)+[A-Za-z0-9_.-]+", current),
                "local absolute path is forbidden")
        return current
    projected = visit(value)
    return {"schema_version": "qcb.historical_supplement_projection.v1",
            "epoch": "HISTORICAL_PINNED_SOURCE_NOT_CURRENT_RUNTIME",
            "historical_source_commit": HEAD, "current_runtime_admitted": False,
            "original_payload_digest": digest(value), "projection_payload_digest": digest(projected),
            "transforms": transforms, "payload": projected}


def validate_projection(original, projection, *, assessment=False):
    require(projection == project_public(original, assessment=assessment), "projection/original identity mismatch")


def validate_git_read(argv):
    require(isinstance(argv, (list, tuple)) and argv and Path(argv[0]).name.lower() in {"git", "git.exe"},
            "metadata export permits Git reads only; no compiler/model/shell subprocess")
    index = 3 if len(argv) > 1 and argv[1] == "-C" else 1
    require(len(argv) > index and argv[index] in {"rev-parse", "status", "ls-tree", "show", "cat-file", "check-attr", "merge-base"},
            "unsupported Git operation")
    if argv[index] == "merge-base":
        require(len(argv) > index + 1 and argv[index + 1] == "--is-ancestor", "ancestry observation only")


def validate_export_contract(name, value):
    """Small output-shape checks, in addition to unchanged historical loaders."""
    require(name in COMPONENTS, "unknown supplementary component")
    require(value is not None, "expected historical feature is absent")
    if name == "runtime-v4":
        require(value["source_commit"] == HEAD and value["source_tree_dirty"] is False,
                "historical runtime checkout identity drift")
        require(value["source_identities"]["catalog_hash"] == CATALOG
                and value["source_identities"]["proof_inputs_sha256"] == PROOF
                and value["source_identities"]["lean_toolchain"] == "leanprover/lean4:v4.29.1",
                "historical runtime scientific epoch changed")
        tasks = value["tasks"]
        require(len(tasks) == 235 and len({t["task_id"] for t in tasks}) == 235
                and sum(t["track"] == "lean" for t in tasks) == 21
                and sum(t["track"] == "nonlean" for t in tasks) == 198
                and sum(t["track"] == "semantic" for t in tasks) == 16,
                "historical registry task membership changed")
    elif name.startswith("course-v"):
        count = {"course-v4": 21, "course-v5": 23, "course-v6": 25, "course-v7": 29}[name]
        require(len(value["plan"]["entries"]) == len(value["views"]) == count
                and value["coverage"]["distinct_shared_cores"] == count,
                "historical cumulative course membership changed")
    elif name in {"baseline-training", "family-holdout-profile", "sparse-training"}:
        package = value["package"]
        require(package["split"] == "train" and package.get("training_launched", False) is False
                and all(row["split"] == "train" for row in package["nl_and_semantic_examples"] + package["lean_examples"]),
                "historical training export leaked an evaluation split")
    project_public(value, assessment=name in {"assessment-v2", "assessment-v3", "sparse-assessment"})


def verify_observation(directory):
    """Recheck an exact observed packet; never interpret historical flags as current."""
    directory = Path(directory).resolve()
    receipt = json.loads((directory / "receipt.json").read_bytes())
    require(receipt["status"] == "HISTORICAL_SUPPLEMENTS_EXPORTED_NOT_CURRENT_QUALIFICATION"
            and receipt["historical_source_commit"] == HEAD and receipt["historical_proof_inputs_sha256"] == PROOF
            and receipt["source_catalog_hash"] == CATALOG and receipt["current_runtime_admitted"] is False
            and receipt["Lean_executed"] is False and receipt["private_assessment_loaded"] is False
            and receipt["full_historical_items_exported"] is False
            and receipt["historical_checkout_clean_before_after"] is True,
            "not a complete historical-only observation")
    require(set(receipt["components"]) == set(COMPONENTS), "missing/extra historical component")
    for relative, expected in receipt["files"].items():
        require(not Path(relative).is_absolute() and ".." not in Path(relative).parts and "\\" not in relative
                and (directory / relative).resolve().is_relative_to(directory), "unsafe observation file locator")
        require(sha((directory / relative).read_bytes()) == expected, "observation byte drift")
    source = json.loads((directory / "source-inventory.json").read_bytes())
    require(len(source) == receipt["historical_tracked_files"] == 2610
            and digest(source) == receipt["tracked_source_inventory_digest"], "historical inventory drift")
    for name in COMPONENTS:
        row = receipt["components"][name]
        require(row["status"] == "HISTORICAL_LOADER_VALIDATED", "historical component unresolved")
        original = json.loads((directory / ("private/" + name + ".json")).read_bytes())
        projected = json.loads((directory / ("public/" + name + ".json")).read_bytes())
        require(digest(original) == row["original_payload_digest"], "original component identity drift")
        validate_export_contract(name, original)
        validate_projection(original, projected, assessment=name in {"assessment-v2", "assessment-v3", "sparse-assessment"})
    return {"status": receipt["status"], "verified_components": len(COMPONENTS), "current_runtime_admitted": False}


def load_reuse(directory, source_inventory):
    """Reuse completed ACTUAL historical calls, never a failed/missing call.

    Run002's projection rejected known author identities after writing the
    successful loader result. Preserve that rejection; do not rerun expensive
    unchanged pure loaders solely to encode a metadata role differently.
    """
    directory = Path(directory).resolve()
    receipt_raw = (directory / "receipt.json").read_bytes()
    receipt = json.loads(receipt_raw)
    require(receipt["historical_source_commit"] == HEAD and receipt["historical_proof_inputs_sha256"] == PROOF
            and receipt["historical_checkout_clean_before_after"] is True
            and receipt["tracked_source_inventory_digest"] == digest(source_inventory)
            and receipt["helper_sha256_raw"] == sha((directory / "helper.py").read_bytes())
            and receipt["Lean_executed"] is False and receipt["private_assessment_loaded"] is False,
            "reuse requires exact completed historical observation/source/helper identities")
    require(all(sha((directory / path).read_bytes()) == expected for path, expected in receipt["files"].items()),
            "prior observation file drift")
    return directory, receipt, sha(receipt_raw)


def run(root, output, reuse=None):
    root, output = Path(root).resolve(), Path(output).resolve()
    require(not output.is_relative_to(root), "private output must stay outside historical checkout")
    output.mkdir(parents=True, exist_ok=False)
    (output / "private").mkdir()
    os.environ["GIT_NO_LAZY_FETCH"] = "1"
    os.environ["GIT_OPTIONAL_LOCKS"] = "0"
    sys.dont_write_bytecode = True
    source_opens = set()
    def audit_open(event, arguments):
        if event != "open" or not arguments or not isinstance(arguments[0], (str, os.PathLike)):
            return
        path = Path(arguments[0]).resolve()
        if not path.is_relative_to(root):
            return
        relative = path.relative_to(root).as_posix()
        mode, flags = arguments[1:3]
        require(not (isinstance(mode, str) and any(c in mode for c in "wax+"))
                and not (isinstance(flags, int) and flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND)),
                "historical checkout writes are forbidden")
        require(not ({part.lower() for part in path.parts} & {".lake", "_out"}),
                "metadata-only historical export cannot read providers/local build outputs")
        source_opens.add(relative)
    sys.addaudithook(audit_open)
    # Process-local removal only: Windows mock.dict environment restoration can
    # drop empty app-injected values. Never log values or modify Git/OS config.
    removed = [key for key in os.environ if re.fullmatch(r"GIT_CONFIG_(?:COUNT|PARAMETERS|KEY_\d+|VALUE_\d+)", key)]
    for key in removed:
        os.environ.pop(key, None)
    commands = []
    real_popen = subprocess.Popen
    class ObservedPopen(real_popen):
        # Keep Popen a CLASS: importing asyncio on Windows subclasses it.
        def __init__(self, argv, *args, **kwargs):
            validate_git_read(argv)
            self.observation = {"argv": [str(a).replace(str(root), "<historical-checkout>").replace(root.as_posix(), "<historical-checkout>") for a in argv], "exit_code": None}
            commands.append(self.observation)
            super().__init__(argv, *args, **kwargs)
        def wait(self, *args, **kwargs):
            code = super().wait(*args, **kwargs)
            self.observation["exit_code"] = code
            return code
    subprocess.Popen = ObservedPopen
    def git(*args):
        return subprocess.check_output(["git", "-C", str(root), *args], stderr=subprocess.PIPE)
    def inventory():
        result = {}
        for row in git("ls-tree", "-r", "-z", HEAD).split(b"\0"):
            if not row:
                continue
            meta, relative = row.split(b"\t", 1)
            mode, kind, oid = meta.decode().split(); path = relative.decode()
            require(kind == "blob" and mode in {"100644", "100755"}, "unsupported source tree entry")
            raw = (root / path).read_bytes()
            result[path] = {"git_blob": oid, "git_mode": mode, "sha256_raw": sha(raw), "sha256_lf": sha(raw.replace(b"\r\n", b"\n"))}
        return result
    receipt = {"schema_version": "qcb.historical_supplement_observation.v1", "status": "RUNNING",
        "historical_source_commit": HEAD, "historical_proof_inputs_sha256": PROOF, "source_catalog_hash": CATALOG,
        "current_runtime_admitted": False, "Lean_executed": False, "model_calls": 0, "private_assessment_loaded": False,
        "full_historical_items_exported": False, "helper_sha256_raw": sha(Path(__file__).read_bytes()),
        "process_local_git_packet_keys_removed": len(removed), "components": {}, "files": {}}
    started = time.monotonic(); before = None; raw_values = {}
    try:
        require(git("rev-parse", "HEAD").decode().strip() == HEAD
                and not git("status", "--porcelain", "--untracked-files=no"), "historical checkout must be clean at exact pin")
        before = inventory()
        previous = load_reuse(reuse, before) if reuse is not None else None
        if previous:
            receipt["prior_actual_observation_receipt_sha256_raw"] = previous[2]
        sys.path[:0] = [str(root), str(root / "website/scripts"), str(root / "benchmarks/quantumcomputingbench/src"),
                        str(root / "benchmarks/quantumcomputingbench/scripts")]
        from proof_inputs import proof_input_digest
        from qcb_curriculum import load_catalog, stable_readiness
        require(proof_input_digest(root) == PROOF, "historical proof inputs drift")
        catalog, _, _ = load_catalog()  # Full items never serialized or projected.
        require(catalog["catalog_hash"] == CATALOG, "historical catalog identity drift")
        from qcb_bench_runtime import build_registry
        from qcb_nonlean_workbook import load_workbook, check_publication_sources, download_payloads
        from qcb_assessment_bank import public_status as v2_status
        from qcb_assessment_v3 import public_status as v3_status
        import qcb_sparse_study as sparse
        from assessment import _training
        from qcb_assessment_training import PROFILES, apply_profile, core_bindings, training_fingerprint
        from qcb_core import read_json
        from qcb_lean_course import export_course
        from website.scripts import qcb_lean_downloads, qcb_lean_qa_reader, qcb_linear_circuit_reader, qcb_circuit_basics_reader
        def workbook():
            value = load_workbook(); check_publication_sources(value, HEAD)
            payloads = download_payloads(value); files = {}
            for name, raw in payloads.items():
                require(Path(name).name == name, "unsafe workbook download name")
                target = output / "private/workbook-downloads" / name
                target.parent.mkdir(exist_ok=True)
                with target.open("xb") as stream:
                    stream.write(raw)
                files[name] = {"sha256_raw": sha(raw), "bytes": len(raw), "private_file": "private/workbook-downloads/" + name}
            return {"workbook": value, "downloads": files}
        def course(number):
            module = importlib.import_module("lean_course_v" + str(number))
            plan, views, cat, graph, coverage = module.load_course()
            return {"plan": plan, "views": views, "coverage": coverage,
                "exports": {split: export_course(plan, views, cat, graph, split=split) for split in ("train", "dev", "test_public")}}
        def baseline():
            value = _training()
            return {"package": value, "training_fingerprint": training_fingerprint(value)}
        def family():
            profiles = read_json(PROFILES); package = apply_profile(_training(), core_bindings(build_registry()), profiles["profile"])
            return {"package": package, "profile_registry": profiles, "core_bindings": core_bindings(build_registry())}
        def sparse_training():
            value = importlib.import_module("lean_qa_training").export()
            return {"package": value}
        operations = {
            "runtime-v4": ("qcb_bench_runtime.build_registry()", build_registry),
            "workbook": ("qcb_nonlean_workbook.load_workbook/check_publication_sources/download_payloads", workbook),
            "assessment-v2": ("qcb_assessment_bank.public_status()", v2_status),
            "assessment-v3": ("qcb_assessment_v3.public_status()", v3_status),
            "sparse-assessment": ("qcb_sparse_study.load_seal/validate_qualification", lambda: {"seal": sparse.load_seal(), "qualification": sparse.validate_qualification()}),
            "baseline-training": ("assessment._training()", baseline),
            "family-holdout-profile": ("qcb_assessment_training.apply_profile(actual baseline,bindings,profile)", family),
            **{"course-v" + str(n): ("lean_course_v" + str(n) + ".load_course(); qcb_lean_course.export_course(all splits)", lambda n=n: course(n)) for n in (4, 5, 6, 7)},
            "v4-lean-downloads": ("website.scripts.qcb_lean_downloads.expected_downloads()", qcb_lean_downloads.expected_downloads),
            "v5-companion": ("website.scripts.qcb_lean_qa_reader.publication(historical HEAD)", lambda: qcb_lean_qa_reader.publication(HEAD)),
            "v6-companion": ("website.scripts.qcb_linear_circuit_reader.publication(historical HEAD)", lambda: qcb_linear_circuit_reader.publication(HEAD)),
            "v7-companion": ("website.scripts.qcb_circuit_basics_reader.publication(historical HEAD)", lambda: qcb_circuit_basics_reader.publication(HEAD)),
            "sparse-training": ("lean_qa_training.export()", sparse_training),
            "stable-readiness-obligations": ("qcb_curriculum.stable_readiness(catalog)", lambda: stable_readiness(catalog))}
        for name in COMPONENTS:
            entrypoint, operation = operations[name]; tick = time.monotonic()
            try:
                old_path = "private/" + name + ".json"
                # A prior raw result exists ONLY after its unchanged operation
                # returned. Missing/blocked calls are executed afresh, never
                # inferred from success summaries or counts.
                if previous and old_path in previous[1]["files"]:
                    value = json.loads((previous[0] / old_path).read_bytes())
                    origin = {"kind": "ACTUAL_PRIOR_CALL_SAME_EXACT_HISTORICAL_CONTEXT",
                              "receipt_sha256_raw": previous[2], "payload_sha256_raw": previous[1]["files"][old_path]}
                    if name == "workbook":
                        for file in value["downloads"].values():
                            raw = (previous[0] / file["private_file"]).read_bytes()
                            require(sha(raw) == file["sha256_raw"], "prior workbook bytes drift")
                            target = output / file["private_file"]; target.parent.mkdir(parents=True, exist_ok=True)
                            with target.open("xb") as stream:
                                stream.write(raw)
                else:
                    value = operation()
                    origin = {"kind": "ACTUAL_UNCHANGED_LOADER_CALL_THIS_RUN"}
                private = "private/" + name + ".json"
                receipt["files"][private] = write(output / private, value)
                raw_values[name] = value
                validate_export_contract(name, value)
                receipt["components"][name] = {"status": "HISTORICAL_LOADER_VALIDATED", "entrypoint": entrypoint,
                    "original_payload_digest": digest(value), "private_payload": private, "origin": origin}
            except Exception as error:
                write(output / ("private/" + name + "-failure.json"), {"type": type(error).__name__, "message": str(error)})
                receipt["components"][name] = {"status": "FAILED", "entrypoint": entrypoint, "error_type": type(error).__name__,
                    "error_message_sha256": sha(str(error).encode())}
            receipt["components"][name]["elapsed_seconds"] = time.monotonic() - tick
            print(json.dumps({"component": name, "status": receipt["components"][name]["status"]}), flush=True)
        require(git("rev-parse", "HEAD").decode().strip() == HEAD and not git("status", "--porcelain", "--untracked-files=no")
                and proof_input_digest(root) == PROOF and inventory() == before, "historical checkout changed during export")
        receipt["historical_checkout_clean_before_after"] = True
        receipt["tracked_source_inventory_digest"] = digest(before)
        receipt["historical_tracked_files"] = len(before)
        receipt["files"]["source-inventory.json"] = write(output / "source-inventory.json", before)
        require(all(row["status"] == "HISTORICAL_LOADER_VALIDATED" for row in receipt["components"].values()),
                "one or more historical loaders/projections failed; no public payload copied")
        # No public data is written until every candidate passes strict scanning.
        projected = {name: project_public(value, assessment=name in {"assessment-v2", "assessment-v3", "sparse-assessment"})
                     for name, value in raw_values.items()}
        for name, value in projected.items():
            receipt["files"]["public/" + name + ".json"] = write(output / ("public/" + name + ".json"), value)
        receipt["status"] = "HISTORICAL_SUPPLEMENTS_EXPORTED_NOT_CURRENT_QUALIFICATION"
    except Exception as error:
        receipt["status"] = "HISTORICAL_SUPPLEMENT_EXPORT_FAILED"
        receipt["failure_type"] = type(error).__name__
        receipt["failure_message_sha256"] = sha(str(error).encode())
        write(output / "private/export-failure.json", {"type": type(error).__name__, "message": str(error)})
    finally:
        receipt["elapsed_seconds"] = time.monotonic() - started
        loaded = {}
        for module in tuple(sys.modules.values()):
            path = getattr(module, "__file__", None)
            if path and Path(path).suffix == ".py" and Path(path).resolve().is_relative_to(root):
                relative = Path(path).resolve().relative_to(root).as_posix()
                require(before is not None and relative in before, "untracked code entered historical export")
                loaded[relative] = before[relative]
        receipt["files"]["pipeline-sources.json"] = write(output / "pipeline-sources.json", loaded)
        receipt["files"]["commands.json"] = write(output / "commands.json", commands)
        receipt["files"]["observed-source-opens.json"] = write(output / "observed-source-opens.json", sorted(source_opens))
        subprocess.Popen = real_popen
        write(output / "receipt.json", receipt)
    print(json.dumps({"status": receipt["status"], "current_runtime_admitted": False,
                      "components": {k: v["status"] for k, v in receipt["components"].items()}}))
    return 0 if receipt["status"] == "HISTORICAL_SUPPLEMENTS_EXPORTED_NOT_CURRENT_QUALIFICATION" else 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--reuse", type=Path)
    args = parser.parse_args()
    raise SystemExit(run(args.root, args.output, args.reuse))
