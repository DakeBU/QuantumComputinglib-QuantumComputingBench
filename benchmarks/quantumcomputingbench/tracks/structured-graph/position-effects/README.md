# Which displayed positions recur across four views?

The [option-order study](../option-order/README.md) detects a fixed
displayed answer when the underlying choices change. A respondent can
also keep picking the first position while varying the second pick.
This offline report captures that pattern in the same 120 assignments.
It adds no questions, model calls or admissions.

## Run locally

Use Python 3.11+ and the [benchmark dependencies](../../../requirements.txt).
Follow the option-order protocol and its [journal format](../paired-review/README.md).
Run the parent report on an empty journal **before collection** and save
its `assignment_sha256` as `PIN` with the checkout and configuration.
Use that saved value when analyzing the run. Identical configurations
can reproduce the same keys, so keep independent runs separate.

From the repository root, with `CONFIG` and `JOURNAL` pointing to private
local files, run

~~~sh
D=benchmarks/quantumcomputingbench/tracks/structured-graph/position-effects
python -B "$D/effects.py" "$JOURNAL" --config "$CONFIG" --assignment-sha256 "$PIN"
python -B -m unittest discover -s "$D" -v
~~~

Keep the report private too. It omits prompts, individual keys and written
arguments. Small cells or differences between totals can still reveal a
response. The tests use synthetic fixtures only.

## Compare like with like

A panel contains four views of one question under one condition. Each
condition and response type has separate counts. The assigned panels
split into three groups in this order.

1. `incomplete` covers any unavailable attempt. `panels_with_invalid` is a
   subset. An absent line is unlogged.
2. `short_order` covers four successful attempts with at least one order
   shorter than four. The parent report can count these as fixed displays.
   Here they have no full rank profile.
3. `available.eligible` counts the remaining panels. Empty selections on
   set tasks count as observed. They contribute four zeroes if repeated.

Use `available` to inspect all eligible panels in one condition. Use
`matched` for comparisons across conditions. It restricts all three to the
same questions eligible everywhere, separately for each response type.
Both summaries give the number of panels and the number of views. With
zero eligible panels the matrices are null.

## Read the matrices

Columns follow displayed positions 1 through 4. For sets and minimal
sets, the single row of `counts` gives inclusions. For orders, entry
(r, j) counts how often rank r contains displayed position j. Every
row and column of the order matrix sums to the number of views.

For each row c, the `centered` entry at j is four times c[j] minus the
row sum. Divide it by four times the number of views for the difference
between that slot's frequency and the mean slot frequency. For example,
synthetic sets 12, 12, 13, 14 give counts [4, 2, 1, 1] and centered
values [8, 0, −4, −4]. The first slot occurs on every view compared
with a mean inclusion rate of one half.

The report also counts patterns **within** panels before pooling.

- `invariant_source` means the same underlying answer across all views,
  with set order ignored. Balance gives equal slot counts for each row
  because every source option visits each position once. Equal counts
  alone do not establish source invariance.
- `fixed_changed_source` counts unchanged displayed answers with a
  changed underlying answer among eligible panels.
- `partly_fixed` counts varying displayed answers that always include
  some common slot for sets, or always place a common slot at the same
  rank for orders.
- `nonuniform` counts panels with an unequal row. It can overlap the
  two fixed-position counts. Opposing panels can cancel in the pooled
  matrix while both contribute here.

These descriptive counts cannot establish causal bias, correctness or
invariance to untested permutations. Four views share one question and
the public pilot has only five families. Written arguments remain ungraded.
