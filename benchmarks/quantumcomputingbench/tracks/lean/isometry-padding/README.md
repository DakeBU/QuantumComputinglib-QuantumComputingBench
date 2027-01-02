# Isometry dimensions and zero padding

Two draft companions address the [first two construction priorities](../next-coverage/REVIEW.md)
after [course v7](../COURSE_V7.md). These are views of existing public
questions. They add zero cores, move no families and leave the course,
inbox and website unchanged. Keep this entire folder outside learner
workspaces. It contains the development solution.

## Read the questions

| Existing core | Scope | Proposed steps | Direct edges | Provisional difficulty |
| --- | --- | ---: | ---: | --- |
| LA009, train | [Dimension without placement, then counting](train/obligations.json) | 4 | 3 | D2 |
| LA010, dev | [Active columns, boundary mass and row failure](dev/obligations.json) | 5 | 5 | D3 |

Each count includes the final conjunction as one step. LA009 has one
supporting source anchor and one target anchor. LA010 has three supporting
anchors and two targets. These catalog relations have different meanings
from the proposed proof edges. Difficulty estimates reflect the required
mathematical reasoning. No learner was evaluated.

The [contract](CONTRACT.md), [blind reading](decoded.md) and
[semantic comparison](comparison.md) distinguish what Lean checks from
what an explanation must establish. The two reviews were performed by
separate AI agents. Their scopes and input digests are recorded there.
No human approval or hidden assessment access is implied.

## Export one input

Use Python 3.11+, the [benchmark dependencies](../../../requirements.txt)
and a trusted LF checkout with history for the public graph and runtime
revisions. Run from the repository root.

~~~sh
D=benchmarks/quantumcomputingbench/tracks/lean/isometry-padding
python3 -B "$D/packet.py" check
python3 -B "$D/packet.py" input train root_only
python3 -B "$D/packet.py" input dev proof_dag
python3 -B -m unittest discover -s "$D" -v
~~~

Only the JSON from one `input` command belongs in the corresponding
learner session. Each split accepts both submission modes. Both show
the supplied obligations. Only the accepted submission granularity
changes. Closed-book means no retrieval interfaces are offered. The
fixed imports still expose library declarations to Lean.

The [packet reader](packet.py) verifies the historical course transition
and public source identities via the [coverage checkpoint](../next-coverage/checkpoint.py).
It checks the UUID drafts with 73 existing proposals in memory. A draft
is outside the canonical proposal directory until the maintainer reviews
overlaps and refreshes the checkpoint. The [train draft](train/54bb8f8f-aea8-455a-a1e6-5c86ab7ebeb4.json)
and [dev draft](dev/11a21cc1-2c02-4012-90f2-78facd133a47.json) bind the
original contract, split group, graph snapshot, item and exact formal context.

## Read and replay the references

The only solution export is `python3 -B "$D/packet.py" train-reference`.
It emits [LA009's derivation](train/derivation.md) and its
[authored module](train/Reference.lean). Keep the
[LA010 explanation](dev/derivation.md) and [dev module](dev/Reference.lean)
out of training. Public source availability precludes a blind transfer claim.

~~~sh
lake build && lake build Tests
lake env python3 -B "$D/replay.py"
~~~

Use a clean Lean 4.33.0 build without extra search paths. The task metadata
retains the qualified runtime revision `32a5cc29db08839cd2429e0d60ad3a386c4223d7`.
The replay uses the local production proof inputs at
`34fc3835d49aeb86158617495e5ae5b5054a7bab`. The [exposure audit](../interface-exposure/README.md)
documents why those aggregate source digests differ. Both target modules
match the qualified runtime contents. A source digest cannot authenticate
a previously built object file.

The [checker](replay.py) admits only pinned local reference text. It checks
literal headers, compiles each module in a separate fresh directory and
[extracts direct references](Inspect.lean) between its proofs. For these
particular proofs the extracted local edges equal the proposed edges.
The separate whole-root process turns the same argument into local facts
and imports only the original module. This checks the standalone target
without claiming a second derivation. Every positive check includes
transitive axiom inspection. Compare the results with the
[recorded replay](reference-checks.json), allowing for the Lean platform
string. Each split has negative controls for a proof of another target,
an unfinished goal and a fresh unauthorized premise. None of the control
declarations enter the positive imports.

## Interpret the evidence

* LA009 first gets an injective linear map from the Gram identity.
  Separately, it counts unused positions and derives both directions
  and the equality case. The LA006 strict-only shortcut misses the
  dimension argument. The completion anchors already assume a placement.
* LA010 uses the existing active isometry and padding sum lemmas, then
  combines them through the adjoint identity. The separate concrete
  counterexample uses the zero-output lemma. The SP009 unpadded
  isometry alone cannot establish these claims.
* Keep alternative correct plans eligible. Score the explicit counting
  explanation and the physical orientation and counterexample separately.
  These checks do not enable execution of submitted solutions or establish
  model performance.
