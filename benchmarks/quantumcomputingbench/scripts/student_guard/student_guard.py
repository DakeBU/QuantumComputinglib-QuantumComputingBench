"""Bind the student-facing files of a freshly generated portable CPU bundle."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import sys

TASKS = "tasks.jsonl"
RESPONSES = "responses.template.jsonl"
MAX_BYTES = 32_000_000


class GuardError(ValueError):
    def __init__(self):
        super().__init__("STUDENT_WORKSPACE_REFUSED")


def _require(ok):
    if not ok:
        raise GuardError()


def _directory(path):
    _require(stat.S_ISDIR(path.lstat().st_mode))


def _read(path):
    info = path.lstat()
    _require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and info.st_size <= MAX_BYTES)
    with path.open("rb") as stream:
        raw = stream.read(MAX_BYTES + 1)
    _require(len(raw) == info.st_size)
    return raw


def _surface(root):
    """Inspect only the student build context, mount, launcher and run bindings."""
    _directory(root)
    _directory(root / "run")
    layout = {
        "run/input": {TASKS},
        "run/output": {RESPONSES},
        "environment": {"Dockerfile", "workspace"},
        "environment/workspace": {"instruction.md", TASKS, RESPONSES},
    }
    for rel, names in layout.items():
        _directory(root / rel)
        _require(set(os.listdir(root / rel)) == names)
    paths = ("run-student.sh", "task.json", "run/manifest.json",
             "environment/Dockerfile", "environment/workspace/instruction.md",
             "run/input/" + TASKS, "run/output/" + RESPONSES,
             "environment/workspace/" + TASKS, "environment/workspace/" + RESPONSES)
    files = {p: _read(root / p) for p in paths}
    _require(files["run/input/" + TASKS] == files["environment/workspace/" + TASKS])
    _require(files["run/output/" + RESPONSES] == files["environment/workspace/" + RESPONSES])
    return files


def _receipt(files):
    entries = sorted((p, hashlib.sha256(data).hexdigest()) for p, data in files.items())
    return hashlib.sha256(json.dumps(entries, separators=(",", ":")).encode()).hexdigest()


def _lines(rows):
    return "".join(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n"
                   for row in rows).encode()


def prepare(registry, path, *, split, track):
    """Use the trusted portable builder. Never issue receipts for existing trees."""
    try:
        sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
        try:
            import qcb_bench_runtime as runtime
        finally:
            sys.path.pop(0)

        root = Path(path)
        _require(not os.path.lexists(root))
        runtime.bundle(registry, root, split=split, track=track)
        files = _surface(root)
        manifest = json.loads(files["run/manifest.json"])
        profile = json.loads(files["task.json"])
        budget = manifest["budget"]
        _require(manifest["exposure"] == "closed_book" and
                 profile["run_manifest_hash"] == manifest["manifest_hash"] and
                 profile["registry_hash"] == registry["registry_hash"] and
                 set(budget) == {"max_model_calls", "max_cost_usd", "max_output_tokens"} and
                 all(type(v) is int and v == 0 for v in budget.values()))
        selected = runtime.select_tasks(registry, split=split, track=track)
        _require(manifest["tasks"] == [{"task_id": t["task_id"], "task_hash": t["task_hash"]}
                                       for t in selected])
        _require(files["run/input/" + TASKS] == _lines(map(runtime.student_record, selected)))
        template = runtime.response_template(selected, manifest["run_id"])
        _require(files["run/output/" + RESPONSES] == _lines(template))
        return _receipt(files)
    except (OSError, ValueError, KeyError, TypeError, RuntimeError, OverflowError):
        raise GuardError() from None


def verify(path, receipt):
    """Compare an unchanged workspace to its operator-held, out-of-band receipt."""
    try:
        _require(isinstance(receipt, str) and len(receipt) == 64)
        _require(_receipt(_surface(Path(path))) == receipt)
    except (OSError, ValueError, TypeError):
        raise GuardError() from None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    new = commands.add_parser("prepare")
    new.add_argument("path", type=Path)
    new.add_argument("--version", required=True)
    new.add_argument("--track", choices=("semantic", "nonlean"), required=True)
    new.add_argument("--split", required=True)
    check = commands.add_parser("verify")
    check.add_argument("path", type=Path)
    check.add_argument("receipt")
    args = parser.parse_args()
    try:
        if args.command == "prepare":
            sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
            from qcb_current_admission import load_current_admission

            registry = load_current_admission(args.version).registry()
            print(prepare(registry, args.path, split=args.split, track=args.track))
        else:
            verify(args.path, args.receipt)
            print("STUDENT_WORKSPACE_UNCHANGED")
    except Exception:
        print("STUDENT_WORKSPACE_REFUSED", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
