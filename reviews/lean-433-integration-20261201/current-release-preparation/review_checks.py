"""Read-only independent stage-one current release review. Never launches Lean.

Usage: python -B review_checks.py --root REPOSITORY
Only JSON is emitted; no repository or Git state is written.
"""
from argparse import ArgumentParser
from contextlib import redirect_stdout, redirect_stderr
from copy import deepcopy
from hashlib import sha256, sha1
from io import StringIO
import json
import os
from pathlib import Path
import runpy
import sys
import unittest
from unittest.mock import patch

parser = ArgumentParser(description=__doc__)
parser.add_argument("--root", type=Path, required=True)
ROOT = parser.parse_args().root.resolve()
B = "benchmarks/quantumcomputingbench/"
os.environ.update(GIT_NO_LAZY_FETCH="1", GIT_OPTIONAL_LOCKS="0", PYTHONDONTWRITEBYTECODE="1")
sys.path.insert(0, str(ROOT / B / "src"))
import qcb_current_release as release


def h(raw):
    return sha256(raw).hexdigest()


def hashes(path):
    raw = (ROOT / path).read_bytes(); lf = raw.replace(b"\r\n", b"\n")
    return {"sha256_raw": h(raw), "sha256_lf": h(lf), "bytes": len(raw),
            "computed_git_blob_lf": sha1(b"blob " + str(len(lf)).encode() + b"\0" + lf).hexdigest()}


guard = {"opens": 0, "denied": 0}


def audit(event, args):
    if event == "open" and isinstance(args[0], (str, bytes, os.PathLike)):
        path = os.fsdecode(args[0]).replace("\\", "/").lower()
        guard["opens"] += 1
        if any(p in {".lake", "_out"} for p in path.split("/")):
            guard["denied"] += 1
            raise AssertionError("Forbidden .lake/_out file open")
    if event == "subprocess.Popen":
        argv = args[1]
        if isinstance(argv, (list, tuple)) and argv:
            if Path(str(argv[0])).stem.lower() in {"lean", "lake", "elan"}:
                raise AssertionError("Compiler execution forbidden")


def caught(call):
    try:
        call()
        return {"rejected": False}
    except Exception as error:
        return {"rejected": True, "type": type(error).__name__,
                "detail": str(error) if isinstance(error, ValueError) else "required input unavailable"}


def cli(command, *extra):
    out, err = StringIO(), StringIO()
    with redirect_stdout(out), redirect_stderr(err), patch.object(sys, "argv", ["current_release.py", command,
             "--version", release.VERSION, *extra]):
        try:
            runpy.run_path(str(ROOT / B / "scripts/current_release.py"), run_name="__main__")
            code = 0
        except SystemExit as error:
            code = error.code
    return {"exit_code": code, "stdout": json.loads(out.getvalue()) if out.getvalue() else None,
            "stderr": json.loads(err.getvalue()) if err.getvalue() else None}


def replacement_read(path, value):
    real = release._read
    return lambda root, relative: deepcopy(value) if relative == path else real(root, relative)


def keys(value):
    found = set()
    if isinstance(value, dict):
        found.update(value)
        for child in value.values():
            found.update(keys(child))
    elif isinstance(value, list):
        for child in value:
            found.update(keys(child))
    return found


sys.addaudithook(audit)
expected = {B + "src/qcb_current_release.py": "3cd86787ae31a85ac3ebaeec92aaa6e7bbed2941b3e42a49323fa1f7b3dd464a",
    B + "scripts/current_release.py": "89a5ae8de59060c65094b33fd0f46909d49ea26992455ef320e2df7651eee0f5",
    B + "tests/test_current_release.py": "d6344090c214e942cc127f42dbcd7ddb6adf105fa09a7a9edfb7dbaa0ab76ab4",
    release.DIRECTORY + "HANDOFF-001.md": "dcc151c2a293c757e710f578b1d1be365efd931209ba7097aabcd0fc14fda481",
    release.DIRECTORY + "verification-001.json": "fcfc5648493d9342aabcb255aa0c808296e44de629d50cb3e992d5c85f26f4be"}
files = [*expected, release.REQUIREMENTS_FILE, release.CANDIDATE_FILE,
    release.inputs.INPUT_FILE, release.inputs.HISTORY_FILE, release.inputs.association.MANIFEST,
    B + "src/qcb_runtime_inputs.py", B + "scripts/runtime_inputs.py", B + "tests/test_runtime_inputs.py",
    B + "src/qcb_runtime_association.py", B + "src/qcb_lean_course.py", B + "src/qcb_proof_session.py",
    B + "src/qcb_authored_session.py"]
