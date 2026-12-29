# Adding the signed diagonal exercises to the public review

The [historical comparison](CROSS_BATCH.md) retains its original 61
comparisons. This supplement adds the [three diagonal
exercises](../packages/39fa70e1-4129-4ba1-b817-2a538560d5ee/README.md)
as of `cbce39efabf0a607c409a5a2369cdfa09f1f0475`. It keeps the same
catalog, graph snapshot, all earlier proposal identities, split decisions,
workbook groups and 15 withdrawals. For maintainers only. Keep this
report and the [comparison data](diagonal_addition.json) out of prompts
and training exports.

Run with the [benchmark dependencies](../../../requirements.txt) from the
repository root. Use the final command only with the recorded PR 114
commit already available locally. It checks all five reserved blobs.

~~~sh
A=benchmarks/quantumcomputingbench/tracks/non-lean/reconciliation
python -B "$A/supplement.py" --require-complete
python -B "$A/supplement.py" --focus 39fa70e1/D1
python -B "$A/supplement.py" --json
python -B -m unittest discover -s "$A" -v
python -B "$A/supplement.py" --require-complete --verify-reserved
~~~

Eight comparisons cover transfers from worked solutions. Two supply a
result directly. Six require a specialization. One runs from D1 back to
a graph exercise. Treat the two directions independently.

| Exercise | Information available elsewhere | What to assess separately |
| --- | --- | --- |
| D1 | Conditioning, a sign witness and a Hadamard measurement | Optimality for unequal weights and the different signal fault. D1 itself exposes a kernel example for branch2. |
| D2 | Cleanup of a retained record and propagation in disjoint pairs | Explicit schedules, resource counts and the exact modular rule for overlapping writes |
| D3 | The translation phase, inverse preparation estimate and cycle spectrum | Extremal Fourier weights, attainability and a perfect signal with residual work |

An AI author compared the public packets. A distinct AI reviewer checked
the eight records, including the correction limiting probability invariance
to the joint computational basis. The supplement verifies the review digest,
the underlying package and the parent evidence before recomputing the report.

The reviewed input includes 55 non-Lean packets, 15 Lean views and 10 public
graph diagnostics. The 51 candidates in 26 families include 29 awaiting
assignment. The four other non-Lean packets are views. There are now 69
directed comparisons. All eight additions need review before assignment.
The same seven already assigned cross-split contacts remain. No filters
are applied to remove difficult cases.

An empty `outside_review` means the three inboxes have no extra proposal
filenames. It says nothing about unexamined pairs, expert approval or
private assessments. Future additions are listed separately and fail
`--require-complete` until reviewed. The original checker continues to
flag D1–D3 outside its earlier scope. A maintainer must still adjudicate
family placement and any exposure to sealed material. There are zero new
admissions and no authorization to pool results.
