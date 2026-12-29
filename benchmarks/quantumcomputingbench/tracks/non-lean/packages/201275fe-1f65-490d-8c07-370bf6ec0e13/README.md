# Entanglement and noisy parity measurements

These three public exercises ask what can be inferred from local
correlations. They form one unassigned family. The final exercise uses
the zero-local-phase path in the [fidelity experiment](../../../../../../experiments/spw-verification/README.md).
All three questions are self-contained. The linked files include worked
solutions and grading criteria and belong on the operator side.

| Exercise | Main inference | Provisional difficulty |
| --- | --- | --- |
| [V1](../../proposals/f7611d47-093c-4945-bdc6-29d62445cebc.json) | Sharp negativity bounds and explicit extremizers at two prescribed correlations | D4 |
| [V2](../../proposals/8538ed46-54b8-43ca-9918-292b822bbbbd.json) | Simultaneous quantum and classical feasibility with marginal readout calibration | D3 |
| [V3](../../proposals/f729f3c8-ac68-419c-acb3-e03ceddf8384.json) | Signed local measurements, minimax variance for unbiased parity scores and a failure of causal isolation | D4 |

Each reference gives two one-point criteria. Accept equivalent derivations
that meet the same obligations. For V2 several upper witnesses work. V3
restricts the available observation to the chosen setting and its reported
parity. The transcript counterexample can use independent fresh noise. It
does not identify the full distribution of all local bits in that example.

## Check and export

Use Python 3.11+ with the [benchmark dependencies](../../../../requirements.txt)
and full Git history. From the repository root, choose a fresh output path.

~~~sh
P=benchmarks/quantumcomputingbench/tracks/non-lean/packages/201275fe-1f65-490d-8c07-370bf6ec0e13
python -B "$P/check_parity.py" --export _out/parity-questions
python -B -m unittest discover -s "$P" -v
python -B "$P/exposure.py" --require-complete
python -B "$P/exposure.py" --focus 201275fe/V3
python -B "$P/exposure.py" --json
~~~

Give respondents only the exported `questions.jsonl`. It contains opaque
identifiers, assumptions, conventions and questions. Public repository
access can reveal the keys. No private assessment or blind score is claimed.

## Source scope and handoff

The [manifest](manifest.json) binds the exact public graph at
`86b9e677566498da04faebcf4e5ed57f177c6bb1` and checks that each of the
12 cited spans survives at authoring base
`8c81c1ac3ef025bcac1771ad1dbf5eeee9f5c2a9`. The Bell state and its
normalization fix the seed vector. The X and Y block definitions use a
direct sum of the two copies of the inner basis. Here that basis has
size two. The phase matrix specializes at $\pi$ and $\pm\pi/2$.
The gate, sequence and adjoint statements supply circuit conventions.
The recorded graph edges describe ownership. The negativity, calibrated
measurement and statistical claims require the derivations in the keys.
The [research route](../../../../../../website/research/state-preparation-wiki.json)
is motivation. No new Lean result or hardware validation follows.

One AI solver reconstructed all answers from the questions alone. A
different AI reviewer compared the questions, answers, rubrics, public
neighbors and source roles. The two V2 solutions give different attaining
triples. The tests check both correlation boundaries, pure completions,
the joint probability constraints, local signs, the setting-dependent
source, the variance formula and the question export. Nine neighboring
proposals and 14 catalog identities are pinned as a bounded comparison
set. Earlier courses also covered Bell partial transpose and separability.
Preserve the historical exposure of those ingredients.

## Cumulative public comparison

[Eight directed comparisons](exposure.json) extend the
[diagonal supplement](../../reconciliation/SUPPLEMENT.md). They have a
separate AI author and reviewer. Two use a claim already visible in
the prompt and six draw on a worked solution. The Pauli twirl comparison
is context only. Seven need review before allocation, including a reverse
link from V3 to the graph sign exercise. The earlier intake stays unchanged.

The report checks all 58 public non-Lean packets and 15 Lean view proposals
plus ten graph calibrations. Of 54 candidates, 32 await allocation.
The total of 77 comparisons counts directed contacts, not independent
exercises. Use `--verify-reserved` when the recorded PR 114 commit is
present locally to check five reserved repair files. Additional inbox
UUIDs are listed separately and fail `--require-complete`. Full semantic
deduplication, sealed-assessment comparison and split decisions remain
with maintainers. This batch changes no official score, split or release.
