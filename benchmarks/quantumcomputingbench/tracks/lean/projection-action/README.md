# Clean projection and basis action

This dev draft supplies a formal statement for the existing public
LA008 core in the [v7 coverage plan](../COURSE_V7.md). It adds no
core, changes no split and has no reference or training export.

## What the question asks

Fix a signal of dimension $s$, a system of dimension $d$, a matrix
$U$ of size $sd$ by $sd$ and a clean signal value $a$. The signal
index is the high-order index. For every output $i$ and input $j$,
compare the amplitude on the clean branch with the corresponding entry
of the projected block. For every target $T$, establish the equivalence
between pointwise equality to $T$ and the clean basis action criterion.

The [three obligations](obligations.json) state the entry identity,
the equivalence and their conjunction under the same outer binders.
Only the equivalence quantifies over the target. The entry node is a
prerequisite of the equivalence in the supplied plan. Both are direct
prerequisites of the root. The order of submissions is governed by the
selected mode.

The public question motivates this comparison with a unitary. As in the
source definitions, the statement works for arbitrary matrices over
a `NonAssocSemiring` in universe `u`. Unitarity is unnecessary for this
comparison. The signal can be nonzero. A clean signal cannot be chosen
when $s=0$. For $d=0$ the entry quantifiers are vacuous.

## Reproduce the draft

Use a trusted LF checkout with history for the graph and runtime
revisions, Python 3.11+ and the [Bench dependencies](../../../requirements.txt).
From the repository root run

~~~sh
D=benchmarks/quantumcomputingbench/tracks/lean/projection-action
python3 -B "$D/bridge.py" check
python3 -B -m unittest discover -s "$D" -v
lake build && lake build Tests
lake env python3 -B "$D/bridge.py" check --lean
~~~

The [reader](bridge.py) runs the existing public coverage checkpoint
and checks the draft against the proposal inbox and two isometry draft
records in memory. It preserves the item, contract, family, split group,
snapshot, graph source and runtime qualification. There is no reservation
or change to the accepted course. The optional Lean check elaborates the
pinned statements as propositions using trusted built imports. It accepts
no submissions and verifies no proof. The [tests](test_bridge.py) bind
the task and both exports, and exercise altered targets and metadata.

## Export a single question

~~~sh
python3 -B "$D/bridge.py" input root_only
python3 -B "$D/bridge.py" input proof_dag
~~~

Use only one output per session. Both modes show the same proposed
obligations. Closed book withholds the retrieval list. The public Lean
import already contains results covering both constituent statements.
This is an exposed representation exercise. A successful submission
alone cannot establish independent discovery or an unseen-family result.
There are no learner measurements or formal admissions in the draft.