before = {p: hashes(p) for p in files}
assert all(before[p]["sha256_raw"] == value for p, value in expected.items())
head_before = release.inputs.association._git(ROOT, "rev-parse", "HEAD").decode().strip()
prep = release.inputs.read_json(ROOT / release.inputs.association.MANIFEST)
protected = release.inputs.association.protected_artifacts(ROOT)
extra_paths = release.inputs.association._git(ROOT, "ls-files", ".github/workflows", "website/scripts").decode().splitlines()
controls = sorted(set(protected) | set(prep["current_context"]["sources"]) | set(extra_paths))
raw_before = {p: hashes(p)["sha256_raw"] for p in controls}

suite = unittest.TestSuite()
for pattern in ("test_runtime_association.py", "test_runtime_inputs.py", "test_current_release.py"):
    suite.addTests(unittest.defaultTestLoader.discover(str(ROOT / B / "tests"), pattern=pattern))
stream = StringIO()
result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
units = {"count": result.testsRun, "passed": result.wasSuccessful(), "output": stream.getvalue()}
assert result.wasSuccessful() and result.testsRun == 56

packet, history = release.recorded_inputs(ROOT)
requirements = release.build_requirements(release.VERSION, root=ROOT)
candidate = release.candidate(requirements)
assert requirements["requirements_digest"] == "aa67239bd652cbd64121308927bcdc23c0fc2b6b20053ec415bacd447a2e3ef8"
assert candidate["candidate_digest"] == "b4511319e1afcd9cff43ea3e7e84c7654515e5c0c320c3e1611b6c377bd57a8f"
assert requirements == release._read(ROOT, release.REQUIREMENTS_FILE)
assert candidate == release._read(ROOT, release.CANDIDATE_FILE)
real_audit = release.audit_release(release.VERSION, root=ROOT)
commands = {"audit": cli("audit"), "load": cli("load"), "inspect_course4": cli("inspect-course", "--course-version", "4"),
            "prepare_existing": cli("prepare")}
assert commands["audit"]["exit_code"] == commands["inspect_course4"]["exit_code"] == 0
assert commands["load"]["exit_code"] == commands["prepare_existing"]["exit_code"] == 1

courses = {n: release._course_inputs(n, ROOT, packet, history) for n in range(1, 8)}
counts = [len(course["task_pairs"]) for course in courses.values()]
assert counts == [9, 13, 18, 21, 23, 25, 29]
pilot_hashes = {c["task"]["core_id"]: c["task_pair"]["original_task_hash"]
    for scope in ("obligation-pilot", "sequential-pilot") for c in packet["scopes"][scope]["cases"]}
plans = {}
for number, course in courses.items():
    original = release._read(ROOT, B + "tracks/lean/curriculum/course-v" + str(number) + ".json")
    restored = deepcopy(course["plan"])
    for left, right in zip(original["entries"], restored["entries"]):
        right["task_hash"] = left["task_hash"]
    assert restored == original
    actual_pilots = {p["core_id"]: p["original_task_hash"] for p in course["task_pairs"] if p["core_id"] in pilot_hashes}
    assert actual_pilots == pilot_hashes and len(actual_pilots) == 4
    plans[str(number)] = {"count": len(course["task_pairs"]), "all_four_pilot_hashes_retained": True,
                         "only_entry_task_hash_changes": True,
                         "original_plan_digest": course["original_plan_digest"], "runtime_plan_digest": course["runtime_plan_digest"]}
course7 = release.prepare_course(7, root=ROOT)
assert course7 == courses[7]
exports = {}
for split in (None, "train", "dev", "test_public"):
    value = release.export_prepared_course(course7, root=ROOT, split=split)
    tasks = value["export"]["tasks"]
    forbidden = {"answer", "reference_answer", "rubric", "gold", "references", "proof", "allowed_proofs", "controls", "negative_controls"}
    assert not any(keys(row["input"]) & forbidden for row in tasks)
    pair_by_view = {p["view_id"]: p for p in course7["task_pairs"]}
    assert all(row["input"]["task_hash"] == pair_by_view[row["view_id"]]["runtime_task_hash"] for row in tasks)
    assert all(row["input"]["task"]["library_revision"] == release.inputs.association.SOURCE_COMMIT for row in tasks)
    assert split is None or all(row["input"]["task"]["split"] == split for row in tasks)
    assert value["admitted"] is False and value["export"]["reference_answers_projected"] is False
    exports[split or "all"] = {"count": len(tasks), "answer_fields_absent": True, "runtime_task_hashes_bound": True}
assert exports["all"]["count"] == sum(exports[x]["count"] for x in ("train", "dev", "test_public")) == 29
variant_export = release.export_prepared_course(course7, root=ROOT, mode="root_only", exposure="closed_book")
assert all(t["input"]["mode"] == "root_only" and t["input"]["exposure"] == "closed_book" for t in variant_export["export"]["tasks"])
reader = release.prepare_reader_inputs(release.VERSION, root=ROOT)
assert reader["items"] == history["items"] and len(reader["course"]["task_pairs"]) == 29
assert reader["admitted"] is reader["stable"] is False and reader["qualification_digest"] is None
assert reader["historical_supplements"] is None
release.inputs.check_public(reader)

