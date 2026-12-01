"""Run exact accepted CLI validate/smoke; preserve all inputs and CPU-only limits.

Execute from the repository root with Python -B. Outputs are additive and this
run refuses to overwrite a prior receipt. No compiler, model or container runs.
"""
from __future__ import annotations
from contextlib import redirect_stderr, redirect_stdout
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import sys
import time
import traceback

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[5]
OUTPUT = Path(__file__).resolve().parent
REL = OUTPUT.relative_to(ROOT).as_posix() + "/"
if (OUTPUT / "receipt.json").exists() or (OUTPUT / "smoke").exists():
    raise SystemExit("refusing to overwrite an existing observation")
os.chdir(ROOT)
# Process-only environment: no OS/Git configuration is changed or printed.
for key in list(os.environ):
    if key in {"GIT_CONFIG_COUNT", "GIT_CONFIG_PARAMETERS"} or key.startswith(("GIT_CONFIG_KEY_", "GIT_CONFIG_VALUE_")):
        del os.environ[key]
os.environ.update(GIT_NO_LAZY_FETCH="1", PYTHONDONTWRITEBYTECODE="1",
                  QCB_POSTAPPROVAL_ROOT=str(ROOT), QCB_POSTAPPROVAL_OUTPUT=str(OUTPUT),
                  QCB_POSTAPPROVAL_PARENT="1", PYTHONPATH=str(OUTPUT / "guard"))
