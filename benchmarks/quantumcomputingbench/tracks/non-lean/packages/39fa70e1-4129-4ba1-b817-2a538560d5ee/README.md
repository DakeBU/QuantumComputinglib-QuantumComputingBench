# Signed diagonal filters and coherent table addition

Three original closed-book proposals explore the
[diagonal filter experiment](../../../../../../experiments/spw-diagonal/README.md)
from the preceding commit. Each has two one-point criteria. Give credit
for equivalent arguments that meet the criteria. Difficulty is provisional.
The family remains public, unassigned and uncounted.

| Exercise and worked key | What the learner must determine | Level |
|---|---|---|
| [D1](../../proposals/fb9beb48-a849-45a2-a185-f71e41eb559e.json) | Two optimal measurement gaps under different phase faults and a prescribed signal convention | D3 |
| [D2](../../proposals/d0a2ea5b-19b9-4f82-9d2d-995352815c0a.json) | Parallel communication with one adder, scratch cleanup, depth and the exact modular exception to disjointness | D3 |
| [D3](../../proposals/2b299187-d9fb-4efe-9fb7-1533b801c4ea.json) | The worst possible clean amplitude error at a fixed Fourier weight and the discrepancy from checking only the signal | D4 |

## Replay and respondent isolation

Run with Python 3.11+, the [benchmark requirements](../../../../requirements.txt)
and full Git history from the repository root. Use a fresh export path.

~~~sh
P=benchmarks/quantumcomputingbench/tracks/non-lean/packages/39fa70e1-4129-4ba1-b817-2a538560d5ee
python -B "$P/check_diagonal.py" --export _out/diagonal-questions
python -B -m unittest discover -s "$P" -v
~~~

Give a respondent only the exported `questions.jsonl`. Each record has an
opaque identifier, assumptions, conventions and question. The repository
contains worked answers, so a public run cannot establish prior nonexposure.

The [manifest](manifest.json) binds the prompts, keys, question-first AI
reconstructions and a distinct AI review of mathematics, rubric, source
relationships and overlap. D1 originally used an equal-weight perfectly
distinguishable pair, too close to the envelope calibration. The revised
question fixes unequal amplitudes and requires the optimal probability gap.
The solver and reviewer rechecked that revision. The tests cover the two
phase-fault readouts, disjoint layers for irregular lane counts, overlapping
words, all shift orders through eight bits and a zero-clean counterexample.
They also reject modified packets and an export containing any extra field.

## Provenance and limitations

The [shared checker](../../reconciliation/packet_audit.py) verifies source
spans for ten declarations from graph commit
`86b9e677566498da04faebcf4e5ed57f177c6bb1` at the authoring base
`ed4afafae7542f5955d42acb8c7d41465c88412f`. The gate convention uses
`standardRzMatrix` at $-2\theta$ and `phaseMatrix` at $-\pi/2$.
`signalSystemBlockProjection` selects equal signal indices.
`modularAdd3_cleanAction` concerns a three-bit word with clean work.
The variable-width translations are specified mathematical operations.
Graph edges identify declaration ownership. The measurement optimization,
communication bounds and spectral extremum need the arguments in the keys.
No new Lean root, paper validation or empirical score is claimed.

The 11 catalog neighbors and 12 proposal neighbors are selected comparisons.
Plan 207 and 209 overlap in work records and access costs. Plan 208 remains
withheld and its amplitude-domain repair is [reserved for PR 114](../3703ef46-1a1d-47ab-a991-dc9d94a0f386/evidence/pr114-comparison.json).
Check the sign example against the graph envelope diagnostics and B2, the
projection against A3 and the branch pair, and the catalyst against P1 and
F2. Do not award new independent coverage for those ingredients. Compare the
complete obligations and owner-sealed assessment before any split decision.
The earlier [cross-batch audit](../../reconciliation/CROSS_BATCH.md) has a
fixed intake. It reports these three later UUIDs outside its review.
The package supplies no promotion or pooling authority.
