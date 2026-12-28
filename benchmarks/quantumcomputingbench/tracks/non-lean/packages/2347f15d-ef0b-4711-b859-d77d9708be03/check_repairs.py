"""Verify three question-only successors without writing to the active policy."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
BENCH = HERE.parents[3]
ROOT = BENCH.parents[1]
sys.path.insert(0, str(BENCH / "src"))
from qcb_core import digest, read_json
from qcb_curriculum import core_contract
from qcb_integrity import text_sha
from qcb_textbook_policy import check_exposition, check_source_bindings, question_successor

PIN = "26f12be9a862134a2c78b5d4c6bdfc1d8b056a8fa4487cd0d6cc25bee6a37df7"


def require(ok, label):
    if not ok:
        raise ValueError(label)


def read_cases():
    manifest = read_json(HERE / "manifest.json")
    require(digest(manifest) == PIN and HERE.name == manifest["package_id"], "changed manifest")
    old = {r["core_id"]: r for r in read_json(BENCH / "data/public/nl-v12/release.json")}
    policy = read_json(BENCH / "shared/current-policy.json")["withdrawals"]
    held = {r["core_id"]: r for r in policy}
    require(len(policy) == len(held) == 15, "reconcile withdrawal population")
    if (BENCH / "src/qcb_runtime_inputs.py").is_file():
        from qcb_runtime_inputs import load_history
        catalog = load_history()["catalog"]
        require(catalog["catalog_hash"] == manifest["catalog_hash"]
                and catalog["snapshot_id"] == manifest["graph_snapshot"]
                and {r["core_id"] for r in catalog["withheld_cores"]} == set(held)
                and not any(r["core_id"] in held for r in catalog["cores"]), "catalog drift")
    cases = {}
    for num, pair in manifest["cases"].items():
        cid = pair["core_id"]
        require(pair["prior_withdrawal"] == held[cid], "reconcile predecessor")
        cases[num] = old[cid], read_json(BENCH / pair["repair"]), read_json(BENCH / pair["review"])
    return manifest, cases


def check(manifest, cases):
    require(set(manifest["cases"]) == set(cases) == {"203", "305", "309"}, "missing case")
    inputs = {key: {} for key in manifest["input_digests"]}
    for num, (old, repair, review) in cases.items():
        row = manifest["cases"][num]
        prior = row["prior_withdrawal"]
        cid = old["core_id"]
        report = read_json(BENCH / prior["review"])
        findings = [f for f in report["items"] if f["core_id"] == cid]
        require(digest(report) == prior["review_digest"] and len(findings) == 1
                and digest(findings[0]) == prior["finding_digest"]
                and findings[0]["verdict"] in {"uncertain", "reject"}
                and findings[0]["item_digest"] == prior["predecessor_item_digest"] == digest(old)
                and old["split"] == "test_public", "prior evidence mismatch")
        require(cid == repair["core_id"] == review["core_id"] == row["core_id"]
                and old["key"] == repair["supersedes_key"] == row["predecessor_key"]
                and digest(old) == repair["supersedes_item_digest"] == review["original_item_digest"]
                and repair["question_version"] == review["question_version"] == 2
                and repair["admission"] == "pending_distinct_review"
                and review["verdict"] == "accept" and review["human_approval"] is False
                and len({review["reviewer"], review["question_first_solver"], repair["author"]}) == 3,
                "wrong disposition or identity")
        contract = core_contract(old)
        require(contract.keys() & repair.keys() == {"question"}
                and old["question"] != repair["question"]
                and digest(contract) == review["original_contract_hash"] == repair["supersedes_contract_hash"]
                and digest(dict(contract, question=repair["question"])) == review["successor_contract_hash"],
                "question-only scope violated")
        check_exposition(repair["exposition"], old)
        steps = repair["exposition"]["semantic_steps"]
        parts = repair["reference_answer"].split("\n\n")
        rubric = repair["rubric"]
        require(len(steps) == len(parts) == len(rubric) == old["semantic_step_count"]
                and [s["supporting_nodes"] for s in steps] == [s["supporting_nodes"] for s in old["semantic_steps"]],
                "changed step binding")
        for record in (repair, review):
            check_source_bindings(record["source_checks"])
        native = read_json(ROOT / repair["source_checks"][1]["path"])
        source, = (v for v in native if v["core_id"] == cid)
        require(all(old[k] == source[k] for k in ("question", "reference_answer", "rubric",
                "semantic_steps", "assumptions", "conventions")), "native drift")
        require(digest(repair) == review["repair_record_digest"] == row["proposal_digest"]
                and digest(review) == row["review_digest"], "unreviewed content")
        inputs["prompts"][num] = dict(question=repair["question"], change_scope=repair["change_scope"],
            tag=repair["key"].split("-textbook-question-v2-")[1],
            assumptions=old["assumptions"], conventions=old["conventions"])
        inputs["answer_steps"][num] = dict(summary=repair["exposition"]["core_summary"],
            steps=[dict(claim=s["claim"], derivation=a, criterion=r["criterion"])
                   for s, a, r in zip(steps, parts, rubric)])
        inputs["question_first"][num] = review["question_first"]
        inputs["comparison"][num] = {k: review[k] for k in
            ("verdict", "substantive_reconstruction", "contract_change_assessment")}
    require({k: digest(v) for k, v in inputs.items()} == manifest["input_digests"], "input mismatch")


def replay(manifest, cases):
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()
    require(git("rev-parse", "HEAD") == manifest["historical_commit"]
            and not git("diff", "HEAD", "--name-only")
            and text_sha(ROOT / "website/research/sources.json") == manifest["source_registry"]["historical_sha256_lf"],
            "requires a clean historical tree at the recorded commit")
    for num, (old, _, review) in cases.items():
        view, _ = question_successor(manifest["cases"][num], old)
        require(view and digest(core_contract(view)) == review["successor_contract_hash"]
                and view["question_successor"]["additional_core_count"] == 0, "resolver rejected successor")


def export(out, cases):
    out.mkdir(parents=True, exist_ok=False)
    with (out / "questions.jsonl").open("x", encoding="utf8") as prompts, \
            (out / "operator.jsonl").open("x", encoding="utf8") as keys:
        for num, (old, repair, review) in cases.items():
            token = digest([PIN, num])
            prompt = dict(id=token, question=repair["question"], conventions=old["conventions"],
                          assumptions=old["assumptions"])
            prompts.write(json.dumps(prompt, ensure_ascii=False) + "\n")
            keys.write(json.dumps(dict(id=token, proposal=repair, review=review), ensure_ascii=False) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--historical-replay", action="store_true")
    parser.add_argument("--export", type=Path)
    args = parser.parse_args()
    manifest, cases = read_cases()
    check(manifest, cases)
    if args.historical_replay:
        replay(manifest, cases)
    if args.export:
        export(args.export, cases)
    print(json.dumps(dict(reviewed=len(cases), new_admissions=0, historical_replay=args.historical_replay,
          registry_matches_frozen=text_sha(ROOT / "website/research/sources.json")
          == manifest["source_registry"]["historical_sha256_lf"])))
