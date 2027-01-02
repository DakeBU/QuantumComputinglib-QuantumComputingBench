"""Matched planning inputs from the public Lean v7 evaluator obligation DAGs.

This diagnostic changes what a planner sees. It does not recover library or
proof-term dependencies, run a model, execute Lean or score responses. Only
one value of row["prompts"] at a time belongs in a fresh planning session.
The CLI prints aggregate provenance and counts only.
"""
import argparse
from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "src"))
from qcb_core import digest
from qcb_proof_session import validate_task

ARMS = ("question", "flat", "structured")
COURSE_DIGEST = "aa36cbf639ee5baad7708e6dd8bc06124cc2062e9492acf460fa4f7917635b08"
INSTRUCTION = (
    "Give a prose proof plan for the exact target. Explain how to establish "
    "each intermediate claim you use and how the claims and assumptions "
    "combine to prove the target. Do not submit code."
)


def _check_seed(seed):
    if type(seed) is not int or not 0 <= seed < 2**32:
        raise ValueError("seed must be an unsigned 32-bit integer")


def project(task, *, seed=0):
    """Project one trusted evaluator task. This is not a free-text sanitizer."""
    _check_seed(seed)
    task = validate_task(task)
    nodes = {node["id"]: node for node in task["nodes"]}
    root = task["root_id"]
    target = nodes[root]["target"]

    # Assign labels after permutation. Neither card order nor edge order
    # depends on the source array order, topological ranks or adjacency.
    order = sorted(nodes.keys() - {root},
                   key=lambda key: (digest([seed, task["core_id"], key]), key))
    aliases = {"target": root, **{f"C{i:02}": key for i, key in enumerate(order, 1)}}
    label = {key: alias for alias, key in aliases.items()}
    operator = {k: task[k] for k in ("core_id", "contract_hash", "family", "split",
                                     "snapshot_id", "library_revision")}
    operator.update(
        task_hash=digest(task), seed=seed, aliases=aliases,
        # Literal equality on the task's interface list cannot establish
        # which proofs or other shortcuts are available through imports.
        exact_root_interface_text_match=any(i["type"] == target for i in task["interfaces"]),
        skip=None if order else "no_contrast",
    )
    if not order:
        return {"operator": operator, "prompts": {}}

    # Whitelist statement fields only. Preserve the frozen syntax, including
    # inline decidable side conditions intrinsic to the statement.
    question = {k: task[k] for k in ("question", "assumptions", "conventions", "imports")}
    question.update(instruction=INSTRUCTION, universe_parameters=task.get("universe_parameters", []),
                    target=target)
    flat = deepcopy(question)
    flat["cards"] = [{"id": label[key], "statement": nodes[key]["target"]} for key in order]
    structured = deepcopy(flat)
    # Keep every direct predecessor in a single AND tail for its head.
    structured["edges"] = [
        {"head": head, "requires": sorted(label[d] for d in nodes[key]["depends_on"])}
        for head, key in aliases.items() if nodes[key]["depends_on"]
    ]
    return {"operator": operator,
            "prompts": {"question": question, "flat": flat, "structured": structured}}


def project_course(*, seed=0):
    """Return the complete in-memory operator packet for the pinned course."""
    _check_seed(seed)
    from qcb_current_admission import load_current_admission

    provider = load_current_admission("qcb-current-lean433-v1")
    identity = provider.identity
    plan, views, report = provider.course_reader()
    if (identity["admitted"] is not True or report["runtime_admission"] != identity
            or digest(plan) != COURSE_DIGEST or report["course_digest"] != COURSE_DIGEST
            or set(views) != {entry["view_id"] for entry in plan["entries"]}):
        raise ValueError("expected the admitted v7 runtime plan and its exact view set")
    rows = []
    for entry in plan["entries"]:
        task = views[entry["view_id"]]["task"]
        if digest(task) != entry["task_hash"] or task["library_revision"] != identity["runtime_revision"]:
            raise ValueError("task differs from the pinned course")
        rows.append(project(task, seed=seed))
    return {"course_id": plan["course_id"], "course_digest": COURSE_DIGEST,
            "runtime_revision": identity["runtime_revision"],
            "qualification_digest": identity["qualification_digest"], "seed": seed, "rows": rows}


def audit(*, seed=0):
    """Count cards and edges once per matched task across all public splits."""
    packet = project_course(seed=seed)
    rows = packet["rows"]
    matched = [row for row in rows if row["operator"]["skip"] is None]
    structures = [row["prompts"]["structured"] for row in matched]
    sizes = [len(edge["requires"]) for p in structures for edge in p["edges"]]
    return {
        **{k: v for k, v in packet.items() if k != "rows"},
        "projection_digest": digest(packet),
        "evidence_class": "evaluator_supplied_AND_obligation_graph",
        "tasks": len(rows), "matched": len(matched), "no_contrast": len(rows) - len(matched),
        "by_split": dict(Counter(row["operator"]["split"] for row in matched)),
        "by_arm": dict(Counter(arm for row in matched for arm in row["prompts"])),
        "cards": sum(len(p["cards"]) for p in structures),
        "edges": len(sizes), "multi_premise_edges": sum(n > 1 for n in sizes),
        "direct_dependencies": sum(sizes),
        "exact_root_interface_text_matches": sum(
            row["operator"]["exact_root_interface_text_match"] for row in matched),
        "model_performance_measured": False, "new_mathematical_cores": 0,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("action", choices=["audit"])
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args()
    try:
        result = audit(seed=args.seed)
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(result, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
