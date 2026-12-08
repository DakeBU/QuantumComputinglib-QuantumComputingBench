"""Read-only review of retained postapproval002; does NOT rerun smoke/children."""
import hashlib
import json
from pathlib import Path
import re
import sys

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[4]
REL = "reports/lean-433-migration/c413-current-main/current-runtime-admission/postapproval-002/"
PACKET = ROOT / REL
OLD = ROOT / REL.replace("postapproval-002", "postapproval-001")
EXPECTED = {
    "freeze.json": "b8e626aa9505fbede65c099209969b6e0e9b1d4b7b16979f88aa447ae92040e0",
    "receipt.json": "c779d1f05783693ef0627d492bb8e884bf8c108c65638239ac2c5b7ff7b0f13d",
    "check_postapproval.py": "548a02535ab91d3eca646674a691c94db0426887f44ced529d4e2879c8c9ea6c",
    "guard/sitecustomize.py": "54098812dadb650cfaf472cd8a91284eda3619680023683e8f9121f5b04d9b97",
    "process-guard.jsonl": "29247b14dcab78cc82a97af6fab20f37cb261524a86b251f3078633ff45a57b7",
    "inputs-before.json": "cc117b5412bbeb567b55ba54907e4fe88ae03fbdd8bcd596a8f0bdd15a7dac5e",
    "inputs-after.json": "cc117b5412bbeb567b55ba54907e4fe88ae03fbdd8bcd596a8f0bdd15a7dac5e",
    "smoke/smoke-report.json": "7e32309fe476f23602b9bc5ebcbb2f02d84cddd6454e528427cb069660485817",
    "HANDOFF.md": "09a787d3e0dc39c461229b253fcab922064b3164d83138b87c1da23e959c39e1",
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def require(value, message):
    if not value:
        raise AssertionError(message)


def read(name):
    return json.loads((PACKET / name).read_bytes())


def record(raw):
    return {"bytes": len(raw), "sha256_raw": sha(raw), "sha256_lf": sha(raw.replace(b"\r\n", b"\n"))}


def strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for key, child in value.items():
            yield key
            yield from strings(child)
    elif isinstance(value, list):
        for child in value:
            yield from strings(child)


def main():
    for path, expected in EXPECTED.items():
        require(sha((PACKET / path).read_bytes()) == expected, "frozen postapproval002 byte drift: " + path)
    frozen, receipt = read("freeze.json"), read("receipt.json")
    names = {p.relative_to(PACKET).as_posix() for p in PACKET.rglob("*") if p.is_file()}
    require(names == set(frozen["files"]) | {"freeze.json"} and len(frozen["files"]) == 44, "packet inventory mismatch")
    for path, expected in frozen["files"].items():
        require(record((PACKET / path).read_bytes()) == expected, "frozen output identity differs: " + path)
    require(sum(v["bytes"] for v in frozen["files"].values()) == frozen["bytes"] == 2692916, "packet size mismatch")
    for path, expected in receipt["outputs_sha256_raw"].items():
        require(sha((PACKET / path).read_bytes()) == expected, "actual command output drift: " + path)
    before, after = read("inputs-before.json"), read("inputs-after.json")
    require(before == after and len(before) == 1615 and ".gitattributes" in before, "complete input inventory differs")
    for path, expected in before.items():
        require("\\" not in path and ":" not in path and not path.startswith("/")
                and all(p not in {"", ".", ".."} for p in path.split("/")), "nonportable input locator")
        target = ROOT / path
        require(target.resolve().is_relative_to(ROOT) and record(target.read_bytes()) == expected, "current physical input drift: " + path)
    final = "reviews/lean-433-integration-20261201/current-runtime-admission/receipt.json"
    require(sha((ROOT / final).read_bytes()) == receipt["final_review_sha256_raw"]
            == "5235358419203af4081f256bf73b4854d4d4092bfd0f3c1781e6dc6a1bb4690d", "final independent review changed")
    old_failure = json.loads((OLD / "failure.json").read_bytes())
    require(old_failure["passed"] is False and ".gitattributes" in old_failure["detail"]
            and not (OLD / "receipt.json").exists(), "failed predecessor relabelled")
    old_helper, new_helper = (OLD / "check_postapproval.py").read_bytes(), (PACKET / "check_postapproval.py").read_bytes()
    require(old_helper.replace(b"{admission.FINAL_REVIEW}", b'{admission.FINAL_REVIEW, ".gitattributes"}') == new_helper,
            "successor helper changed beyond the missing inventory member")
    require((OLD / "guard/sitecustomize.py").read_bytes() == (PACKET / "guard/sitecustomize.py").read_bytes(), "guard predecessor changed")
    events = [json.loads(line) for line in (PACKET / "process-guard.jsonl").read_text().splitlines()]
    parents = [r for r in events if r["role"] == "parent"]
    children = [r for r in events if r["role"] == "portable-child"]
    require(len(parents) == 2 and [r["phase"] for r in parents] == ["started", "finished"]
            and parents[0]["pid"] == parents[1]["pid"] and parents[1]["counts"] == receipt["guard_counts"], "parent journal mismatch")
    require(len(children) == 8 and len({r["pid"] for r in children}) == 4 and all(not r["counts"] for r in children), "child journal mismatch")
    for pid in {r["pid"] for r in children}:
        require([r["phase"] for r in children if r["pid"] == pid] == ["started", "finished"], "incomplete portable child")
    require(not any("attempts" in name for row in events for name in row["counts"]), "forbidden runtime attempt recorded")
    sys.path.insert(0, str(ROOT / "benchmarks/quantumcomputingbench/src"))
    import qcb_current_admission as admission
    import qcb_bench_runtime as runtime
    object_map = read("runtime-git32-objects.json")
    objects = admission._git_blobs(ROOT, object_map)
    require(len(objects) == 212 and {p: record(raw) for p, raw in objects.items()} == object_map, "immutable Git32 objects differ")
    registry = read("smoke/portable/grader/registry.json")
    require(registry["registry_hash"] == receipt["registry_hash"]
            == "89d0c85fa76dac4604e754d30faa8d88057aba0257e719d0bca5284a8fbd80b5", "actual registry differs")
    report = read("smoke/smoke-report.json")
    manifest = read("smoke/run/manifest.json")
    for role in ("oracle", "none", "wrong", "missing"):
        rows = [] if role == "missing" else runtime.read_jsonl(PACKET / "smoke" / (role + "-responses.jsonl"))
        require(runtime.score(registry, manifest, rows) == report["reports"][role], "pure score recomputation differs: " + role)
    portable_manifest = read("smoke/portable/run/manifest.json")
    for filename, accuracy in (("oracle.jsonl", 1), ("responses.template.jsonl", 0), ("wrong.jsonl", 0)):
        scored = runtime.score(registry, portable_manifest, runtime.read_jsonl(PACKET / "smoke/portable/run/output" / filename))
        require(scored["decision_accuracy_over_planned"] == accuracy, "retained standalone control input differs")
    for name, command in zip(("validate", "smoke"), receipt["actual_commands"]):
        require(command["exit_code"] == 0 and read(name + "-stdout.json") == command["json"]
                and not (PACKET / (name + "-stderr.txt")).read_bytes(), "actual CLI output mismatch")
    require(report["passed"] is True and report["synthetic_fixture"] is True
            and report["standalone_oracle_and_grader_passed"] is True
            and report["tampered_response_rejected"] is True and report["model_performance_measured"] is False,
            "smoke scope widened or failed")
    private_matches = 0
    for name in frozen["files"]:
        path = PACKET / name
        if path.suffix == ".json":
            values = strings(json.loads(path.read_bytes()))
        elif path.suffix == ".jsonl":
            values = (text for line in path.read_text(encoding="utf-8").splitlines() for text in strings(json.loads(line)))
        else:
            values = (path.read_text(encoding="utf-8"),)
        private_matches += sum(bool(re.search(r"(?i)(?:[A-Z]:[\\/]|/Users/|/home/)", text)) for text in values)
    require(private_matches == 0, "decoded packet exposes a private absolute path")
    print(json.dumps({"schema_version": "qcb.independent_postapproval002_packet_observation.v1",
        "reviewer_identity": "agent-task:lean433-publication-audit", "passed": True,
        "packet_freeze_sha256_raw": EXPECTED["freeze.json"], "packet_receipt_sha256_raw": EXPECTED["receipt.json"],
        "frozen_output_count": 44, "frozen_output_bytes": 2692916, "physical_input_count": 1615,
        "all_physical_raw_LF_and_size_match_before_after_and_current": True,
        "Git32_object_count": 212, "all_immutable_object_bytes_rechecked": True,
        "parent_and_four_child_journals_consistent": True, "forbidden_attempts": 0,
        "four_primary_scores_purely_recomputed": True, "three_retained_portable_control_scores_recomputed": True,
        "actual_CLI_validate_and_smoke_outputs_bound": True, "smoke_rerun_by_reviewer": False,
        "children_rerun_by_reviewer": False, "Lean_executed_by_reviewer": False,
        "failed001_retained_and_successor_only_adds_gitattributes_inventory": True,
        "private_absolute_path_scan_matches": 0, "synthetic_smoke_not_model_performance": True,
        "website_or_CI_release_approved": False, "execution_authentication_claimed": False,
        "check_code_sha256_raw": sha(Path(__file__).read_bytes())}, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