sys.path[:0] = [str(OUTPUT / "guard"), str(ROOT / "benchmarks/quantumcomputingbench/src")]
import sitecustomize as guard


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def write(name, value):
    (OUTPUT / name).write_text(json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8", newline="\n")


def load(relative):
    return json.loads((ROOT / relative).read_text(encoding="utf-8"))


def file_map(paths):
    result = {}
    for relative in sorted(paths):
        path = ROOT / relative
        if path.is_symlink() or not path.is_file():
            raise AssertionError("required physical input unavailable: " + relative)
        raw = path.read_bytes()
        result[relative] = {"bytes": len(raw), "sha256_raw": sha(raw), "sha256_lf": sha(raw.replace(b"\r\n", b"\n"))}
    return result


def tree(relative):
    return {path.relative_to(ROOT).as_posix() for path in (ROOT / relative).rglob("*")
            if path.is_file() and "__pycache__" not in path.parts}


def command(cli, command_name):
    argv = ["--version", "qcb-current-lean433-v1", command_name]
    if command_name == "smoke":
        argv += ["--output", str(OUTPUT / "smoke")]
    out, error = io.StringIO(), io.StringIO()
    started = time.perf_counter()
    with redirect_stdout(out), redirect_stderr(error):
        code = cli.main(argv)
    (OUTPUT / (command_name + "-stdout.json")).write_text(out.getvalue(), encoding="utf-8", newline="\n")
    (OUTPUT / (command_name + "-stderr.txt")).write_text(error.getvalue(), encoding="utf-8", newline="\n")
    portable_argv = [part.replace(str(ROOT) + os.sep, "").replace(str(ROOT) + "/", "") for part in argv]
    return {"entrypoint": "benchmarks/quantumcomputingbench/scripts/current_bench.py:main",
            "invocation": "actual in-process main(argv); not a child-shell exit claim",
            "argv": portable_argv, "exit_code": code, "elapsed_seconds": round(time.perf_counter() - started, 6),
            "stdout_sha256_raw": sha(out.getvalue().encode()), "stderr_sha256_raw": sha(error.getvalue().encode()),
            "json": json.loads(out.getvalue()) if out.getvalue().strip() else None}


def main():
    import qcb_current_admission as admission
    prep = load(admission.B + "manifests/runtime-lean433-v1/preparation-002.json")
    science = set(prep["current_context"]["sources"])
    protected = set(prep["protected_artifacts"])
    assert len(science) == 207 and len(protected) == 1267 and len(science | protected) == 1474
    paths = science | protected | set(admission.PIPELINE) | set(admission.PINS) | {admission.FINAL_REVIEW, ".gitattributes"}
    paths |= tree(admission.B + "manifests/runtime-lean433-v1")
    paths |= tree(admission.H) | tree(admission.E) | tree(admission.P.rsplit("/003/", 1)[0])
    for relative in admission.PINS:
        if relative.startswith("reviews/"):
            paths |= tree(str(Path(relative).parent).replace("\\", "/"))
    # The eleven new imported physical dependencies are not in the old1267.
    dependencies = admission._producer_dependencies(ROOT)
    paths |= set(dependencies["imported_release_files_sha256_lf"])
    paths |= {REL + "check_postapproval.py", REL + "guard/sitecustomize.py"}
    base = "reports/lean-433-migration/c413-current-main/current-runtime-admission/"
    paths |= {base + name for name in ("subject-002.json", "verification-002.json", "HANDOFF-002.md")}
    before = file_map(paths)
    write("inputs-before.json", before)
    subject, data = admission.admission_subject(admission.VERSION)
    subject["coverage_review_sha256_raw"] = sha((ROOT / admission.COVERAGE_REVIEW).read_bytes())
    assert admission.digest(subject) == "1906d0e47d48cdf93ba62c93b0f08b14cbe256bff4f3ed8b10e04709b34e6a91"
    assert subject == load(base + "subject-002.json")["subject"]
    runtime_objects = {path: {"bytes": len(raw), "sha256_raw": sha(raw), "sha256_lf": sha(raw.replace(b"\r\n", b"\n"))}
                       for path, raw in data["blobs"].items()}
    write("runtime-git32-objects.json", runtime_objects)
    provider = admission.load_current_admission(admission.VERSION)
    registry = provider.registry()
    write("identity.json", provider.identity)
    spec = importlib.util.spec_from_file_location("actual_current_bench_postapproval", ROOT / admission.B / "scripts/current_bench.py")
    cli = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cli)
    validate = command(cli, "validate")
    assert validate["exit_code"] == 0 and validate["json"]["passed"] is True
    assert validate["json"]["registry_hash"] == registry["registry_hash"]
    assert validate["json"]["qualification"] == provider.identity
    # Four actual portable children inherit the same no-cache/no-network guard.
    os.environ["QCB_POSTAPPROVAL_PARENT"] = "0"
    smoke = command(cli, "smoke")
    assert smoke["exit_code"] == 0 and smoke["json"] == {"passed": True, "synthetic_fixture": True, "model_calls": 0, "lean_calls": 0, "container_calls": 0}
    report = load(REL + "smoke/smoke-report.json")
    assert report["standalone_oracle_and_grader_passed"] is True
    after = file_map(paths)
    write("inputs-after.json", after)
    assert before == after, "immutable source/evidence/proof/producer bytes changed"
    # Every repository input actually opened by the parent was in the initial
    # packet, except generated smoke/output files and unexecuted cached bytecode.
    unbound = sorted(path for path in guard.READS if path not in paths and not path.startswith(REL)
                     and not path.endswith(".pyc"))
    assert not unbound, "actual repository reads absent from input inventory: " + str(unbound)
    events = [json.loads(line) for line in (OUTPUT / "process-guard.jsonl").read_text(encoding="utf-8").splitlines()]
    children = [row for row in events if row["role"] == "portable-child"]
    assert len([row for row in children if row["phase"] == "started"]) == 4
    assert len([row for row in children if row["phase"] == "finished"]) == 4
    assert all(not row["counts"] for row in children)
    assert not any("attempts" in name for name in guard.COUNTS)
    receipt = {"schema_version": "qcb.current_runtime_postapproval_observation.v1", "identity": "agent-task:lean433-current-qa-map",
        "passed": True, "actual_provider_loaded": True, "actual_commands": [validate, smoke],
        "qualification": provider.identity, "registry_hash": registry["registry_hash"], "registry_summary": registry["summary"],
        "subject_digest": admission.digest(subject), "final_review_sha256_raw": sha((ROOT / admission.FINAL_REVIEW).read_bytes()),
        "scientific_sources": 207, "protected_historical_artifacts": 1267, "source_union": 1474,
        "all_physical_input_count": len(paths), "all_inputs_before_after_equal": True,
        "producer_dependencies": dependencies, "runtime_git32_object_count": len(runtime_objects),
        "runtime_objects_are_immutable_git_objects_not_latest_worktree": True,
        "guard_counts": dict(guard.COUNTS), "portable_child_count": 4,
        "forbidden_live_artifact_attempts": 0, "all_observed_parent_repository_reads_bound": True,
        "model_calls": 0, "lean_calls": 0, "container_calls": 0,
        "synthetic_smoke_not_model_performance": True, "local_provider_replayed": False,
        "course_temporal_metadata_authenticated": False, "historical_private_assessment_requalified": False,
        "latest_library_or_website_release_approved": False,
        "process_only_inherited_git_config_packet_removed": True,
        "outputs_sha256_raw": {path.relative_to(OUTPUT).as_posix(): sha(path.read_bytes()) for path in sorted(OUTPUT.rglob("*"))
                               if path.is_file() and path.name != "process-guard.jsonl"}}
    write("receipt.json", receipt)
    print(json.dumps({"passed": True, "receipt": REL + "receipt.json", "registry_hash": registry["registry_hash"],
                      "qualification_digest": provider.identity["qualification_digest"], "physical_inputs": len(paths)}))


if __name__ == "__main__":
    try:
        main()
    except BaseException as error:
        write("failure.json", {"schema_version": "qcb.current_runtime_postapproval_failure.v1", "passed": False,
                              "error_class": type(error).__name__, "detail": str(error),
                              "traceback": traceback.format_exc().replace(str(ROOT), "<repository>")})
        raise
