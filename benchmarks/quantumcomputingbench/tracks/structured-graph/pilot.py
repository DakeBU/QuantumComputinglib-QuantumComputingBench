"""Offline, public paired graph diagnostics. Only response structure is scored."""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import sys
from uuid import UUID

HERE = Path(__file__).resolve().parent
BENCH = HERE.parents[1]
sys.path.insert(0, str(BENCH / "src"))
from qcb_core import digest, read_json
from qcb_runtime_inputs import load_history

CONDITIONS = ("question", "flat", "structured")
REVIEWED = "c02765b480a10470139e8074560f2399e75e0aba62ef67bd0dc5dfd9167647ac"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def correct(item, labels):
    """Check a closed response domain, never the accompanying argument."""
    if (not isinstance(labels, list) or not all(isinstance(x, str) for x in labels)
            or len(labels) != len(set(labels))):
        return False
    allowed = item["reference"]["valid_choices"]
    if item["problem"]["response_type"] == "order":
        return labels in allowed
    return any(set(labels) == set(option) for option in allowed)


def check_slice(group, cores, nodes, edges, transports):
    parent = group["related_core"]
    if parent:
        actual = cores[parent["core_id"]]
        require(all(actual[k] == v for k, v in parent.items()) and actual["split"] == group["split"],
                "parent contract or split differs")
    used = set()
    for edge in group["edges"]:
        require(edge == edges[edge["id"]], "wrong structural relation")
        used.update([edge["source"], edge["target"]])
    for edge in group["hyperedges"]:
        require(edge == transports[edge["id"]], "incomplete or changed conceptual transport")
        used.update(edge["heads"] + edge["tails"])
    require(sorted(used) == [n["id"] for n in group["nodes"]], "incomplete source slice")
    for node in group["nodes"]:
        require(all(nodes[node["id"]][k] == v for k, v in node.items()), "stale locator")
    cards = group["cards"]
    require(len(set(c["id"] for c in cards)) == len(cards) and
            all(c["source"] in used and c["statement"].strip() for c in cards), "invalid card")


def load():
    manifest = read_json(HERE / "manifest.json")
    require(digest(manifest) == REVIEWED, "reviewed manifest changed")
    catalog = load_history()["catalog"]
    graph = read_json(BENCH / "manifests/release-v3/snapshot.json")
    require(manifest["graph_hash"] == digest(graph)
            and manifest["graph_version"] == graph["schema_version"]
            and manifest["snapshot_id"] == graph["snapshot_id"] == catalog["snapshot_id"]
            and manifest["graph_source_commit"] == graph["commit"] == catalog["graph_source_commit"]
            and manifest["catalog_hash"] == catalog["catalog_hash"], "snapshot or catalog drift")
    cores = {i["core_id"]: i for i in catalog["cores"]}
    indices = [{i["id"]: i for i in graph[k]} for k in ("nodes", "edges", "hyperedges")]
    groups = manifest["slices"]
    for group in groups.values():
        check_slice(group, cores, *indices)

    # Read only this batch. Other contributors can add UUID files in parallel.
    items, questions, solutions, findings = {}, {}, {}, {}
    for slot, binding in manifest["packets"].items():
        uid = str(UUID(binding["id"]))
        item = read_json(HERE / "proposals" / (uid + ".json"))
        group = groups[item["pair"]]
        require(uid == item["proposal_id"] and slot == item["slot"] and uid not in items
                and item["core_id"] == "candidate:" + uid
                and item["admission"] == "candidate_not_counted" and item["dedup_review_required"] is True
                and item["exposure"] == "public_calibration_only"
                and item["family"] == group["family"] and item["split"] == group["split"]
                and item["snapshot_id"] == graph["snapshot_id"]
                and digest(item["problem"]) == item["contract_hash"]
                and digest(group) == item["graph_slice_hash"]
                and digest(item) == binding["digest"], "proposal or binding changed: " + slot)
        ref, review, problem = item["reference"], item["review"], item["problem"]
        card_ids = {c["id"] for c in group["cards"]}
        require(len(item["semantic_steps"]) == len(ref["rubric"])
                and all(step["derivation"].strip() and step["cards"] and set(step["cards"]) <= card_ids
                        for step in item["semantic_steps"]), "unbound reasoning step")
        require(correct(item, review["question_first_choice"]) and not correct(item, ref["reject_example"]),
                "review mismatch: " + slot)
        for choice in ref["valid_choices"]:
            require(correct(item, choice) and set(choice) <= problem["choices"].keys()
                    and (problem["response_type"] != "order" or set(choice) == problem["choices"].keys()),
                    "invalid answer structure")
        items[uid] = item
        questions[slot] = problem
        solutions[slot] = dict(choice=review["question_first_choice"], reasoning=ref["solution"])
        findings[slot] = review["source_comparison"]
    require(Counter(p["pair"] for p in items.values()) == {g: 2 for g in groups}, "broken pair")
    for key, obj in (("questions", questions), ("solutions", solutions), ("findings", findings), ("slices", groups)):
        require(digest(obj) == manifest["provenance"]["reviewed_" + key], "review scope changed")
    return groups, items


def relations(group):
    """Expose only the topology. Keep instructional conclusions and verdicts private."""
    labels = {n["id"]: "n" + str(i) for i, n in enumerate(group["nodes"])}
    labels.update({card["source"]: card["id"] for card in group["cards"]})
    return {
        "scope": "Imports and ownership show navigation. A proposed transport requires all its inputs and its own mathematical justification.",
        "nodes": {labels[n["id"]]: n["id"].partition(":")[0] if ":" in n["id"] else
                  ("open obligation" if "/" in n["id"] else "research route") for n in group["nodes"]},
        "edges": [{"from": labels[e["source"]], "to": labels[e["target"]], "type": e["type"]}
                  for e in group["edges"]],
        "conceptual": [{"all": [labels[n] for n in h["tails"]], "outputs": [labels[n] for n in h["heads"]],
                        "type": "conditional transport"} for h in group["hyperedges"]],
    }