negatives = {}
for label, change in (("admitted_candidate", {"admitted": True, "current_benchmark_pass": True, "status": "ADMITTED"}),
                      ("fake_qualification", {"qualification_digest": "a" * 64, "missing": [], "stable": True}),
                      ("fake_authority", {"authority": {"approved": True, "passed": True}})):
    bad = deepcopy(candidate); bad.pop("candidate_digest"); bad.update(change)
    bad = release._seal(bad, "candidate_digest")
    with patch.object(release, "_read", side_effect=replacement_read(release.CANDIDATE_FILE, bad)):
        negatives[label] = caught(lambda: release.audit_release(release.VERSION, root=ROOT))
bad_requirements = deepcopy(requirements); bad_requirements.pop("requirements_digest")
bad_requirements["required_reviews"] = {key: {"passed": True, "reviewer": "synthetic"} for key in release.REVIEWS}
bad_requirements["reference_scopes"]["course-v4"]["cases"][0]["actual_reference_receipt"] = {"passed": True}
bad_requirements = release._seal(bad_requirements, "requirements_digest")
with patch.object(release, "_read", side_effect=replacement_read(release.REQUIREMENTS_FILE, bad_requirements)):
    negatives["fake_requirement_observations"] = caught(lambda: release.audit_release(release.VERSION, root=ROOT))
negatives["load_pending"] = caught(lambda: release.load_current_release(release.VERSION, root=ROOT))
for label, kwargs in (("unknown_split", {"split": "test_private"}), ("unknown_mode", {"mode": "trusted"}),
                       ("unknown_exposure", {"exposure": "all_answers"})):
    negatives[label] = caught(lambda kwargs=kwargs: release.export_prepared_course(course7, root=ROOT, **kwargs))
changed_course = deepcopy(course7); changed_course["plan"]["entries"][0]["split"] = "test_public"
negatives["caller_course_relabel"] = caught(lambda: release.export_prepared_course(changed_course, root=ROOT))
real_bytes = release.inputs.association._bytes
source = next(p for p in prep["current_context"]["sources"] if p.endswith(".lean"))
with patch.object(release.inputs.association, "_bytes", side_effect=lambda root, path: real_bytes(root, path) + b"\n" if path == source else real_bytes(root, path)):
    negatives["current_source_drift"] = caught(lambda: release.prepare_course(7, root=ROOT))
helper = B + "src/qcb_lean_course.py"
with patch.object(release.inputs.association, "_bytes", side_effect=lambda root, path: real_bytes(root, path) + b"\n" if path == helper else real_bytes(root, path)):
    negatives["historical_export_helper_drift"] = caught(lambda: release.prepare_course(7, root=ROOT))
assert all(v["rejected"] for v in negatives.values())

after = {p: hashes(p) for p in files}
raw_after = {p: hashes(p)["sha256_raw"] for p in controls}
assert before == after and raw_before == raw_after and guard["denied"] == 0
output = {"reviewer_identity": "agent-task:current-release-review", "stage": "NON_ADMITTING_PREPARATION_001",
    "head_before": head_before, "head_after": release.inputs.association._git(ROOT, "rev-parse", "HEAD").decode().strip(),
    "files_before": before, "files_after": after, "all_explicit_files_unchanged": before == after,
    "control_raw_file_count": len(controls), "control_raw_digest_before_after": release.digest(raw_before),
    "all_raw_controls_unchanged": raw_before == raw_after, "protected_artifact_count": len(protected),
    "protected_map_digest": release.digest(protected), "units": units,
    "actual_requirements_digest": requirements["requirements_digest"], "actual_candidate_digest": candidate["candidate_digest"],
    "real_audit": real_audit, "real_cli": commands, "cumulative_courses": plans,
    "public_course7_matches_source_checked_pure_projection": course7 == courses[7], "exports": exports,
    "closed_book_root_only_export_identity_preserved": True,
    "operator_reader": {"pending": True, "historical_items_identical": True, "course_tasks": 29,
        "diagnostics": len(reader["diagnostics"]["cases"]), "native_views": len(reader["native"]["batch"]["views"]),
        "warmups": len(reader["warmups"]["warmups"]), "evaluator_references_present_not_model_export": True,
        "historical_supplements_unintegrated": True, "qualification_digest": None},
    "negative_checks": negatives, "guarded_opens": guard["opens"], "forbidden_lake_out_open_attempts": guard["denied"],
    "replay_unit_fixtures": "SYNTHETIC consistency only; not actual or authenticated execution; not full protocol qualification",
    "Lean_executed": False, "author_files_written": False, "Git_writes": False,
    "admitted": False, "current_benchmark_pass": False, "source_or_proof_admission": False}
release.inputs.check_public(output)
print(json.dumps(output, indent=2, ensure_ascii=True))
