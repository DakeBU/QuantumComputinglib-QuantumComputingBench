# Single-copy measurement and tensor symmetry

These three [reviewed proposals](manifest.json) address prior withdrawals in the public test split. Each is a first question successor (question version 2, schema v1). Only the question field changes in each mathematical contract. The original ID, split, family, assumptions, conventions and ordered graph assignments survive. The proposed answers, grading criteria and step claims apply to the revised questions. No active policy, canonical count or release changes here.

| Proposal | Key question | Evidence |
| --- | --- | --- |
| [203](plan-203.json) | Can we amplify one unknown input without reflecting about that state? Completeness gives constant success on the entire prepared subspace. A flag adjusts the known amplitude for exact success. | [Six-step review](plan-203-review.json) |
| [305](plan-305.json) | Where does finite dimension enter the operator-tensor identification? The diagonal projection in a countably based tensor square has infinitely many independent slices. | [Four-step review](plan-305-review.json) |
| [309](plan-309.json) | Can two words of equal content and fixed shape have different survival outcomes? Column capacities give the one-way implication. The order of the two operators matters. | [Four-step review](plan-309-review.json) |

The author wrote the questions and solutions. A separate AI solver worked from the new prompts without the proposed answers. A third AI reviewer compared the two derivations and checked the grading criteria, original records and withdrawal findings. The manifest binds those four inputs separately. The reviews concern mathematical validity and scope. They provide no human approval, external PDF recheck or Lean proof.

The two source entries `lin-wiebe-2026-qasc` and `leditzky-2025-repth-qit` have changed scope descriptions between the recorded historical registry and the authoring base. Whole-file digests differ. The original bindings remain intact. Historical replay tests the proposed changes with the original resolver in memory. A maintainer must reconcile the source history before making a current-policy admission decision.

## Reproduce

From the repository root, run the checks and optionally export separate solver and operator streams.

```sh
P=benchmarks/quantumcomputingbench/tracks/non-lean/packages/2347f15d-ef0b-4711-b859-d77d9708be03
python -B "$P/check_repairs.py"
python -B -m unittest discover -s "$P" -q
out=$(mktemp -d)
python -B "$P/check_repairs.py" --export "$out/separated"
```

Supply only `questions.jsonl` to a solver. The opaque IDs join to `operator.jsonl` for grading. The files are public and give no hidden-holdout claim. The tests check the reflected subspace for two-outcome measurements, the action on tensor matrix units, the growing family of independent slices and both orders of the tableau calculation. They also reject altered evidence and accidental changes to contract fields.

For the historical check use the same `P` and a separate checkout. Only copy this package into it.

```sh
old=$(mktemp -d)
git worktree add --detach "$old/source" b5373332e9cdc8e1b4cfe997ccd8966d95fcaed5
mkdir -p "$old/source/$(dirname "$P")"
cp -R "$P" "$old/source/$P"
(cd "$old/source" && python -B "$P/check_repairs.py" --historical-replay)
```

The check requires the recorded commit, unchanged tracked files and exact historical source registry. All three resolver outputs must carry the reviewed contract hashes and zero additional cores.
