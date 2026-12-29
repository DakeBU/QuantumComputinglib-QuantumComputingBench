# Four public exercises on tensor-train truncation

The proposed family follows the [truncation backlog](../3703ef46-1a1d-47ab-a991-dc9d94a0f386/BACKLOG.md).
All four questions have public answers. Keep them together as proposed
`test_public` diagnostics pending maintainer review. They add zero canonical
cores and have no training clearance or hidden-test status.

## Try the questions

From the repository root, use Python 3.11+ and the
[benchmark dependencies](../../../../requirements.txt). Choose a fresh output
directory. The export contains only opaque identifiers, assumptions,
conventions and questions. Keep the repository and this page out of
respondent sessions.

~~~sh
P=benchmarks/quantumcomputingbench/tracks/non-lean/packages/d60af08d-3483-44ab-8034-ca37120f8072
python -B "$P/check_truncation.py" --export _out/truncation-questions
python -B -m unittest discover -s "$P" -v
~~~

The following links include full solutions. Each of the two criteria is
worth one point. Grade the stated mathematical obligations, allowing
equivalent demonstrations. Difficulty estimates are provisional.

| Item | Main task | Level |
| --- | --- | --- |
| [T1](../../proposals/0079b8d3-57b6-4e1e-a62d-359fccf05ff3.json) | Derive the local losses across nested suffix projections and show why the prefix matters | D4 |
| [T2](../../proposals/323fed0a-6d71-492b-a839-59fa25e29910.json) | Determine how internal coordinates change a greedy truncation at fixed amplitudes | D3 |
| [T3](../../proposals/5191d35a-e2f4-4610-9f65-35f2bf2028ea.json) | Find the sharp perturbation threshold for zero fidelity and check actual train overlap | D4 |
| [T4](../../proposals/61be01e4-da47-440d-bda6-727ab6b2bb73.json) | Explain exponential denominator growth in one explicitly stored rational product | D4 |

See also the [experimental supplier](../../../../../../experiments/spw-truncation/README.md).
Its greedy rule is one specialization of T1. T2 varies the gauge and
the pivot objective. T3 allows arbitrary output ranks, while the
implementation computes actual mixed contractions after core rounding.
T4 concerns the exact result of one specified sweep. Other approximants
and symbolic representations can have quite different costs.

## Review and limits

The [manifest](manifest.json) binds the four contracts, author keys,
question-first reconstructions, source checks and comparisons. A separate
AI solver received the mathematical prompts only. A second AI reviewer
inspected the answers, frozen definitions and nearby public material. The
reviewer identified an ambiguity in T1. The revised question asks about
local charges that vanish on exact steps. Without that condition, the
difference of two endpoint masses alone would also yield the total.
The question-first solver updated the argument and the reviewer checked
the new text. Earlier T1 hashes record the scope change. The AI reviews
carry no human approval or proof-kernel certification.

Nine declaration spans come from graph source
`86b9e677566498da04faebcf4e5ed57f177c6bb1`. The checker locates the same
definitions and theorem statements at authoring base
`335631f0a84b7b0b259e5f6a694977592c322bcc`. Only module ownership is
inferred from graph edges. The projection, optimization, angle geometry
and arithmetic analysis require new reasoning. No Lean replay is claimed.

The published SP003 and SP004 training questions discuss exact
canonicalization. The SP117 development successor distinguishes rank
and preparation costs. C2 covers exact gauge changes. T2 overlaps the
unrestricted rank-one case of Y2, and the mixed contraction in T3
specializes C3. Do not count these shared steps as independent evidence.
The manifest binds the neighboring contracts and proposals, including
their existing splits. Global semantic reconciliation and admission are
still open.
