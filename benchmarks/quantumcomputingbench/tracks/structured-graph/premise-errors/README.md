# Which labels were omitted or unnecessary?

Use this offline report with the [public graph pilot](../PILOT.md) to
separate three kinds of errors in the [composition study](../../../docs/graph-composition-study.md).
The `minimal_set` task asks for one minimal sufficient set of premises.
The seven `set` tasks ask for selections and the two `order` tasks ask for sequences. A label
discrepancy says nothing about which facts the respondent used in a proof.
The report leaves all mathematical arguments ungraded.

## Run the report

Use Python 3.11 or later with the [benchmark dependencies](../../../requirements.txt).
From the repository root, use the seed and response JSONL from the original
`pilot.py` export. The [paired review](../paired-review/README.md) journal
has a different format and assignment IDs.

```sh
G=benchmarks/quantumcomputingbench/tracks/structured-graph
python -B "$G/premise-errors/premises.py" --seed 20261228 /path/to/responses.jsonl
python -B -m unittest discover -s "$G/premise-errors" -v
```

The program regenerates the pilot requests, checks the submitted rows with
the pilot scorer and prints JSON. Preserve the checkout, seed, manifest and
request set hashes with the report. Keep all inputs and reports in the
evaluator workspace. The program makes no model calls. Its synthetic tests
measure the reporting code only.

## Interpret the counts

- For `set` and `minimal_set`, each acceptable set is a complete alternative.
  Compare the submitted labels with a set having the most labels in common.
  All alternatives for a question have the same size in this pilot, so this
  minimizes omissions and unnecessary selections simultaneously. If two sets
  tie, both counts still agree. `tied_nearest` counts such responses. The
  identities of the labels needing a change can differ.
- For `order`, an omitted label is a missing step. An order conflicts if no
  accepted sequence contains the submitted steps in their relative order.
  A short sequence can have omissions alone or both errors. Only a complete
  accepted sequence passes.
- Within each response type, `correct`, `omitted_only`, `unnecessary_only`
  (or `order_conflict_only`), `both` and `missing` sum to `assigned`.
  `omitted_labels` and `unnecessary_labels` count labels across observed
  answers, so one answer can contribute several. An empty choice list
  counts as submitted. Omit failed calls and log them separately. An absent
  row keeps its assignment and has a null difference in `by_id`. Invalid
  rows, duplicate labels or IDs, and blank justifications fail validation.
  The report also rejects escaped lone surrogates, which cannot be encoded
  as UTF-8. Use valid Unicode scalar values in every justification.
- Each condition keeps ten assignments in five families. A family with
  either member missing stays incomplete. Type-specific family counts
  overlap. For each adjacent comparison, a win means both choices became
  jointly correct in the later condition. A loss is the reverse. A tie
  preserves the joint outcome. All four responses must be present.
  `paired_family_counts` comes directly from the pilot.

These exposed, overlapping families support descriptive checks only. The
report adds no benchmark admissions and cannot establish unseen transfer.
Use independent review for proofs, repairs and counterexamples.
