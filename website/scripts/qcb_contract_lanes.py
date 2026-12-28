#!/usr/bin/env python3
"""Run ALL frozen contracts in their actual epoch, and separate current tests.

Python-only: this runner does not install/start Lean, alter Git state, change an
old test or suppress a failing command. Browser and native proof gates remain
separate mandatory publication jobs.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys
import time

HISTORICAL = "b5373332e9cdc8e1b4cfe997ccd8966d95fcaed5"
WORKFLOW = ".github/workflows/quantumcomputingbench.yml"
BENCH = "benchmarks/quantumcomputingbench/"
CURRENT_TESTS = (
    BENCH + "tests/test_api_eval.py",
    BENCH + "tests/test_proof_study.py",
    BENCH + "tests/test_runtime_association.py",
    BENCH + "tests/test_runtime_inputs.py",
    BENCH + "tests/test_current_release.py",
    BENCH + "tests/test_current_admission.py",
    "website/scripts/test_qcb_current_reader.py",
    "website/scripts/test_qcb_contract_lanes.py",
    "website/scripts/test_qcb_lattice_epoch.py",
)
BROWSER_TEST = "website/scripts/test_quantumcomputingbench_browser.py"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def git(root, *args):
    env = dict(os.environ, GIT_NO_LAZY_FETCH="1", GIT_OPTIONAL_LOCKS="0")
    return subprocess.check_output(["git", *args], cwd=root, env=env, stderr=subprocess.PIPE)


def module(path):
    return path.removesuffix(".py").replace("/", ".")


def source_inventory(root):
    """Exact bytes of tracked AND new unignored release files; no cache access."""
    names = git(root, "ls-files", "-z").split(b"\0")
    names += git(root, "ls-files", "--others", "--exclude-standard", "-z").split(b"\0")
    result = {}
    for name in sorted({p.decode("utf-8") for p in names if p}):
        path = root / name
        require(path.resolve().is_relative_to(root) and path.is_file(),
                "source inventory contains a missing or external file: " + name)
        hasher = hashlib.sha256(); size = 0
        with path.open("rb") as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                size += len(chunk); hasher.update(chunk)
        result[name] = {"sha256": hasher.hexdigest(), "bytes": size}
    return result


def inventory_digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def git_state(root):
    return {"head": git(root, "rev-parse", "HEAD").decode().strip(),
            "index_sha256": hashlib.sha256(git(root, "ls-files", "--stage", "-z")).hexdigest(),
            "status_sha256": hashlib.sha256(git(root, "status", "--porcelain=v1", "-z", "--untracked-files=all")).hexdigest()}


def workflow_commands(source):
    """Narrow parser for this fixed, Git-pinned workflow's Python run steps.

    Unsupported syntax fails rather than dropping a command. The external pip
    installation is performed once by the enclosing workflow, not in a test run.
    """
    lines = source.splitlines(); commands = []; index = 0
    while index < len(lines):
        line = lines[index]
        match = re.fullmatch(r"(\s*)(?:- )?run: (.+)", line)
        index += 1
        if not match:
            continue
        value = match[2]
        if value == "|":
            block = []
            while index < len(lines) and (not lines[index].strip()
                    or len(lines[index]) - len(lines[index].lstrip()) > len(match[1])):
                if lines[index].strip():
                    block.append(lines[index].strip())
                index += 1
        else:
            block = [value]
        for command in block:
            require(command.startswith("python ") and "\\\n" not in command,
                    "unsupported frozen workflow command syntax")
            if command == "python -m pip install -r " + BENCH + "requirements.txt":
                continue
            commands.append(command)
    require(commands and commands[0].startswith("python -m unittest discover"),
            "frozen workflow unit-discovery command was lost")
    return commands


def _website_test(path):
    name = Path(path).name
    return path.startswith("website/scripts/") and name.endswith(".py") and (
        name.startswith("test_qcb_") or name.startswith("test_quantumcomputingbench"))


def assignment(root):
    frozen = git(root, "ls-tree", "-r", "--name-only", HISTORICAL).decode().splitlines()
    historical = {p for p in frozen if (p.startswith(BENCH + "tests/test_") and p.endswith(".py"))
                  or (_website_test(p) and p != BROWSER_TEST)}
    current = set(CURRENT_TESTS)
    require(not historical & current, "a test was assigned to both evidence epochs")
    found = {p.relative_to(root).as_posix() for p in (root / BENCH / "tests").glob("test_*.py")}
    found |= {p.relative_to(root).as_posix() for p in (root / "website/scripts").glob("test_*.py")
              if _website_test(p.relative_to(root).as_posix()) and p.name != Path(BROWSER_TEST).name}
    require(found == historical | current,
            "QCB tests missing/unassigned: " + repr(sorted(found ^ (historical | current))))
    return {"schema_version": "qcb.test_epoch_assignment.v1", "historical_revision": HISTORICAL,
            "historical": sorted(historical), "current": sorted(current),
            "separate_real_browser_gate": BROWSER_TEST,
            "historical_workflow_sha256": hashlib.sha256(git(root, "show", HISTORICAL + ":" + WORKFLOW)).hexdigest()}


def planned_commands(root, lane, output, *, cli_only=False):
    if lane == "historical":
        require(git(root, "rev-parse", "HEAD").decode().strip() == HISTORICAL,
                "historical contracts require the exact historical checkout")
        source = git(root, "show", HISTORICAL + ":" + WORKFLOW).decode()
        commands = workflow_commands(source)
        # Old website-test lists in build-website and QCB CI overlap. Run their
        # union, including every frozen QCB-owned unittest module exactly here.
        frozen = git(root, "ls-tree", "-r", "--name-only", HISTORICAL, "website/scripts").decode().splitlines()
        included = {word for command in commands for word in shlex.split(command)
                    if word.startswith("website.scripts.test_")}
        extra = sorted(module(p) for p in frozen if _website_test(p) and p != BROWSER_TEST
                       and module(p) not in included)
        if extra:
            commands.append("python -m unittest " + " ".join(extra) + " -v")
        if cli_only:
            commands = [c for c in commands if not c.startswith("python -m unittest ")]
        return [shlex.split(c.replace("${{ runner.temp }}", output.as_posix())) for c in commands]
    require(not cli_only, "cli-only applies only to historical diagnostics")
    inventory = assignment(root)
    units = (["python", "-m", "website.scripts.qcb_epoch_pair", "--live-unit-tests"] if lane == "live"
             else ["python", "-m", "unittest", *(module(p) for p in inventory["current"]), "-v"])
    return [units,
            ["python", BENCH + "scripts/current_bench.py", "--version", "qcb-current-lean433-v1", "validate"],
            ["python", BENCH + "scripts/current_bench.py", "--version", "qcb-current-lean433-v1",
             "smoke", "--output", str(output / "current-runtime-smoke")],
            ["python", BENCH + "scripts/api_eval.py", "list"],
            ["python", BENCH + "scripts/api_eval.py", "validate-public"]]


def run(root, lane, output, *, cli_only=False):
    root = root.resolve(); output = output.resolve()
    require(not output.exists(), "contract evidence output must be a fresh directory")
    require(not output.is_relative_to(root), "contract evidence output must be outside the source checkout")
    before = git(root, "diff", "--name-only", "HEAD").decode()
    # The current integration checkout may contain reviewed staged changes. The
    # historical checkout must not; before/after content is never restored here.
    require(lane != "historical" or not before, "historical checkout has tracked changes")
    commands = planned_commands(root, lane, output, cli_only=cli_only)
    state_before = git_state(root)
    source_before = source_inventory(root)
    output.mkdir(parents=True)
    (output / "source-inventory.json").write_text(json.dumps(source_before, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    env = dict(os.environ, PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1", GIT_NO_LAZY_FETCH="1")
    # Avoid a Windows os.environ restoration defect in inherited empty Git
    # config packets. This child-only offline contract environment needs no auth.
    for key in list(env):
        if re.fullmatch(r"GIT_CONFIG_(?:COUNT|PARAMETERS|KEY_\d+|VALUE_\d+)", key):
            del env[key]
    rows = []; started = time.monotonic()
    for number, command in enumerate(commands, 1):
        require(command[0] == "python", "only explicit Python contract commands may execute")
        label = [v.replace(output.as_posix(), "<RUN_OUTPUT>").replace(str(output), "<RUN_OUTPUT>") for v in command]
        print(f"[{number}/{len(commands)}] " + " ".join(label), flush=True)
        begin = time.monotonic(); log = output / f"command-{number:03d}.private.log"
        with log.open("wb") as stream:
            result = subprocess.run([sys.executable, "-B", *command[1:]], cwd=root, env=env,
                                    stdout=stream, stderr=subprocess.STDOUT, check=False)
        rows.append({"command": label, "exit_code": result.returncode,
                     "elapsed_seconds": time.monotonic() - begin,
                     "private_log_sha256": hashlib.sha256(log.read_bytes()).hexdigest()})
        record = {"schema_version": "qcb.actual_contract_lane.v1", "lane": lane,
                  "historical_revision": HISTORICAL if lane == "historical" else None,
                  "command_scope": ("CLI_ONLY_DIAGNOSTIC" if cli_only else
                                    "LIVE_ONLY_REQUIRES_RECORDED_COMPANION" if lane == "live" else "ALL_ASSIGNED_CONTRACTS"),
                  "planned_commands": len(commands), "outcomes": rows,
                  "completed": len(rows) == len(commands), "passed": False,
                  "elapsed_seconds": time.monotonic() - started,
                  "Lean_or_models_executed": False}
        unchanged = source_inventory(root) == source_before
        state_unchanged = git_state(root) == state_before
        record["source_inventory_sha256"] = inventory_digest(source_before)
        record["source_file_count"] = len(source_before)
        record["exact_tracked_and_new_source_bytes_unchanged"] = unchanged
        record["git_state_before"] = state_before
        record["git_head_index_and_status_unchanged"] = state_unchanged
        record["passed"] = (len(rows) == len(commands) and all(r["exit_code"] == 0 for r in rows)
                            and unchanged and state_unchanged)
        (output / "receipt.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
        require(result.returncode == 0 and unchanged and state_unchanged,
                f"contract command {number} failed; original log and receipt retained")
    return record


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lane", choices=("historical", "current"), required=True)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--cli-only", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run(args.root, args.lane, args.output, cli_only=args.cli_only), indent=2))
