# Does showing the intermediate steps help a proof planner?

The two submission modes of the [Lean course](../COURSE_V7.md) both
show the obligation graph. This separate, offline diagnostic changes
the information available before a proof. A planner writes a prose
argument for a fixed target. The [benchmark standard](../../../BENCHMARK_STANDARD.md)
calls for scoring this comparison separately.

## What changes

| Arm | Visible information |
| --- | --- |
| Question | Question, assumptions, conventions, imports, universe parameters, root target and common instruction |
| Flat | Question arm plus the non-root statements in seeded order with anonymous labels |
| Structured | Flat arm plus one list of all direct prerequisites for each head that has any |

An edge with three prerequisites means all three are required **in the
supplied decomposition**. A valid proof can use another route. These
edges describe the evaluator's chosen obligations. They carry no claim
about implication in the full library, reference proof dependencies or
minimal necessary premises.

The [projection](visibility.py) uses the admitted public v7 course.
It preserves statement syntax, including inline decidable side conditions.
It withholds the reference implementations, interface list, original node
IDs and traversal order. Natural-language wording and the statements
themselves can still suggest relationships. Card aliases are assigned
after a deterministic permutation and are identical in the two card arms.
Changing the seed can leave some permutations unchanged.

## Reproduce the counts

Use the repository checkout and [Bench dependencies](../../../requirements.txt).
Run from the repository root.

~~~sh
D=benchmarks/quantumcomputingbench/tracks/lean/planning-visibility
python -B "$D/visibility.py" audit --seed 0
python -B -m unittest discover -s "$D" -v
~~~

The command emits aggregate counts and digests. It makes no model calls
and executes no submitted Lean. On the pinned public course, one training
task has only a root, so there is no contrast. Of 29 tasks, 28 have
three distinct projections, with 17 train, 5 dev and 6 public test.
Across these 28 tasks there are 101 cards and 66 prerequisite sets,
31 with multiple premises. These account for 125 direct dependencies.
Three matched tasks have an interface type textually identical to the
root. The flag does not decide whether a shortcut is usable. Review
imports and exact-root exposure separately before interpreting results.

## How to review a prose plan

Use one trusted in-memory packet from `visibility.project_course(seed=...)`.
Keep the entire packet and `plans.assign(packet)` with the operator.
The latter maps assignment IDs to split, family, core and arm. It binds
the entire packet, including the seed and excluded rows. These IDs are
reproducible and provide no secrecy. Use fresh, unrelated review IDs for
blinding. Only the selected arm's prompt belongs in a planning session.

Precommit one attempt per arm and core with fresh independent contexts,
a counterbalanced order, a fixed model and decoding configuration, the
same time and output limits and no external tools. Use a separate
operator log for dispatch failures, exact prompt and response tokens,
latency, missing usage records and the link between each response and
its final adjudication. Preserve split boundaries. Repeating with a new
seed is another sensitivity check on the same cores. For a comparison
without a matched-length control, the extra context is part of the
intervention. See the [study design](../../../docs/graph-composition-study.md).

Give independent reviewers the common question, the response and this
rubric. Hide arm, family and model identity where possible. A response
may reveal its arm. Obtain one reconciled verdict for each reviewed plan.
Require an explicit reason for every failed criterion.

| Boolean | Pass condition |
| --- | --- |
| `target` | The plan addresses the exact hypothesis scope, conclusion and boundary cases without extra assumptions. |
| `derivation` | It justifies its intermediate claims from the given data or applicable results, without assuming the target or treating a card as proved. |
| `closure` | It explains how the steps jointly imply every obligation of the root with consistent conventions and no missing premise. |

Alternative valid routes receive the same credit. Listing graph edges
alone does not justify a derivation. A reviewed empty or irrelevant plan
fails. An absent response or unresolved review has no verdict.

The [tally](plans.py) takes `plans.tally(packet, rows)` where each row
is a dictionary containing exactly the assigned `id` and the three
booleans above. Keep the human rationale separately. The tally cannot
verify reviewer independence, the correctness of human judgments or
their link to original responses. It rejects duplicate or unassigned
verdicts. It retains the full matched denominator per split and arm,
including missing verdicts. A plan passes only if all three judgments
are true. A paired win means the later arm passed and the earlier failed.
A loss reverses this, a tie preserves the outcome and a missing verdict
on either side makes the pair incomplete.

The unit is the core. Counts of distinct families flag dependence
between cores. Do not pool the splits or treat the 84 presentations
as independent questions. Synthetic judgments test counting only.
No new core, Lean proof verdict or measured model ability follows.
