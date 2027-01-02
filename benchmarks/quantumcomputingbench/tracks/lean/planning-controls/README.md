# How much does the display change a proof plan?

The public [v7 planning comparison](../planning-visibility/README.md) adds
prerequisite lists to statement cards. A longer input or a different card
order could affect the result. These are the two controls proposed in
the [composition study](../../../docs/graph-composition-study.md).

## Reproduce the schedule

Run with the [Bench dependencies](../../../requirements.txt) and the
history needed by the admitted public course. From the repository root

~~~sh
D=benchmarks/quantumcomputingbench/tracks/lean/planning-controls
python3 -B "$D/controls.py"
python3 -B -m unittest discover -s "$D" -v
~~~

The [audit](controls.py) prints aggregate counts and digests. It checks
the full seed-zero projection and the ordered assignment IDs against
recorded hashes. Each ID incorporates its arm, core, projection digest and
exact prompt. The projection covers excluded tasks too. A digest checks
consistency with a trusted copy. It cannot certify the source on its own.

| Split | Matched cores | Reversible orders | Presentations |
| --- | ---: | ---: | ---: |
| Train | 17 | 16 | 116 |
| Dev | 5 | 5 | 35 |
| Public test | 6 | 4 | 36 |
| Total | 28 | 25 | 187 |

One further train core has only a target. It offers no card contrast.
Three matched cores have just one card. Reversing that card would
duplicate an input. Each remaining core has seven presentations.

## What changes

* **Question** appears once per matched core.
* **Flat** adds the seeded list of statements.
* **Neutral** adds a final padding field of ASCII periods to flat.
* **Structured** instead appends the complete direct prerequisite sets
  supplied by the evaluator. Each set is conjunctive in that proposed plan.
  Other sound proof routes remain eligible.
* **Reverse** reverses only the card array in each of the three card
  conditions. Labels stay attached to statements. The edges retain their
  original order and content.

Neutral and structured have equal compact UTF-8 lengths within each of
53 pairs. Relative to flat, the extra field costs 47 to 201 bytes.
This matches bytes only. Token counts, attention to repeated
punctuation and perceived complexity can differ. The length itself can
suggest the amount of structure. Reverse order changes one feature of
the layout and does not exhaust all orderings. Use the
[interface audit](../interface-exposure/README.md) to consider shortcuts.

## Operator protocol

Use a trusted checkout. Keep the projected packet and all assignments
with the operator. Within the directory above, the Python API is

~~~python
import controls

packet = controls.project_course(seed=0)
slots = controls.assign(packet, expected_digest=controls.PROJECTION)
# After collecting and adjudicating responses, supply the review rows.
report = controls.tally(packet, rows, expected_digest=controls.PROJECTION)
~~~

Precommit the model, budgets, decoding settings and failure policy.
Process slots in insertion order. The schedule groups cores by split and number of conditions, then
orders them by hash within each group and rotates the first condition.
Small groups only partially balance positions. Use a fresh independent
session per slot. Send only its `prompt` string, unchanged. Keep a separate
usage log with actual input and output tokens, latency, dispatch failures
and unavailable measurements. Never retry selectively.

Use independent review and the three Boolean criteria in the
[planning rubric](../planning-visibility/README.md). Use fresh review IDs
for blinding. Keep rationales separately and return one reconciled row per
reviewed response with `id`, `target`, `derivation` and `closure`. Omit
unresolved rows. Reusing the schedule for another run requires a separate
verdict ledger. The tally cannot verify attribution to an actual response.

The tally separates splits, records criterion totals and requires all
three for a pass. A win in `structured_vs_neutral` means only structured
passed, a loss means only neutral passed and a tie means the pass flags
agree. Missing reviews make eligible pairs incomplete. Coverage separately
counts unavailable contrasts. Compare forward `_multicard` counts with
reverse counts on the same eligible cores. Inspect missingness before
comparing results. Each core contributes repeated observations and cores
can share families. These are descriptive paired counts.

The [tests](test_controls.py) use synthetic judgments. This experiment
creates no new mathematics questions, executes no submitted proofs and
reports no model scores.
