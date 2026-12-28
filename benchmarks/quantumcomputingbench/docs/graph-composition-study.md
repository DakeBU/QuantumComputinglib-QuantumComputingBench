# Measure premise composition in quantum computing

## Reproduce the public development check

The [proof guides](https://dakebu.github.io/QuantumComputinglib-QuantumComputingBench/quantumcomputingbench/study/proof-finder/)
use SP-005, SP-007 and BE-112. They span two public test exercises and one
development exercise. All three have public answers. The following six
practice claims and their 18 presentations have zero new benchmark admissions.
They test collection and paired analysis before a larger reviewed study.

Run from the repository root with Python 3.11 or later. Keep this directory
outside the model workspace.

```sh
python benchmarks/quantumcomputingbench/scripts/proof_study.py export _out/proof-demo
python benchmarks/quantumcomputingbench/scripts/proof_study.py score /path/to/responses.jsonl
```

Record the packet hash, checkout, exact model, decoding parameters and an
identical cap per request. With the same system instruction, send only the
value of each `prompt` from `requests.jsonl` once in a fresh session, without
tools, history or other files. Retain the ID in the harness. The operator file
contains references and labels. Keep it out of all model sessions.
Store one JSON object per response with exactly `id`, `decision`
(`supported`, `refuted` or `abstain`) and `argument` (string).
Log failed or unparseable calls separately and leave their rows missing.
Record token use, latency and failures per ID. Never retry selectively.

The score counts decisions only. Every condition has six assigned claims.
A pair succeeds only if both decisions for that core are right. Missing
responses and abstentions stay in the denominator. Inspect gained and lost
claims together. Do not compare incomplete runs as model performance.
A reviewer should independently check the derivation or explicit
counterexample against the assumptions and allow alternative proofs.
No executable code is accepted in the scoring path.

After building the three library modules locally, inspect the proof constants
and printed axiom sets with
`python benchmarks/quantumcomputingbench/scripts/proof_study.py audit-lean`.
This checks that all nine displayed declarations occur directly in the three
proof terms. The teaching order, paraphrases, counterexamples and named
transports have separate mathematical review needs. Study relationships
express a way to use the cards together. They omit the target and the guide.
The structured prompts contain extra metadata, so any gain also includes
the effect of that extra context.

The regression suite also checks the three example calculations with integer
or rational coordinates. In the LCU example the selector label is preserved
by SELECT on basis inputs, while a superposition can become entangled with
the system. The exact calculation gives probability 1/2 on selector one
after unpreparing. This is a check of a finite witness. It does not certify
the prose with Lean.

## Collect a matched API run

Use a clean checkout with full history and the credentials described in the
[public API pilot](api-evaluation.md). Set `QCB_API_BASE_URL` and
`QCB_API_KEY` in your own environment. Keep the key out of the profile.
Use a separate new export folder for every model. Save this example as
`_out/profile.json` and replace the provider and model.

```json
{
  "provider": "PROVIDER",
  "model": "EXACT_MODEL_ID",
  "adapter": "chat",
  "token_field": "max_tokens",
  "max_output_tokens": 4096,
  "reasoning_effort": null,
  "timeout_seconds": 120,
  "known_exposure": "unknown"
}
```

The following commands use the export above. The first authorizes up to one
paid call. Inspect it before authorizing the remaining 17. The last command
only reads the local journal. The native Messages adapter uses
`"adapter": "anthropic"`.

```sh
python benchmarks/quantumcomputingbench/scripts/proof_study.py collect _out/proof-demo --profile _out/profile.json --limit 1
python benchmarks/quantumcomputingbench/scripts/proof_study.py collect _out/proof-demo --profile _out/profile.json --limit 17
python benchmarks/quantumcomputingbench/scripts/proof_study.py report _out/proof-demo
```

Each request puts the fixed instruction in the system message and sends the
remaining JSON fields as one user message. Each attempt is reserved before
dispatch. A crash after reservation leaves an unknown result. Resuming
skips it. The journal binds the endpoint, profile, packet and checkout.
Treat the journal, operator references and returned text as private.
The report contains decisions in aggregate and per-request status, provider
token counts where available, and latency. Keep this public development
diagnostic separate from the API pilot leaderboard.

## Test whether a person can find a proof

Assign each participant different mathematical goals with the guide or a
flat declaration list. Counterbalance the conditions across readers. Give
both groups the same source access and time cap. Do not show the same
problem twice to one person. Ask readers to identify a usable declaration,
state the assumptions, explain how the steps fit and reject the stronger
claim. Check source links and accept alternative valid derivations.
Record uncued success first, then time to the first useful declaration,
incorrect turns, completion and timeouts. Report the number assigned in each
condition and separate novice and experienced readers. These three worked
examples can pilot the procedure. They cannot establish a general effect.

[LeanExplore Bench](https://arxiv.org/abs/2612.00494) motivates multiple
query types and acceptable declarations. [LeanSearch v2](https://arxiv.org/abs/2605.13137)
motivates evaluating useful sets of premises. Both are preprints. Here the
reader must also check where the quantum argument stops.

## Larger study protocol

This remains a proposal. The public API pilot calibrates response
collection and scoring. The matched graph study requires independently reviewed
task families, a frozen information policy, and recorded model runs.

## Scientific position

QuantumQA combines deterministic scientific checks and semantic audit for
physics QA and reinforcement learning. AxQM supplies 1,019 Lean proof tasks
from 479 Nielsen–Chuang items and retains private reference proofs. The
QAlg/QIT benchmarks evaluate 36 plus 40 formal targets and compare task-only
access with library-augmented deduction. The authors report gains under LAD and
document historical execution differences that limit attribution to library
access. These are different evaluation questions.
[QuantumQA](https://aclanthology.org/2026.acl-long.1423/) ·
[AxQM](https://arxiv.org/abs/2609.05157) ·
[QAlg/QIT](https://arxiv.org/abs/2607.21533)

The QCB study asks whether typed relationships among known quantum results help
a model carry assumptions across a composition, diagnose a failed implication,
and justify a repair. The Lean Graph locates declarations and the verified
library interfaces. The Functor Hypergraph provides curated candidate
relationships, including joint premises and failure boundaries. For each scored
relationship, document the exact premise set, the implication or transport
being assessed, the proof or counterexample, and its current evidence class.
An import, shared symbol or proposed edge alone has no entailment status.

## Matched conditions

| Condition | Model input | Comparison |
| --- | --- | --- |
| Question only | Exact problem, assumptions, conventions and response contract | Baseline |
| Flat declarations | Baseline plus a fixed list of approved declaration cards | Compare against question only to estimate the effect of supplying premises |
| Structured relations | Same declaration text and stable IDs plus reviewed relationship metadata | Compare against the flat list to estimate the effect of supplying relationships |

Freeze task, model snapshot or disclosed alias, harness, output cap, timeout,
attempt policy, and allowed tools within each matched comparison. Record the
exact token counts and result for each condition. As an additional control,
match the input length with precommitted neutral metadata and test sensitivity
to the ordering of cards. Without that control, the structured comparison
estimates the effect of supplying the relationship information with its context
overhead, not a benefit attributable solely to graph representation.
Keep conditions in fresh independent sessions. Preassign the tasks, families,
condition order and repetitions before collecting results. Preserve any
missed dispatches, errors and unknown usage records.

The current course's `root_only` and `proof_dag` are proof submission modes.
Both expose the supplied obligation graph. Use a separate data projection for
the conditions above. In the Lean-assisted study, hold the compiler
environment and allowed imports fixed so that changing consultation context
does not change what Lean can prove. Restrict other retrieval or file access
according to the declared condition and check for accessible exact-root
shortcuts. Run generated proofs only under an accepted isolated verifier.

## Candidate work packages

1. **State preparation.** Use [SP005](https://dakebu.github.io/QuantumComputinglib-QuantumComputingBench/quantumcomputingbench/cores/qcb-core-sp-005/)
   as an editorial example for the marginal norm identity and the existing
   semantic contrast. Develop separate family-audited cases distinguishing norm
   preservation from linearity, then advance to SP007's chronological transfer
   contraction and its clean-input column condition. Keep related variants in
   the same family during split allocation.
2. **Block encoding.** Use BE109 and BE112 as a development exercise. The
   coefficient/selector/system tensor lift, controlled amplitude blocks and
   system permutation all contribute to product unitarity. The statements
   about a fixed projected block or deterministic workspace cleanup have
   their own premises. Replacing the final PREPARE adjoint by a different
   unitary preserves unitarity and can change the selected block. Ask for a
   concrete distinguishable branch or cleanup witness and an exact replacement
   contract. For a one-qubit selector with PREPARE = Hadamard and identity
   intermediate gates, PREPARE followed by its adjoint gives the identity.
   Replacing the last gate by the identity gives Hadamard, also unitary. The
   clean-zero entry changes from 1 to 1/sqrt(2) and the output on clean input
   has nonzero amplitude on the dirty selector. This is a development example.
   Use LA004 and BE001 to audit ordered register projection and scale.
3. **Transfer from a block to a state.** Use the curated
   `transport:be-to-sp` proposal to generate candidate contracts only. For
   normalized input `psi`, positive scale `alpha` and an exact block
   `A / alpha`, the successful branch is `A psi / alpha` with probability
   `||A psi||² / alpha²`. A normalized conditional state needs nonzero
   `A psi`. Any efficient preparation claim requires the success and input
   access cost assumptions of its own contract. Admit only the checked claims.

SP005 and SP007 are public-test references, and BE109/BE112 are development
references. Their existing statements and solutions are exposed through the
project. Use them to calibrate the protocol without moving any core across
splits. Before admitting a new hidden cohort, audit semantic equivalence and
construction-family reuse across training, reference libraries, workbook,
other benchmarks and all evidence visible to the model. Keep new withheld
roots, counterexamples and authored solutions in owner-controlled storage.

## Acceptance and reporting

- Bind every admitted family to independent question-first review, exact
  source locations, graph snapshot, topic and split. For a paired NL and Lean
  task, use separate semantic review to check hypotheses, phase, tensor order,
  dimensions and exact conclusion. Report reviewed scope for each task.
- Include positive, wrong-goal and missing-premise controls. For repairs,
  publish success criteria for equivalent alternatives. An accepted Lean
  theorem certifies its exact checked proposition. Mathematical explanation,
  premise selection, intermediate claim validity and final completion have
  separate grades.
- Report both members of each contrast jointly, and record missed or
  unnecessary premises, valid counterexamples and semantically faithful
  repairs. Report raw counts and paired wins, losses and ties. With repeated
  runs, report uncertainty using pairs or families as the sampling units.
  Break results down by topic and relationship type only where denominators
  support interpretation. Record tokens, tool calls, end-to-end duration
  and any verifiable price metadata separately from correctness.
- Link public task-level results to the exact reviewed graph nodes and proof
  receipts. Report unknowns and the public exposure boundary. A successful
  public calibration run provides no estimate of unseen-family transfer.
- Use checked claim/repair pairs as potential supervision after verifying the
  train–test separation. Keep the original claim, exact checked formal
  statement, verifier outcome, dependency IDs and repair. A compiling tactic
  on an intermediate goal carries no automatic positive process reward.

The first deliverable is a reviewer-approved comparison packet containing
matched prompts, exact proposition/edge IDs, complete premise sets, a rubric
and reference evidence for at least one composition and one failure
boundary. Follow it with a multi-family pilot that precommits its paired
analysis. Record null or negative results alongside improvements.
