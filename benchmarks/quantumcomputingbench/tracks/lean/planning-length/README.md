# What does the padding reveal?

The [original length control](../planning-controls/README.md) matches
the byte count of each structured input. A reader can remove the padding
field from the neutral input, reconstruct its compact flat encoding and
measure the difference. On the public seed-zero schedule this difference
uniquely determines **two counts** for every matched core.

| Split | Matched | Both counts fixed by card count alone | Newly resolved using length | Still ambiguous |
| --- | ---: | ---: | ---: | ---: |
| Train | 17 | 1 | 16 | 0 |
| Dev | 5 | 0 | 5 | 0 |
| Public test | 6 | 2 | 4 | 0 |
| Total | 28 | 3 | 25 | 0 |

The counts are the number of nonempty prerequisite sets and the number
of direct dependencies in the evaluator's supplied proof plan. Many
graphs can have the same counts. This audit measures information in the
encoding relative to knowing only the number of cards. It cannot tell
what a reader infers from statement text or whether a model uses the cue.
There are no model responses or scores.

## Why length is informative

Fix $m$ cards and a target. Let $h$ count heads with prerequisites and
$d$ count direct dependencies. The compact UTF-8 edge field used by
the original controls adds exactly

$$
13+28h+6d \quad\text{bytes}.
$$

The outer field including its leading comma and brackets costs 11
bytes. Each nonempty object with a three-byte head costs 28 bytes
before its list contents. The target adds three bytes once.
Separators between objects add $h-1$. Each quoted card costs five
bytes and commas inside the lists add $d-h$. This calculation assumes
the original keys, no extra whitespace and labels C01 through C99.

For a connected acyclic plan in which every card reaches the target,
the feasible pairs are exactly
$$
1\le h\le m,\qquad m\le d\le hm-h(h-1)/2.
$$
Each card must be used. In a topological ordering the last $h$ positions
allow the most incoming edges. To attain the minimum, connect $m-h+1$
sources to the first head and chain the remaining heads to the target.
Add any subset of the other forward edges into those heads to attain
every intermediate value. The [audit](lengths.py) uses only $m$ and
the byte increment to enumerate candidates, then checks the result
against the actual structured condition. Ambiguities are possible.
Seven cards and 251 extra bytes allow either $(4,21)$ or $(7,7)$.

## An alternative schedule

This variant preserves the question and flat strings, all card labels,
their ordering, every prerequisite list and the order of assignments.
Both neutral and structured inputs have a final padding field. Their
common length equals the flat length plus the increment for a complete
ordered graph on the same number of cards and the cost of an empty
padding field. Periods fill the unused space. **At fixed flat content,
changing only edges cannot change the neutral prompt.**

There are 187 presentations and 53 matched length pairs across 28 cores.
One root-only task is excluded. Reversals count toward byte cost only.
Each padded arm grows by 13 to 281 bytes per presentation, or 4,425
bytes in total, giving 8,850 additional bytes across both arms.
The extra padding can change attention or tokenization. Use this as a
sensitivity analysis alongside the original schedule.

## Reproduce and score

Use a trusted LF checkout and the [Bench dependencies](../../../requirements.txt).
Run from the repository root.

~~~sh
D=benchmarks/quantumcomputingbench/tracks/lean/planning-length
python3 -B "$D/lengths.py"
python3 -B -m unittest discover -s "$D" -v
~~~

The CLI emits aggregates and digests only. The [synthetic tests](test_lengths.py)
enumerate ordered graphs through five cards, exercise an ambiguous case
and verify that changing only edges leaves the neutral text fixed.

Use the original [operator protocol](../planning-controls/README.md)
and the same seed-zero packet. Replace the two calls to the old
assignment and tally functions with the following calls after importing
`lengths` from this directory.

~~~python
slots = lengths.assign(packet, expected_digest=controls.PROJECTION)
report = lengths.tally(packet, rows, expected_digest=controls.PROJECTION)
~~~

Send only the selected prompt string unchanged. Keep the schedule,
position, assignment IDs and all other metadata with the operator.
Their digests still depend on the whole projection. The revised IDs
are disjoint from the original ones. Collect independent judgments for
each schedule. Do not pool repeated presentations as new cores.
Record provider token use separately. This experiment adds no course
admission and changes no prior result.
