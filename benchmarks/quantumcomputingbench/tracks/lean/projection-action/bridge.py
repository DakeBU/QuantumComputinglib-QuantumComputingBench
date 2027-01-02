"""Answer-free dev companion to the public LA008 question."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path.insert(0, str(HERE.parent / "next-coverage"))
sys.path.insert(0, str(ROOT))
import checkpoint
from qcb_core import digest
from qcb_current_admission import load_current_admission
from qcb_curriculum import validate_proposals
from qcb_proof_session import ProofSession, UNIVERSE_TASK_SCHEMA, validate_task
from website.scripts.proof_inputs import proof_input_digest

CORE = "qcb-core-la-008"
ID = "7d5960bc-0fba-4308-b506-4ef4c0a4b9bc"
MODES = ("root_only", "proof_dag")
SOURCE = "992681930b83fb8720373887b0a24f520b3c1ce73d192bd6a03a8cd1dbd89b89"
STATEMENTS = "2fe8f547dfc64bcede62c6ce40c8189920f7daaaa28f931ff48cc475b8827e37"
PEERS = {
    "train/54bb8f8f-aea8-455a-a1e6-5c86ab7ebeb4.json":
        "dd1f2d45bca310e8fa368a37491f963a28189b848d6668d29fd9aca09197a3f9",
    "dev/11a21cc1-2c02-4012-90f2-78facd133a47.json":
        "bdac1aeee9aa147b7be124eb3c0456ca9ae9df8c81c1a03f42885667e7203f28",
}


def _read(path, expected):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != expected:
        raise ValueError("recheck the public statement or companion metadata")
    return json.loads(raw)


def _statements():
    return _read(HERE / "obligations.json", STATEMENTS)


def _bind(report, item):
    row = report["focus"][CORE]
    if (row["split"] != "dev" or row["item_digest"] != digest(item)
            or row["contract_hash"] != "713df377e45237947cc505da3883231cdc9e2105d18e8eab77e7cdbc987289a8"):
        raise ValueError("dev item or mathematical contract changed")
    spec = _statements()
    root = next(n for n in spec["nodes"] if n["id"] == spec["root_id"])
    proposal = {k: row[k] for k in ("split", "contract_hash", "family", "split_group",
                                    "item_id", "item_digest")}
    proposal.update(
        author="Codex (AI-assisted contribution via XiajieHuang)", proposal_id=ID,
        core_id=CORE, track="lean", view_id="qcb-course-la-008-v1",
        view_kind="agentic_proof_curriculum", snapshot_id=report["snapshot"],
        catalog_hash=report["catalog"], runtime_revision=report["runtime"],
        qualification_digest=report["qualification"], graph_source_commit=report["graph_revision"],
        source_nodes=row["target_nodes"] + row["supporting_nodes"],
        formal_context=dict(imports=spec["imports"], target=root["target"],
                            universe_parameters=spec["universe_parameters"],
                            preamble="open scoped BigOperators"),
        admission="candidate_not_counted", dedup_review_required=True,
        canonical_formal_admission=False, new_mathematical_cores=0,
    )
    # Keep the source identities with the operator and do not copy item solutions.
    task = {k: proposal[k] for k in ("core_id", "contract_hash", "family", "split", "snapshot_id")}
    task.update({k: item[k] for k in ("question", "assumptions", "conventions")})
    task.update(spec, schema_version=UNIVERSE_TASK_SCHEMA, interfaces=[],
                library_revision=report["runtime"], alignment_status="public_draft_under_review")
    return validate_task(task), proposal


def checked():
    provider = load_current_admission(checkpoint.VERSION)
    public = checkpoint.public_inputs()
    report = checkpoint.build(provider, public)
    checkpoint.check(report)
    catalog, items, _ = provider.catalog()
    task, proposal = _bind(report, items[CORE])
    rows = [row for track in public["proposals"].values() for row in track.values()]
    rows.extend(_read(HERE.parent / "isometry-padding" / f, h) for f, h in PEERS.items())
    merged = validate_proposals(catalog, [*rows, proposal])
    if merged["new_cores_admitted"] != 0 or merged["distributed_lock_claimed"]:
        raise ValueError("draft must not change admission or ownership")
    return task, dict(in_memory_merge=merged, proposal_digest=digest(proposal),
                      prior_course_digest=report["course_digest"])


def project(task, mode):
    if mode not in MODES or task["split"] != "dev" or task["core_id"] != CORE:
        raise ValueError("expected the dev companion and a supported mode")
    return ProofSession(task, mode=mode, exposure="closed_book").agent_input()


def elaborate():
    """Check just the sealed propositions with a fixed preamble. Accept no proof text."""
    if proof_input_digest(ROOT) != SOURCE:
        raise ValueError("recheck production Lean sources")
    version = subprocess.check_output(["lean", "--version"], cwd=ROOT, text=True, encoding="utf-8")
    if not version.startswith("Lean (version 4.33.0,"):
        raise ValueError("use the pinned toolchain")
    spec = _statements()
    lines = ["import " + name for name in spec["imports"]]
    lines += ["open scoped BigOperators", "universe " + " ".join(spec["universe_parameters"])]
    lines += ["example : Prop := (" + n["target"] + ")" for n in spec["nodes"]]
    with TemporaryDirectory(prefix="la008-") as temp:
        src = Path(temp) / "Statements.lean"
        src.write_text("\n".join(lines) + "\n", encoding="utf-8")
        p = subprocess.run(["lean", "-DwarningAsError=true", str(src)], cwd=ROOT,
                           capture_output=True, timeout=180, text=True, encoding="utf-8")
        if p.returncode or p.stdout or p.stderr:
            raise ValueError("unexpected Lean diagnostic: " + (p.stdout + p.stderr)[:400])
    if proof_input_digest(ROOT) != SOURCE:
        raise ValueError("Lean sources changed during elaboration")
    return dict(elaborated=len(spec["nodes"]), production_sources=SOURCE, proofs_checked=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("check").add_argument("--lean", action="store_true")
    sub.add_parser("input").add_argument("mode", choices=MODES)
    args = parser.parse_args()
    task, audit = checked()
    if args.action == "input":
        result = project(task, args.mode)
    else:
        result = dict(audit, core_id=CORE, split=task["split"], task_hash=digest(task),
                      inputs={k: digest(project(task, k)) for k in MODES},
                      statements_sha256=STATEMENTS, canonical_course_modified=False,
                      model_performance_measured=False)
        if args.lean:
            result["lean"] = elaborate()
    print(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False))


if __name__ == "__main__":
    main()
