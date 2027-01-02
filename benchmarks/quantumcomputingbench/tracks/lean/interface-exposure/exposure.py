"""Check direct use of listed interfaces in the admitted public Lean course.

No files, proof strings or model responses are accepted on the command line.
Only the pinned public course supplies the targets and qualified names.
"""
from collections import defaultdict
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path.insert(0, str(HERE.parent / "planning-visibility"))
sys.path.insert(0, str(ROOT))
from visibility import COURSE_DIGEST
from qcb_core import digest
from qcb_proof_session import validate_task
from qcb_current_admission import PROOF, RUNTIME, load_current_admission
from qcb_lean import APPROVED_AXIOMS
from website.scripts.proof_inputs import proof_input_digest

SOURCE = "992681930b83fb8720373887b0a24f520b3c1ce73d192bd6a03a8cd1dbd89b89"
QUALIFICATION = "abcb5f8c64e8dc0b42fc5d4dcade88170cab1ab6edbe4e9257fd0af036e15fe8"


def _course():
    provider = load_current_admission("qcb-current-lean433-v1")
    plan, views, report = provider.course_reader()
    identity = provider.identity
    if (identity["admitted"] is not True or report["runtime_admission"] != identity
            or identity["qualification_digest"] != QUALIFICATION
            or identity["runtime_revision"] != RUNTIME or identity["proof_inputs_sha256"] != PROOF
            or digest(plan) != COURSE_DIGEST or report["course_digest"] != COURSE_DIGEST
            or set(views) != {e["view_id"] for e in plan["entries"]}):
        raise ValueError("unrecognized public course")
    tasks = []
    for entry in plan["entries"]:
        task = validate_task(views[entry["view_id"]]["task"])
        if digest(task) != entry["task_hash"] or task["library_revision"] != identity["runtime_revision"]:
            raise ValueError("course task drift")
        tasks.append(task)
    return tasks


def _root(task):
    return next(n["target"] for n in task["nodes"] if n["id"] == task["root_id"])


def _source(group, replay=None):
    lines = ["import " + name for name in group[0][1]["imports"]]
    lines += ["open scoped BigOperators", "set_option maxHeartbeats 400000"]
    # Preserve unused hypothesis names in the frozen statements.
    lines.append("set_option linter.unusedVariables false")
    proofs, reports = {}, {}
    for index, task in group:
        if task["imports"] != group[0][1]["imports"]:
            raise ValueError("do not pool different import contexts")
        lines.append("section")
        if task.get("universe_parameters"):
            lines.append("universe " + " ".join(task["universe_parameters"]))
        root = _root(task)
        # Check the target and name resolution even when all attempts fail.
        lines.append(f"example : Prop := ({root})")
        for j, card in enumerate(task["interfaces"]):
            lines.append("#check @" + card["name"])
            for form, prefix in enumerate(("", "@")):
                key = index, j, form
                if replay is not None and key not in replay:
                    continue
                label = "QcbExposure" + "_".join(map(str, key))
                lines += [f"theorem {label} : {root} :=", "  by exact " + prefix + card["name"]]
                proofs[len(lines)] = key
                if replay is not None:
                    lines.append("#print axioms " + label)
                    reports[len(lines)] = label, key
        lines.append("end")
    return "\n".join(lines) + "\n", proofs, reports


def _run(source):
    with TemporaryDirectory(prefix="qcb-exposure-") as temp:
        path = Path(temp) / "Probe.lean"
        path.write_text(source, encoding="utf-8")
        proc = subprocess.run(["lean", "--json", str(path)], cwd=ROOT, timeout=180,
                              capture_output=True, text=True, encoding="utf-8")
        if proc.stderr or proc.returncode not in (0, 1):
            raise ValueError("unexpected compiler failure")
        return proc.returncode, [json.loads(line) for line in proc.stdout.splitlines()]


def _find(proofs, status, messages):
    mismatches = set()
    for msg in messages:
        if msg["severity"] == "information":
            continue
        row = msg["pos"]["line"]
        if (msg["severity"] != "error" or row not in proofs or row in mismatches
                or not msg["data"].startswith(("Type mismatch\n",
                                                "typeclass instance problem is stuck\n"))):
            raise ValueError(f"unexpected Lean diagnostic on line {row}: {msg['data'][:120]}")
        mismatches.add(row)
    if status != int(bool(mismatches)):
        raise ValueError("compiler status and type mismatches disagree")
    return {key for row, key in proofs.items() if row not in mismatches}


