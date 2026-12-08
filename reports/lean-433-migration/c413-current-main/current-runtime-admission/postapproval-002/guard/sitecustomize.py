"""Execution instrumentation for the exact postapproval001 CPU-only smoke.

This is not an admission policy or a replacement for a production validator.
Python children import it through this run's process-local PYTHONPATH.
"""
import atexit
from collections import Counter
import json
import os
from pathlib import Path
import subprocess
import sys

sys.dont_write_bytecode = True
ROOT = Path(os.environ["QCB_POSTAPPROVAL_ROOT"]).resolve()
OUTPUT = Path(os.environ["QCB_POSTAPPROVAL_OUTPUT"]).resolve()
ROLE = "parent" if os.environ.get("QCB_POSTAPPROVAL_PARENT") == "1" else "portable-child"
COUNTS = Counter()
READS = set()
LOG = OUTPUT / "process-guard.jsonl"


def inside(path, base):
    return path == base or path.is_relative_to(base)


def event_record(phase):
    row = {"phase": phase, "role": ROLE, "pid": os.getpid(), "counts": dict(COUNTS)}
    with LOG.open("a", encoding="utf-8", newline="\n") as stream:
        stream.write(json.dumps(row, sort_keys=True) + "\n")


def deny(label):
    COUNTS[label] += 1
    raise AssertionError("postapproval execution guard rejected: " + label)


def normalized(path):
    return Path(os.fsdecode(path)).resolve()


def audit(event, args):
    if event == "open" and isinstance(args[0], (str, bytes, os.PathLike)):
        path = normalized(args[0])
        if any(part.lower() in {".lake", "_out"} for part in path.parts):
            deny("forbidden_live_artifact_attempts")
        mode, flags = args[1:3]
        writing = isinstance(mode, str) and any(c in mode for c in "wax+")
        writing = writing or (isinstance(flags, int) and bool(flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC)))
        if writing and not inside(path, OUTPUT):
            deny("write_outside_owned_output_attempts")
        if not writing and inside(path, ROOT):
            READS.add(path.relative_to(ROOT).as_posix())
    if event in {"os.remove", "os.rename", "os.rmdir", "os.mkdir", "os.chmod", "os.utime"}:
        paths = args[:2] if event == "os.rename" else args[:1]
        for value in paths:
            if isinstance(value, (str, bytes, os.PathLike)) and not inside(normalized(value), OUTPUT):
                deny("mutation_outside_owned_output_attempts")
    if event.startswith("socket."):
        deny("network_attempts")
    if event == "subprocess.Popen":
        command = subprocess.list2cmdline(args[1]) if isinstance(args[1], list) else args[1]
        runtime = "32a5cc29db08839cd2429e0d60ad3a386c4223d7"
        base = "4e83c962dfeb1a3202e0cfcee487876bf9bdba8b"
        tails = {
            "git_cat_file": ["cat-file", "--batch"],
            "git_ls_tree": ["ls-tree", "-r", "-z", runtime, "--", "benchmarks/quantumcomputingbench/"],
            "git_show_attributes": ["show", base + ":.gitattributes"],
            "git_attribute_path": ["rev-parse", "--git-path", "info/attributes"],
            "git_check_attributes": ["-c", "core.attributesFile=" + os.devnull, "check-attr", "--source=" + base, "-z", "--stdin", "text", "eol"],
        }
        allowed = {subprocess.list2cmdline(["git", "-C", str(ROOT), *tail]): name for name, tail in tails.items()}
        portable = OUTPUT / "smoke/portable"
        allowed[subprocess.list2cmdline([sys.executable, str(portable / "solution/oracle.py")])] = "portable_oracle"
        for name in ("oracle.jsonl", "responses.template.jsonl", "wrong.jsonl"):
            allowed[subprocess.list2cmdline([sys.executable, str(portable / "grader/grade.py"), str(portable / "run/output" / name)])] = "portable_grader_" + name
        if ROLE != "parent" or command not in allowed:
            deny("unexpected_subprocess_attempts")
        COUNTS[allowed[command]] += 1


sys.addaudithook(audit)
event_record("started")
atexit.register(event_record, "finished")
