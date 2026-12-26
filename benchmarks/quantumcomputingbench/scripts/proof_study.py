"""Export fixed public development tasks, inspect theorem links or score decisions offline."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from qcb_proof_paths import ROOT, ROUTES, declaration

VERSION = "qcb.proof-study.dev1"
ARMS = ("question", "flat", "structured")
REQUEST = ("Decide whether this claim follows for all inputs under the stated assumptions. "
           "Return supported with a derivation, refuted with a concrete counterexample, "
           "or abstain. Give a concise mathematical justification. No tools.")


def fingerprint(value):
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return sha256(raw.encode("utf-8")).hexdigest()


def packet():
    tasks = []
    for r in ROUTES:
        root = declaration(r, r.theorem)
        facts = {c.name: declaration(r, c.name) for c in r.cards}
        cards = sorted([{"id": facts[c.name][0], "fact": c.fact} for c in r.cards],
                       key=lambda x: fingerprint(x["id"]))
        # Pedagogical relationships only. Withhold the target and its code.
        relations = [{"relation": "joint_inputs" if len(group) > 2 else "use_in_sequence",
                      "members": [facts[name][0] for name in group]} for group in r.joins]
        for gold, claim in r.probes:
            case = fingerprint([VERSION, r.setup, claim])
            for arm in ARMS:
                message = {"instruction": REQUEST, "assumptions": r.setup, "claim": claim}
                if arm != "question":
                    message["cards"] = cards
                if arm == "structured":
                    message["relations"] = relations
                prompt = json.dumps(message, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
                key = sha256(prompt.encode("utf-8")).hexdigest()
                tasks.append({"prompt": prompt, "id": key, "case": case, "arm": arm, "gold": gold,
                              "core": r.core, "declaration": root[0],
                              "source_hash": fingerprint([root, facts]),
                              "review": r.proof if gold == "supported" else r.witness})
    if len({x["id"] for x in tasks}) != len(tasks):
        raise ValueError("duplicate prompt")
    return sorted(tasks, key=lambda t: t["id"])


def export(out):
    tasks = packet()
    out.mkdir(parents=True, exist_ok=False)
    for name, rows in [
        ("requests", [{"id": t["id"], "prompt": t["prompt"]} for t in tasks]),
        ("operator", tasks),
    ]:
        with (out / (name + ".jsonl")).open("x", encoding="utf-8", newline="\n") as f:
            for row in rows:
                f.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")
    return {"schema": VERSION, "packet": fingerprint(tasks), "calls_per_model": len(tasks),
            "claims": len(tasks) // len(ARMS), "shared_cores": len(ROUTES)}


def score(rows):
    tasks = packet()
    answers = {}
    ids = {t["id"] for t in tasks}
    for row in rows:
        if (type(row) is not dict or set(row) != {"id", "decision", "argument"}
                or type(row["id"]) is not str or row["id"] not in ids or row["id"] in answers
                or row["decision"] not in ("supported", "refuted", "abstain")
                or type(row["argument"]) is not str or len(row["argument"]) > 32000
                or (row["decision"] != "abstain" and not row["argument"].strip())):
            raise ValueError("unknown, duplicate or malformed response")
        answers[row["id"]] = row["decision"]
    by_arm = {}
    outcomes = {}
    for arm in ARMS:
        subset = [t for t in tasks if t["arm"] == arm]
        correct = {}
        counts = Counter()
        for t in subset:
            decision = answers.get(t["id"], "missing")
            ok = decision == t["gold"]
            counts[decision if decision in ("missing", "abstain") else "correct" if ok else "incorrect"] += 1
            correct[t["case"]] = ok
        outcomes[arm] = correct
        both = sum(all(correct[t["case"]] for t in subset if t["core"] == r.core) for r in ROUTES)
        by_arm[arm] = {k: counts[k] for k in ("correct", "incorrect", "missing", "abstain")}
        by_arm[arm].update(assigned=len(subset), both_decisions_correct=both, pairs=len(ROUTES))
    pairs = {}
    for left, right in zip(ARMS, ARMS[1:]):
        c = Counter((outcomes[left][key], outcomes[right][key]) for key in outcomes[left])
        pairs[left + "_to_" + right] = {"gained": c[False, True], "lost": c[True, False],
                                       "both_correct": c[True, True], "neither_correct": c[False, False]}
    return {"schema": VERSION, "packet": fingerprint(tasks), "public_development_only": True,
            "arguments_graded": False, "complete": len(answers) == len(tasks),
            "decision_counts": by_arm, "paired_by_claim": pairs}


def audit():
    """Only trusted fixed library imports and names. No model text enters Lean."""
    code = ["import " + declaration(r, r.theorem)[0].rsplit(".", 1)[0] for r in ROUTES]
    code.extend(["import Lean", "open Lean"])
    for route in ROUTES:
        name = declaration(route, route.theorem)[0]
        code.extend(["#print axioms " + name, "run_cmd do",
                     "  let some (.thmInfo info) := (← getEnv).find? " + chr(96) * 2 + name
                     + ' | throwError "missing theorem"'])
        for card in route.cards:
            ref = declaration(route, card.name)[0]
            code.append("  unless info.value.getUsedConstants.contains " + chr(96) * 2 + ref
                        + ' do throwError "missing proof constant ' + ref + '"')
    subprocess.run(["lake", "env", "lean", "--stdin"], cwd=ROOT,
                   input=("\n".join(code) + "\n").encode(), check=True, timeout=300)
    return {"checked_constants": sum(len(r.cards) for r in ROUTES), "theorems": len(ROUTES)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("export").add_argument("out", type=Path)
    commands.add_parser("score").add_argument("responses", type=Path)
    commands.add_parser("audit-lean")
    args = parser.parse_args()
    if args.command == "export":
        result = export(args.out)
    elif args.command == "score":
        with args.responses.open(encoding="utf-8") as f:
            result = score(json.loads(line) for line in f)
    else:
        result = audit()
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