def _check(reports, status, messages):
    if status or any(m["severity"] != "information" for m in messages):
        raise ValueError("clean replay failed")
    seen = {}
    for msg in messages:
        line = msg["pos"]["line"]
        if line not in reports:
            continue
        name, key = reports[line]
        match = re.fullmatch(rf"'{name}' depends on axioms: \[([^\]]+)\]", msg["data"])
        if msg["data"] == f"'{name}' does not depend on any axioms":
            axioms = []
        elif match:
            axioms = sorted(match[1].split(", "))
        else:
            raise ValueError("wrong or malformed axiom report")
        if key in seen or set(axioms) - APPROVED_AXIOMS:
            raise ValueError("duplicate or unapproved axiom evidence")
        seen[key] = axioms
    if len(seen) != len(reports):
        raise ValueError("missing axiom report")
    return seen


def _probe(group):
    source, proofs, _ = _source(group)
    hits = _find(proofs, *_run(source))
    if not hits:
        return {}
    clean, _, reports = _source(group, replay=hits)
    results = _check(reports, *_run(clean))
    if results.keys() != hits:
        raise ValueError("incomplete confirmation")
    return results

def _counts(tasks, seen, indices):
    indices = set(indices)
    pairs = {(i, j) for i in indices for j in range(len(tasks[i]["interfaces"]))}
    text = {(i, j) for i, j in pairs if tasks[i]["interfaces"][j]["type"] == _root(tasks[i])}
    plain, explicit = ({(i, j) for i, j, f in seen if i in indices and f == form}
                       for form in (0, 1))
    direct = plain | explicit
    eligible = {i for i, _ in pairs}
    exposed = {i for i, _ in direct}
    literal = {i for i, _ in text}
    return {
        "tasks": len(indices), "without_interfaces": len(indices - eligible),
        "task_interface_pairs": len(pairs), "attempts": 2 * len(pairs),
        "plain_hits": len(plain), "explicit_hits": len(explicit),
        "both_forms": len(plain & explicit), "direct_pairs": len(direct),
        "plain_tasks": len({i for i, _ in plain}),
        "explicit_only_tasks": len(exposed - {i for i, _ in plain}),
        "text_matches": len(literal), "direct_tasks": len(exposed),
        "direct_without_text_match": len(exposed - literal),
        "text_without_direct_hit": len(literal - exposed),
        "listed_but_no_hit": len(eligible - exposed),
    }


def audit():
    if proof_input_digest(ROOT) != SOURCE:
        raise ValueError("recheck production proof sources")
    version = subprocess.check_output(["lean", "--version"], text=True, encoding="utf-8").strip()
    if not version.startswith("Lean (version 4.33.0,"):
        raise ValueError("use the pinned Lean toolchain")
    tasks = _course()
    groups = defaultdict(list)
    for i, task in enumerate(tasks):
        groups[tuple(task["imports"])].append((i, task))
    seen = {}
    for group in groups.values():
        seen.update(_probe(group))
    if proof_input_digest(ROOT) != SOURCE:
        raise ValueError("proof sources changed during audit")
    matched = [i for i, task in enumerate(tasks) if len(task["nodes"]) > 1]
    return {
        "course_digest": COURSE_DIGEST, "qualification_digest": QUALIFICATION,
        "runtime_revision": RUNTIME, "runtime_proof_inputs_digest": PROOF,
        "live_proof_inputs_digest": SOURCE, "lean": version, "import_contexts": len(groups),
        "all": _counts(tasks, seen, range(len(tasks))),
        "matched": _counts(tasks, seen, matched),
        "matched_by_split": {
            split: _counts(tasks, seen, [i for i in matched if tasks[i]["split"] == split])
            for split in sorted({tasks[i]["split"] for i in matched})
        },
        "observed_axioms": sorted({a for axioms in seen.values() for a in axioms}),
        "evidence_digest": digest([[*key, seen[key]] for key in sorted(seen)]),
        "model_performance_measured": False,
    }


if __name__ == "__main__":
    if len(sys.argv) != 1:
        raise SystemExit("This diagnostic accepts no arguments.")
    print(json.dumps(audit(), indent=2, sort_keys=True))
