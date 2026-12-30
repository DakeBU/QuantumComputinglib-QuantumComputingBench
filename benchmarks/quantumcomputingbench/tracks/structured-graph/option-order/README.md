# Does changing option order change the answer?

The [omission study](../omissions/README.md) changes both the available
options and their positions. This control keeps all four options in the
[public pilot](../PILOT.md). Each question has a four-view panel in each
of the three conditions. Ten questions give 30 panels and 120 assignments.
These repeated presentations add no mathematical cores.

Each row below lists the seeded positions in their new display order.
The first reproduces the pilot. Every option occupies every position once.
Every directed pair of distinct options occurs side by side exactly once.

| View | First | Second | Third | Fourth |
| --- | --- | --- | --- | --- |
| Original | 1 | 2 | 3 | 4 |
| Second | 2 | 4 | 1 | 3 |
| Third | 4 | 3 | 2 | 1 |
| Fourth | 3 | 1 | 4 | 2 |

The step citation follows its option. The cards, relations and other text
stay fixed within a panel. Compact UTF-8 prompt lengths match exactly.
Tokenization, relative order and neighboring options can still influence
responses. Four balanced views cannot establish invariance to all 24 orders.

## Check offline

Use Python 3.11+ and the [benchmark dependencies](../../../requirements.txt)
from the repository root.

~~~sh
D=benchmarks/quantumcomputingbench/tracks/structured-graph/option-order
python -B "$D/positions.py" validate
python -B -m unittest discover -s "$D" -v
~~~

Validation checks all 720 permutations across the 30 base presentations.
For each it passes every distinct-label sequence of length zero through
four to the pilot scorer, including partial orders and the empty choice.
It checks the 46,800 results against the original allowed sets or orders
and verifies that the 120 assignments are among these presentations.
This tests scoring and display consistency. No model is queried.

## Analyze a local journal

Reuse the [paired study configuration and journal](../paired-review/README.md).
In an authorized local harness, add this directory to the Python import path
and iterate over `positions.prompts(config)` with the six-field config
dictionary. Each result is an opaque journal key and a respondent prompt.
Keep the key with the operator. Present only the compact JSON prompt in
iterator order, with a fresh session per assignment and no retries or tools.
The iterator makes no calls and writes no files. Record the commit and
configuration privately before collection. Replaying the same configuration
reproduces keys bound to the parent plan, program and displayed content.

~~~sh
python -B "$D/positions.py" report "$JOURNAL" --config "$CONFIG"
~~~

Before collection, run the report with an empty journal and record
`assignment_sha256` locally. This digest binds the set of assignment keys
independently of the responses. Check it again with the filled journal.
An empty journal alone cannot identify a run.

Keep journals private. Omitted rows are unlogged. Record invalid attempts
with status `invalid` and a null response. Malformed successful records,
duplicate or foreign keys and budget violations fail the report. CLI output
contains aggregates only. Justifications remain ungraded.

## Read the counts

Compare selected options in source coordinates. Order matters only on
ordering tasks. An invariant answer can be wrong. Changed answers can all
be correct when several alternatives are accepted. `all_correct` counts
both invariant and changed panels with four correct choices.
`same_positions_changed_source` counts complete panels whose displayed
selection stays fixed while the selected options change. It is a sensitivity
signal with no causal interpretation.

Any unavailable response leaves its panel incomplete. Panels with an invalid
attempt are a subset of the incomplete panels. Each family requires all
eight choices across both questions in one condition. A win gains a complete
family in the later condition, a loss drops one, and a tie preserves the
outcome. Missing either side's data makes the comparison incomplete. These
five public families support descriptive comparisons only.