def requests(groups, items, seed):
    """Use the same card and choice permutation in all presentations of a task."""
    result = {}
    for uid, item in items.items():
        problem = item["problem"]
        group = groups[item["pair"]]
        def rank(key):
            return digest([seed, uid, key])
        options = sorted(problem["choices"], key=rank)
        labels = {str(i + 1): old for i, old in enumerate(options)}
        cards = [{"id": c["id"], "statement": c["statement"]}
                 for c in sorted(group["cards"], key=lambda c: rank(c["id"]))]
        question = problem["question"]
        if "Step R " in question:
            question = question.replace("Step R ", f"Step {options.index('R') + 1} ")
        for condition in CONDITIONS:
            prompt = {
                "instruction": "Work without tools. Return a JSON object with choice (list of string labels) and argument (mathematical justification as a string). Use each selected label once.",
                "assumptions": problem["assumptions"], "question": question,
                "response_type": problem["response_type"],
                "choices": {new: problem["choices"][old] for new, old in labels.items()},
            }
            if condition != "question":
                prompt["cards"] = cards
            if condition == "structured":
                prompt["relations"] = relations(group)
            key = digest([REVIEWED, uid, seed, condition, prompt])
            result[key] = dict(uid=uid, labels=labels, condition=condition, prompt=prompt)
    return dict(sorted(result.items()))


def export(out, reqs, items):
    out.mkdir(parents=True, exist_ok=False)
    with (out / "requests.jsonl").open("x", encoding="utf-8", newline="\n") as tasks, \
            (out / "operator.jsonl").open("x", encoding="utf-8", newline="\n") as keys:
        for key, row in reqs.items():
            item = items[row["uid"]]
            prompt = dict(id=key, prompt=row["prompt"])
            operator = dict(id=key, proposal=row["uid"], condition=row["condition"], pair=item["pair"],
                            split=item["split"], displayed_to_source=row["labels"], reference=item["reference"])
            tasks.write(json.dumps(prompt, ensure_ascii=False) + "\n")
            keys.write(json.dumps(operator, ensure_ascii=False) + "\n")


def unique_keys(pairs):
    require(len(dict(pairs)) == len(pairs), "duplicate field in response")
    return dict(pairs)


def score(reqs, items, lines):
    results = {}
    for line in lines:
        response = json.loads(line, object_pairs_hook=unique_keys)
        require(isinstance(response, dict) and set(response) == {"id", "choice", "argument"},
                "expected id, choice and argument")
        key = response["id"]
        require(isinstance(key, str) and key in reqs and key not in results, "unknown or duplicate request")
        row, choice = reqs[key], response["choice"]
        require(isinstance(response["argument"], str) and response["argument"].strip(),
                "supply a mathematical justification for manual review")
        require(isinstance(choice, list) and all(isinstance(c, str) and c in row["labels"] for c in choice)
                and len(set(choice)) == len(choice), "invalid or duplicate choice")
        results[key] = correct(items[row["uid"]], [row["labels"][c] for c in choice])

    cells = {(r["condition"], r["uid"]): results.get(k) for k, r in reqs.items()}
    pairs = sorted({i["pair"] for i in items.values()})
    counts, joint, comparisons = {}, {}, {}
    for cond in CONDITIONS:
        values = [cells[cond, u] for u in items]
        joint[cond] = {p: all(cells[cond, u] for u in items if items[u]["pair"] == p) for p in pairs}
        counts[cond] = {"assigned": len(values), "correct": values.count(True), "missing": values.count(None),
                        "both_correct": sum(joint[cond].values()), "pairs": len(pairs)}
    for left, right in zip(CONDITIONS, CONDITIONS[1:]):
        # Compare families only after all four responses have arrived.
        count = dict(win=0, loss=0, tie=0, incomplete=0)
        for pair in pairs:
            if any(cells[c, u] is None for u in items if items[u]["pair"] == pair for c in (left, right)):
                count["incomplete"] += 1
            else:
                delta = int(joint[right][pair]) - int(joint[left][pair])
                count[{-1: "loss", 0: "tie", 1: "win"}[delta]] += 1
        comparisons[right + "_vs_" + left] = count
    return dict(scope="public draft, structural choices only", mathematical_review="ungraded",
                manifest_sha256=REVIEWED, request_set_sha256=digest(sorted(reqs)), complete=len(results) == len(reqs),
                by_condition=counts, paired_family_counts=comparisons,
                outcomes={k: results.get(k) for k in reqs})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=20261228)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("validate")
    commands.add_parser("export").add_argument("directory", type=Path)
    commands.add_parser("score").add_argument("responses", type=Path)
    args = parser.parse_args()
    groups, items = load()
    reqs = requests(groups, items, args.seed)
    if args.command == "export":
        export(args.directory, reqs, items)
    if args.command == "score":
        with args.responses.open(encoding="utf-8") as lines:
            print(json.dumps(score(reqs, items, lines), indent=2))
    else:
        print(json.dumps(dict(pairs=len(groups), proposals=len(items), presentations=len(reqs),
                              seed=args.seed, new_admissions=0, manifest_sha256=REVIEWED)))


if __name__ == "__main__":
    main()
