"""Pre-admission views of two existing public cores. No prediction endpoint."""
import argparse
import json
from pathlib import Path
import sys

import replay

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "next-coverage"))
import checkpoint
from qcb_core import digest, read_json
from qcb_current_admission import load_current_admission
from qcb_curriculum import validate_proposals
from qcb_proof_session import ProofSession, TASK_SCHEMA, validate_task
from replay import require

DRAFTS = {
    "train": ("qcb-core-la-009", "54bb8f8f-aea8-455a-a1e6-5c86ab7ebeb4"),
    "dev": ("qcb-core-la-010", "11a21cc1-2c02-4012-90f2-78facd133a47"),
}
MODES = ("root_only", "proof_dag")


def _read_draft(split):
    return read_json(HERE / split / (DRAFTS[split][1] + ".json"))


def _bind(split, draft, report, item):
    core, proposal_id = DRAFTS[split]
    row = report["focus"][core]
    obligations = json.loads(replay.pinned(split + "/obligations.json"))
    root = obligations["nodes"][-1]
    require(root["id"] == obligations["root_id"], "missing root")
    expected = {
        "proposal_id": proposal_id, "core_id": core, "track": "lean",
        "view_id": core.replace("qcb-core", "qcb-course") + "-v1",
        "view_kind": "agentic_proof_curriculum", "split": split,
        "snapshot_id": report["snapshot"], "catalog_hash": report["catalog"],
        "runtime_revision": report["runtime"], "qualification_digest": report["qualification"],
        "graph_source_commit": report["graph_revision"],
        "source_nodes": row["target_nodes"] + row["supporting_nodes"],
        "formal_context": {"imports": obligations["imports"], "target": root["target"],
                           "universe_parameters": [], "preamble": "open scoped BigOperators"},
        "admission": "candidate_not_counted",
    }
    require(all(draft[k] == value for k, value in expected.items()), "draft context drift")
    require(draft["canonical_formal_admission"] is False and draft["dedup_review_required"] is True
            and draft["new_mathematical_cores"] == 0, "unexpected admission")
    require(digest(item) == row["item_digest"] and row["split"] == split and
            all(draft[k] == row[k] for k in ("family", "split_group", "contract_hash",
                                              "item_digest", "item_id")), "item or family drift")
    # Only the public question and its own metadata cross this projection.
    task = {k: draft[k] for k in ("core_id", "contract_hash", "family", "split", "snapshot_id")}
    task.update({k: item[k] for k in ("question", "assumptions", "conventions")})
    task.update(obligations, schema_version=TASK_SCHEMA, interfaces=[],
                library_revision=report["runtime"], alignment_status="public_draft_under_review")
    return validate_task(task)


def checked():
    for name in replay.PIN:
        replay.pinned(name)
    provider = load_current_admission(checkpoint.VERSION)
    public = checkpoint.public_inputs()
    report = checkpoint.build(provider, public)
    checkpoint.check(report)
    catalog, items, _ = provider.catalog()
    rows = [row for track in public["proposals"].values() for row in track.values()]
    tasks = {}
    for split, (core, _) in DRAFTS.items():
        draft = _read_draft(split)
        tasks[split] = _bind(split, draft, report, items[core])
        rows.append(draft)
    merged = validate_proposals(catalog, rows)
    require(merged["new_cores_admitted"] == 0, "unexpected new cores")
    return tasks, {**merged, "prior_course_digest": report["course_digest"]}


def project(task, mode):
    require(mode in MODES, "invalid proof mode")
    return ProofSession(task, mode=mode, exposure="closed_book").agent_input()


def training(task):
    require(task["split"] == "train" and task["core_id"] == DRAFTS["train"][0],
            "only the training companion may be exported with references")
    packet, source, _, _ = replay.parts("train")
    require(task["nodes"] == packet["nodes"] and task["imports"] == packet["imports"],
            "training target differs from the reviewed module")
    return {"core_id": task["core_id"], "split": task["split"], "task_hash": digest(task),
            "contract_hash": task["contract_hash"], "reference_module": source,
            "explanation": replay.pinned("train/derivation.md")}


def audit(tasks, merged):
    rows = []
    for split, task in tasks.items():
        rows.append({"core_id": task["core_id"], "split": split,
                     "contract_hash": task["contract_hash"], "task_hash": digest(task),
                     "proposal_digest": digest(_read_draft(split)),
                     "nodes": len(task["nodes"]),
                     "edges": sum(len(n["depends_on"]) for n in task["nodes"]),
                     "input_digests": {mode: digest(project(task, mode)) for mode in MODES}})
    return {"schema": "qcb.isometry_drafts.v1", "drafts": rows, "in_memory_merge": merged,
            "canonical_course_modified": False, "model_performance_measured": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("check")
    sub.add_parser("train-reference")
    student = sub.add_parser("input")
    student.add_argument("split", choices=DRAFTS)
    student.add_argument("mode", choices=MODES)
    args = parser.parse_args()
    tasks, merged = checked()
    if args.action == "input":
        data = project(tasks[args.split], args.mode)
    elif args.action == "train-reference":
        data = training(tasks["train"])
    else:
        data = audit(tasks, merged)
    print(json.dumps(data, indent=2, sort_keys=True, ensure_ascii=False))


if __name__ == "__main__":
    main()
