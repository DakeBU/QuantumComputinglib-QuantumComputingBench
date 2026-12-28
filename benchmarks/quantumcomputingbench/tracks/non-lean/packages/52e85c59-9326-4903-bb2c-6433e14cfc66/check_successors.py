"""Read-only audit of withdrawn contracts. No active policy or score is updated."""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BENCH = HERE.parents[3]
ROOT = BENCH.parents[1]
sys.path.insert(0, str(BENCH / "src"))
from qcb_core import digest, read_json
from qcb_curriculum import core_contract
from qcb_integrity import text_sha
from qcb_textbook_policy import check_exposition, check_source_bindings, question_successor

REVIEWED = "e49838e89b24cba5a795c6b4228db1db7868ab15507c33dad54c696fed3698d4"


def check(condition, message):
    if not condition:
        raise ValueError(message)


def read_batch():
    manifest = read_json(HERE / "manifest.json")
    check(digest(manifest) == REVIEWED and manifest["package_id"] == HERE.name, "manifest differs")
    originals = {i["core_id"]: i for i in read_json(BENCH / "data/public/nl-v12/release.json")}
    native = {i["core_id"]: i for i in read_json(BENCH / "data/native_nl/batch2_scientific_algorithms.json")}
    held = {i["core_id"]: i for i in read_json(BENCH / "shared/current-policy.json")["withdrawals"]}
    cases = {}
    for num, row in manifest["cases"].items():
        cid = row["core_id"]
        check(held[cid] == row["prior_withdrawal"], "withdrawal changed, reconcile first")
        check(all(native[cid][k] == originals[cid][k] for k in
                  ("question", "reference_answer", "rubric", "assumptions", "conventions", "semantic_steps")),
              "native and released mathematical fields differ")
        cases[num] = (originals[cid], read_json(BENCH / row["repair"]), read_json(BENCH / row["review"]))
    if (BENCH / "src/qcb_runtime_inputs.py").is_file():
        from qcb_runtime_inputs import load_history
        check_catalog(load_history()["catalog"], manifest, cases)
    return manifest, cases


def check_catalog(catalog, manifest, cases):
    held = {c["core_id"]: c for c in catalog["withheld_cores"]}
    active = {c["core_id"] for c in catalog["cores"]}
    check(catalog["catalog_hash"] == manifest["catalog_hash"]
          and catalog["snapshot_id"] == manifest["graph_snapshot"]
          and len(held) == len(catalog["withheld_cores"]) == 15
          and not active.intersection(held), "historical population changed")
    for old, _, _ in cases.values():
        item = held[old["core_id"]]
        check(item["item_digest"] == digest(old)
              and item["contract_hash"] == digest(core_contract(old))
              and all(item[k] == old[k] for k in ("family", "key", "split", "target_nodes"))
              and item["proposal_only"] is True and item["status"] == "withheld_not_current_gold",
              "held identity changed")


