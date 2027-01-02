"""Paired public-test projections for LA015 and LA016, with no proof exports."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "projection-action"))
import bridge
from bridge import checkpoint, digest, load_current_admission, validate_proposals
from qcb_proof_session import ProofSession, TASK_SCHEMA, validate_task

# Task name, proposal UUID, mathematical contract and raw statement digest.
SPECS = {
    "LA015": ("d68b343f-77c5-4aef-8782-fc313e1ded76",
              "bc4e15074deae045466bc02c4ce3414069aec77ee27c77e71a0bee2be453b5df",
              "fe9b715d79aac6679867802a2b437085b492cf0a84bd8989e547043be171d1bc"),
    "LA016": ("0dff60f8-592e-4255-87ef-48efeabfb16b",
              "fdd526493c11aaf1f3803de3c7e00ae7ecf3828571081cf35deca3d6295bbf1d",
              "f569d2e1f09b7989d3600dc494e5bbde91635617d6250d61e76d9db5e1812193"),
}
GROUP = "native-expansion-mechanism-015+native-expansion-mechanism-016"
FIELDS = ("question", "assumptions", "conventions")


def _spec(name):
    if name not in SPECS:
        raise ValueError("unknown public item")
    return bridge._read(HERE / (name + ".json"), SPECS[name][2])


def _bind(name, report, items):
    spec = _spec(name)
    core = "qcb-core-la-" + name[2:]
    row = report["focus"][core]
    item = items[core]
    uuid, contract, _ = SPECS[name]
    if (row["split"] != "test_public" or row["split_group"] != GROUP
            or row["contract_hash"] != contract or digest(item) != row["item_digest"]):
        raise ValueError("public test, family, contract or item changed")
    root = next(n for n in spec["nodes"] if n["id"] == spec["root_id"])
    proposal = {k: row[k] for k in ("split", "contract_hash", "family", "split_group",
                                    "item_id", "item_digest")}
    proposal.update(
        author="Codex (AI-assisted contribution via XiajieHuang)", proposal_id=uuid,
        core_id=core, track="lean", view_id=core.replace("qcb-core", "qcb-course") + "-v1",
        view_kind="agentic_proof_curriculum", snapshot_id=report["snapshot"],
        catalog_hash=report["catalog"], runtime_revision=report["runtime"],
        qualification_digest=report["qualification"], graph_source_commit=report["graph_revision"],
        source_nodes=row["target_nodes"] + row["supporting_nodes"],
        formal_context=dict(imports=spec["imports"], target=root["target"],
                            universe_parameters=[], preamble="open scoped BigOperators"),
        admission="candidate_not_counted", dedup_review_required=True,
        canonical_formal_admission=False, new_mathematical_cores=0,
    )
    task = {k: proposal[k] for k in ("core_id", "contract_hash", "family", "split", "snapshot_id")}
    task.update({k: item[k] for k in FIELDS})
    task.update(spec, schema_version=TASK_SCHEMA, interfaces=[],
                library_revision=report["runtime"], alignment_status="public_draft_under_review")
    return validate_task(task), proposal


def checked():
    provider = load_current_admission(checkpoint.VERSION)
    public = checkpoint.public_inputs()
    report = checkpoint.build(provider, public)
    checkpoint.check(report)
    catalog, items, _ = provider.catalog()
    rows = [row for track in public["proposals"].values() for row in track.values()]
    rows.extend(bridge._read(bridge.HERE.parent / "isometry-padding" / f, h)
                for f, h in bridge.PEERS.items())
    rows.append(bridge._bind(report, items[bridge.CORE])[1])
    tasks, hashes = {}, {}
    for name in SPECS:
        tasks[name], proposal = _bind(name, report, items)
        rows.append(proposal)
        hashes[name] = digest(proposal)
    merged = validate_proposals(catalog, rows)
    if merged["new_cores_admitted"] or merged["distributed_lock_claimed"]:
        raise ValueError("unexpected change to course admission")
    return tasks, dict(in_memory_merge=merged, proposal_digests=hashes,
                       prior_course_digest=report["course_digest"], split_group=GROUP)


def project(task, mode):
    """Keep independent question answering separate from proving supplied statements."""
    if task["split"] != "test_public" or task["core_id"] not in {
            "qcb-core-la-015", "qcb-core-la-016"}:
        raise ValueError("expected a public rotation task")
    if mode == "question":
        return {k: task[k] for k in FIELDS}
    if mode not in bridge.MODES:
        raise ValueError("unknown projection")
    return ProofSession(task, mode=mode, exposure="closed_book").agent_input()


def elaborate():
    if bridge.proof_input_digest(bridge.ROOT) != bridge.SOURCE:
        raise ValueError("production inputs changed")
    version = subprocess.check_output(["lean", "--version"], cwd=bridge.ROOT, text=True)
    if not version.startswith("Lean (version 4.33.0,"):
        raise ValueError("use the pinned toolchain")
    counts = {}
    with TemporaryDirectory(prefix="rotation-targets-") as temp:
        for name in SPECS:
            spec = _spec(name)
            src = Path(temp) / (name + ".lean")
            lines = ["import " + m for m in spec["imports"]] + ["open scoped BigOperators"]
            lines.extend("example : Prop := (" + n["target"] + ")" for n in spec["nodes"])
            src.write_text("\n".join(lines) + "\n", encoding="utf-8")
            p = subprocess.run(["lean", "-DwarningAsError=true", str(src)], cwd=bridge.ROOT,
                               capture_output=True, timeout=180, text=True, encoding="utf-8")
            if p.returncode or p.stdout or p.stderr:
                raise ValueError("unexpected Lean diagnostic: " + (p.stdout + p.stderr)[:400])
            counts[name] = len(spec["nodes"])
    if bridge.proof_input_digest(bridge.ROOT) != bridge.SOURCE:
        raise ValueError("Lean sources changed during check")
    return dict(elaborated=counts, production_sources=bridge.SOURCE, proofs_checked=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    action = parser.add_subparsers(dest="action", required=True)
    action.add_parser("check").add_argument("--lean", action="store_true")
    export = action.add_parser("input")
    export.add_argument("name", choices=SPECS)
    export.add_argument("mode", choices=("question", *bridge.MODES))
    args = parser.parse_args()
    tasks, audit = checked()
    if args.action == "input":
        result = project(tasks[args.name], args.mode)
    else:
        inputs = {n: {mode: digest(project(t, mode)) for mode in ("question", *bridge.MODES)}
                  for n, t in tasks.items()}
        result = dict(audit, inputs=inputs, task_hashes={n: digest(t) for n, t in tasks.items()},
                      split="test_public", canonical_course_modified=False,
                      model_performance_measured=False)
        if args.lean:
            result["lean"] = elaborate()
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
