# Reviewing the 32 unassigned public questions

Use [review_units.py](review_units.py) to read the question, open its exact
reference and inspect what another prompt or solution gives away. Each of
the 50 selected comparisons requiring review before assignment appears
once in the work counts. The output contains solution hints. Keep it with
maintainers and out of training exports, model sessions and grading inputs.

From the repository root, with full history and the benchmark dependencies,

~~~sh
D=benchmarks/quantumcomputingbench/tracks/non-lean/reconciliation
python -B "$D/review_units.py"
python -B "$D/review_units.py" --focus 201275fe/V2
python -B "$D/review_units.py" --json --verify-reserved
python -B -m unittest discover -s "$D" -p test_review_units.py -v
~~~

The last report command also checks the five pinned PR 114 repair blobs
in the local Git database. Use it when that history is present. The default
verifies the public reservation evidence without fetching the PR and reports
`reserved_blobs_verified=false`. The local checkout used for this audit
had both sets of Git objects. Neither mode changes proposals or any registry.

## Reading a group

The seven [workbook groups](README.md) stay together. Four later families
contribute three questions each. This gives 11 review groups across 20
families. Each group's first sorted member is its lookup key. Any member
also works with `--focus`. Use the eight-character package prefix and
the slot together because several slots repeat across packages.

1. Read `questions`, including the assumptions and conventions. Follow
   `reference` to the original workbook packet or the inline proposal.
   Compare the rubric with the actual reasoning still required.
2. For every `owned` pair read `comparisons` in source-to-target order.
   Inspect `material`, `transfer` and `residual`. An arrow can expose
   one step while leaving the central argument open. Review the other
   direction independently if both are recorded.
3. Cross-check `outbound` against the other group's `owner`. Only
   the receiving group counts this comparison. Keep `context` separate.
   For example F1 has a context link and no direct assignment action,
   but belongs with its two synthesis companions.
4. Inspect the workbook evidence or `family_comparators`, as applicable.
   For workbook items review the boundary, related items, active comparisons,
   legacy keys and withheld references separately. P1 and P2 both refer
   to withdrawn Plan 208, which remains reserved under PR 114. A focused
   report includes withdrawal routes for selected members only. Follow
   a neighboring candidate's own handle to inspect its group.

### Count directions once

| Direction | Count | Which group reads the residual |
| --- | ---: | --- |
| Pending to pending within a group | 9 | Shared group |
| Pending to pending across groups | 12 | Target group |
| Split-bearing to pending | 16 | Target group |
| Pending to split-bearing | 13 | Source group |

Among the 29 directions with a split label, only 12 involve a frozen
core. Ten involve another proposal and seven a graph diagnostic.
The 27 other comparisons in the cumulative audit retain their prior
dispositions, with seven across assigned splits, 15 within a split
and five context links. A context pair may appear in two focused
reports. Use the full report for global counts.

### Where to start

`mixed_direct` flags a member with multiple assigned split labels among
its incident before-assignment comparisons in either direction. Check
these four questions first.

| Member | Split labels | Reasoning to inspect |
| --- | --- | --- |
| `99e830bd/B2` | train and public test | Compare the visible sign example with the weighted distance for all populated labels and the access needed to correct phases. |
| `39fa70e1/D1` | dev and public test | Separate the binary measurement optimum from the circuit columns and the phase fault on the original signal. |
| `201275fe/V1` | dev and public test | Inspect whether the examples of extremal states supply the sharp negativity bounds for partial observations. |
| `201275fe/V2` | dev and public test | Separate setting-dependent attenuation from joint realizability by one state and attainability of the full fidelity interval. |

`mixed_workbook` uses the older per-question active comparison lists.
Thirteen workbook questions meet that criterion. Only B2 is flagged
by both methods. The four later package manifests list 53 core records
and 31 proposal records at the family level, representing 46 distinct
cores and 23 distinct proposals. These broad lists can overlap the
directed comparisons. Never add those counts, propagate a direction
through an intermediate question or interpret an empty flag as clearance.

## Scope and handoff

The program binds the full strict [cumulative public review](../packages/201275fe-1f65-490d-8c07-370bf6ec0e13/exposure.py)
and checks the four later manifests against their graph, catalog and packet
evidence. Reconcile new public inputs before updating these pins.
An independent AI audit compared all 32 questions with the source
contracts and checked the group assignments against all 77 comparisons.
This establishes routing consistency only. Maintainers still need to assess
the residual mathematics, compare with any sealed material and decide
on allocation and admission. The 198 canonical cores are unchanged.
The report authorizes no pooling and adds no model scores.