def audit(manifest, cases):
    check(set(manifest["cases"]) == set(cases), "case omitted")
    inputs = {key: {} for key in manifest["input_digests"]}
    for num, (old, proposal, review) in cases.items():
        row = manifest["cases"][num]
        prior = row["prior_withdrawal"]
        old_review = read_json(BENCH / prior["review"])
        findings = [v for v in old_review["items"] if v["core_id"] == old["core_id"]]
        check(digest(old_review) == prior["review_digest"] and len(findings) == 1
              and digest(findings[0]) == prior["finding_digest"]
              and findings[0]["verdict"] in {"uncertain", "reject"}, "old review differs")
        check(digest(old) == prior["predecessor_item_digest"] == findings[0]["item_digest"]
              == proposal["supersedes_item_digest"] == review["original_item_digest"]
              and old["key"] == proposal["supersedes_key"] and old["split"] == "test_public",
              "changed predecessor")
        check(old["core_id"] == row["core_id"] == proposal["core_id"] == review["core_id"]
              and proposal["admission"] == "pending_distinct_review"
              and proposal["question_version"] == review["question_version"] == 2
              and len({proposal["author"], review["reviewer"], review["question_first_solver"]}) == 3
              and review["human_approval"] is False and review["verdict"] == "accept",
              "wrong identity or disposition")
        original = core_contract(old)
        fields = ["question"]
        if "conventions" in proposal:
            fields.append("conventions")
            check(proposal["conventions"] == review["successor_conventions"]
                  and review["original_conventions"] == old["conventions"]
                  and fields == review["changed_contract_fields"], "convention drift")
        revised = {**original, **{k: proposal[k] for k in fields}}
        check(set(original) & set(proposal) == set(fields)
              and all(original[k] != revised[k] for k in fields)
              and digest(original) == proposal["supersedes_contract_hash"] == review["original_contract_hash"]
              and digest(revised) == review["successor_contract_hash"], "contract mismatch")
        check_exposition(proposal["exposition"], old)
        steps = proposal["exposition"]["semantic_steps"]
        answers = proposal["reference_answer"].split("\n\n")
        rubric = proposal["rubric"]
        check(len(steps) == len(rubric) == len(answers) == 5 and
              [s["supporting_nodes"] for s in steps] == [s["supporting_nodes"] for s in old["semantic_steps"]],
              "changed step binding")
        check_source_bindings(proposal["source_checks"])
        check_source_bindings(review["source_checks"])
        check(digest(proposal) == row["proposal_digest"] == review["repair_record_digest"]
              and digest(review) == row["review_digest"], "unreviewed contents")
        inputs["prompts"][num] = {k: revised[k] for k in ("question", "assumptions", "conventions")}
        inputs["prompts"][num].update(tag=proposal["key"].split("-textbook-question-v2-")[1],
                                      change_scope=proposal["change_scope"])
        inputs["answer_steps"][num] = dict(summary=proposal["exposition"]["core_summary"],
            steps=[dict(claim=s["claim"], derivation=a, criterion=r["criterion"])
                   for s, a, r in zip(steps, answers, rubric)])
        inputs["question_first"][num] = review["question_first"]
        keys = ["verdict", "substantive_reconstruction", "contract_change_assessment"]
        if "conventions" in fields:
            keys.append("convention_change_assessment")
        inputs["comparison"][num] = {key: review[key] for key in keys}
    check({k: digest(v) for k, v in inputs.items()} == manifest["input_digests"], "review inputs differ")


def replay(manifest, cases):
    """Use the original policy code only on its own historical inputs."""
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    check(head == manifest["historical_commit"], "use the recorded historical checkout for replay")
    check(not subprocess.check_output(["git", "diff", "HEAD", "--name-only"], cwd=ROOT),
          "historical tracked files must be unchanged")
    pin = manifest["source_registry"]["historical_sha256_lf"]
    check(text_sha(ROOT / "website/research/sources.json") == pin, "wrong source epoch")
    for num, (old, _, review) in cases.items():
        view, _ = question_successor(manifest["cases"][num], old)
        check(view is not None and digest(core_contract(view)) == review["successor_contract_hash"]
              and view["question_successor"]["additional_core_count"] == 0,
              "historical resolver rejected the proposed change")


def export(out, cases):
    out.mkdir(parents=True, exist_ok=False)
    with (out / "questions.jsonl").open("x", encoding="utf-8", newline="\n") as tasks, \
            (out / "operator.jsonl").open("x", encoding="utf-8", newline="\n") as keys:
        for num, (old, proposal, review) in cases.items():
            token = digest([REVIEWED, num])
            prompt = dict(id=token, assumptions=old["assumptions"],
                          conventions=proposal.get("conventions", old["conventions"]),
                          question=proposal["question"])
            tasks.write(json.dumps(prompt, ensure_ascii=False) + "\n")
            keys.write(json.dumps(dict(id=token, proposal=proposal, review=review),
                                  ensure_ascii=False) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--historical-replay", action="store_true")
    parser.add_argument("--export", type=Path)
    args = parser.parse_args()
    manifest, cases = read_batch()
    audit(manifest, cases)
    if args.historical_replay:
        replay(manifest, cases)
    if args.export:
        export(args.export, cases)
    print(json.dumps(dict(proposals=len(cases), changed_conventions=sum(
        "conventions" in row[1] for row in cases.values()), new_admissions=0,
        registry_matches_historical=text_sha(ROOT / "website/research/sources.json")
        == manifest["source_registry"]["historical_sha256_lf"],
        historical_resolver_exercised=args.historical_replay, current_policy_installed=False)))
