# Graph-given diagnostics — optional information condition

This is a proposal namespace for optional graph-given variants within the two
existing tracks, not a third evaluation track or scored release. Follow [Goal C](../../CONTRIBUTOR_GOALS.md#optional-goal-c--graph-given-diagnostics-within-both-tracks)
and the [shared contract](../../shared/CONTRACT.md).

Use UUID-named draft JSON packets under `proposals/`. Bind the exact question and
answer to a mathematical core or `candidate:<UUID>` and a frozen graph slice.
The proposed packet must record:

- UUID, proposed `core_id`, contract/snapshot hashes, family, split and review status;
- graph version, node IDs, source locators, typed edges and complete hyperedge tails;
- student-visible graph slice and supplied theorem statements, or closed-book policy;
- question, notation, hypotheses, answer type, reference solution structure and rationale;
- accepted alternate answers, semantic rubric, negative controls and scoring scope;
- difficulty rationale, motif, source status, license, author and independent review provenance.

Keep the status `candidate_not_counted` until maintainer admission. Do not pass
these draft packets off as existing `curriculum.py` proposal-schema records or
modify the canonical registry to accept them without review. A future validator
and scorer will bind the accepted schema; until then use reviewed draft evidence.

## Run the public comparison pilot

This draft implements the [graph-composition study](../../docs/graph-composition-study.md)
as ten non-agentic exercises with three matched presentations each. It adds
zero canonical cores. The proposal UUIDs distinguish the changed questions
and response contracts while the related source cores retain their identities.
The [manifest](manifest.json) names the frozen graph, source anchors, related
contracts, overlap risks and review evidence. Each proposal binds one slice
by hash. Candidate splits are exposure restrictions pending reconciliation.

| Pair | Question and boundary | Proposed exposure |
| --- | --- | --- |
| product | Multiply clean blocks, then characterize exactly when sharing the flag preserves the product | train |
| lift | Order the three unitary certificates, then distinguish a clean entry from a full inverse | dev |
| branch | Recover the accepted state, then test a kernel input and charge restarts | test_public |
| envelope | Choose sufficient hypotheses, then detect a phase error invisible in label probabilities | test_public |
| merge | Reindex sibling masses, then characterize equality in the marginal distance bound | test_public |

All solutions are public. Keep both members of each pair together. The two
postselection pairs share reasoning. The lift pair also overlaps training
material. Use them for diagnostic comparisons only. In particular, the pending
BE007 and PLAN008 aliases stay pending. No train corpus is exported.

Use Python 3.11 or later and the [benchmark dependencies](../../requirements.txt)
from the repository root. Choose a fresh output directory.

```sh
G=benchmarks/quantumcomputingbench/tracks/structured-graph
python "$G/pilot.py" validate
python -m unittest discover -s "$G" -v
python "$G/pilot.py" --seed 20261228 export _out/qcb-pairs
python "$G/pilot.py" --seed 20261228 score /path/to/responses.jsonl
```

Only send the `prompt` value of each row in `requests.jsonl` to the respondent.
Use a fresh session per row without tools or retrieval. Keep the manifest,
proposals and `operator.jsonl` in the evaluator workspace. The operator maps
displayed labels to source labels for reading references. Retain opaque IDs
in the harness. Attach each ID to the returned JSON and write one row per
response, as in this format example.

```json
{"id":"<request ID>","choice":["3"],"argument":"<mathematical justification>"}
```

Choose all valid labels for a set, one minimal sufficient set for a
`minimal_set`, or one complete admissible ordering for an `order`.
A response must include a justification. Grade that text separately against
both rubric criteria, allowing other correct proofs and witnesses. The
offline command checks only label sets and orders. It accepts either
reviewed minimal set for envelope1 and all valid topological orders. It
rejects unassigned IDs, repeated labels, duplicate submissions and unknown
fields. Omit failed calls and keep a separate failure log. They remain in
the assigned denominator. An empty response file is a missing-data control.

### Matched design and evidence

The question arm contains the assumptions, task and options. The flat arm
adds a shuffled set of reference cards. The structured arm keeps the exact
same cards and adds typed structural relations and full conceptual tails.
Card labels double as graph node labels. Other nodes are anonymous to keep
target declaration names out of the prompt. Graph metadata shows navigation
and possible uses. The mathematical arguments are in the reference solutions.
Each rubric criterion has one proposed reasoning step with explicit card
IDs. These steps measure neither proof-term dependencies nor graph distance.

Use the same seed, model, decoding, budget, timeout and attempt policy within
a run. The seed fixes presentation order and opaque labels across conditions.
Preassign the run before collection. Log input lengths, usage, elapsed time
and failures. The extra metadata costs context, so a gain cannot be
attributed solely to graph structure. Every unordered fixture here happens
to have a two-option solution. Do not disclose that pattern to respondents
or treat structural accuracy as evidence of mathematical understanding.

The primary diagnostic counts a pair only when both choices are correct.
For flat versus question and structured versus flat a win means the later
condition gained a complete pair. A loss is the converse. Ties include
both-correct and both-unsuccessful comparisons. A missing response makes
the comparison incomplete. Inspect the per-request outcomes as well. These
five exposed families support descriptive counts only. No provider was
called, generated Lean executed or benchmark release qualified by this pilot.

The reference writer solved the questions before seeing sources or answer
keys. A different AI reviewer compared the references and the source slices.
That reviewer also contributed the envelope example, as disclosed in the
manifest. The question-first solver subsequently checked the two full
matrices independently. Human review and maintainer admission remain open.
The pinned catalog is validated through the repository's historical
projection. Resolve line numbers against its graph source commit. Changes
to reviewed content require new review and a new manifest binding.
