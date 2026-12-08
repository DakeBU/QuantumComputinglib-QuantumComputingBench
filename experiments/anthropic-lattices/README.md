# Bounded Anthropic lattice-work assimilation

This package isolates one useful mathematical mechanism from the pinned
`anthropics/formal-math/lattices` source. This directory contains the replay
driver and historical inputs; it does not define a second quantum circuit API.

## Actual compiled precision bridge

[The sole library implementation](../../QuantumBlockEncoding/LatticeRotationTree.lean)
reuses the existing `PrimitiveBasis`,
`PrimitiveCircuit`, exact UCRY compiler and `RealAmplitudePreparation`.
It proves the complete first-column squared Euclidean error bound

```math
\sum_x |\psi_\theta(x)-\psi_\varphi(x)|^2 \le n\delta^2/4.
```

The angle difference is at the **logical conditional RY input**, before exact
multiplexor decomposition. It does not bound independent rounding of the
emitted physical RY gates. The factor `1/4` is required by standard RY's
half-angle. Signed intermediate amplitudes and the zero-qubit boundary are
included; there is no equality-up-to-phase relaxation.

`rotationTree_tableAngles` identifies the new helper with the existing
`prepareCircuit`, and `normalized_target_error_sq_le` consumes its actual
first-column theorem. Thus the result has an existing table-preparation
consumer, rather than being a disconnected amplitude recurrence. The original
exponential circuit size is unchanged. No Hermite TT finite-bit root,
Gaussian tail, polynomial-time mass supplier or synthesis theorem is proved.

The first bounded replay compiles the exact adapter and consumer tests under
Lean 4.33.0, checks actual import providers and prints full signatures and
ordinary axioms. It uses the existing 4.33 contribution as an **explicit
provider context**; at that time main still had its distinct 4.29.1 context. Focused proof
status must not be confused with production admission, full repository build,
protected QA acceptance or deployment.

**Migration compatibility (1 December 2026).** The unchanged adapter and its
consumer tests also [recompiled against the proposed 4.33.0 release](../../reports/external-intake/anthropic-lattices/migration-provider-293df073/result.json)
(`293df073`, PR #86). Both the imported real-amplitude provider and freshly
produced adapter had the same compiled hashes as in focused attempt 02. The
[actual transcript](../../reports/external-intake/anthropic-lattices/migration-provider-293df073/transcript.log)
records all nine steps, theorem signatures and axiom dependencies. This is
downstream compatibility with that candidate, not a main-branch or Graph/QA
admission. No theorem, frozen seal, dependency or resource claim changed.

A preceding run compiled successfully but was **not publishable**: one Lean
dependency listing used the physical location of a shared Mathlib cache. Its
private transcript digest is `306b098dab4cd6af51048b46e354072b99212beb8f3a5b6f6492196a80b009c3`.
The replay now labels the resolved package root before exporting the log. The
linked packet is a separate execution after that change, not a restamped log.

## Reproduce

Run in a prepared checkout of this candidate pinned to 4.33.0. To use a separate
build checkout, pass `--dependency-checkout`; it must contain the same module and
test source bytes. Historical standalone-adapter receipts can instead be
reproduced with their original driver at commit `d90ef617`.
`lake` must resolve to the intended installation,
or supply `--lake` at runtime. Use a new dedicated output directory per attempt:

```sh
python experiments/anthropic-lattices/rotation-tree/replay.py --output _out/lattice-replay-01
python -m unittest discover -s experiments/anthropic-lattices -p test_intake.py
python -m unittest discover -s experiments/anthropic-lattices/rotation-tree -p test_replay.py
```

The driver binds the actual provider revision, source hashes, toolchain,
manifest, freshly checked module provider and printed axioms. Runtime filesystem
locations are replaced by symbolic labels in its public transcript. The driver
does not mutate production sources, settings, scoring, benchmark splits or
historical evidence. Failed attempts remain separate.

## Preserved failures and pending review

The initial inventory implementation used `git archive`, which wanted an
unavailable object outside the sparse scope. It failed with lazy fetching
disabled. The current implementation reads only the enumerated Git blobs and
does not silently fetch unrelated sources.

Focused attempt 01 compiled the adapter/tests successfully, but its axiom-output
parser rejected the universe-annotated spelling `Classical.choice.{u}` and
`Quot.sound.{u}`. That receipt remains **FAILED**. The parser was corrected,
with negative tests preserving rejection of unauthorized/missing/duplicate
observations; fresh attempt 02 passed. Neither failure is a mathematical
counterexample. See the immutable
[receipts](../../reports/external-intake/anthropic-lattices/).

The exact blind packet has an independent reconstruction, and a reviewer
distinct from formalizer and decoder accepted the bounded source/semantic
adaptation. This is not a whole-paper or production verdict. A nonblocking
comment clarification remains: `tableAngles` is zero-extended outside the
width; legitimate in-width zero subtrees can also have zero angles. The
reviewed source is retained byte-for-byte rather than silently re-sealed.

The first branch QA run rejected changes to frozen source/catalog inputs.
The optional curriculum placement was withdrawn; the source/atlas/Wiki
candidate still requires an explicit versioned source association, not a hash
waiver. Main adopted 4.33.0 in merge `c9f132c4` (PR #86). Ordinary
production/reader/QA gates remain separate. The canonical source,
mechanism and Wiki records link the three precision results, but label the
**costed mass supplier** an obligation. A qualified Lean module contributes
declaration ownership and imports to the generated catalog; this is not an
elaborated dependency certificate for the proposed conditional-mass transport.

The first qualified-path replay [stopped at the provider check](../../reports/external-intake/anthropic-lattices/qualified-layout-attempt01/result.json):
an isolated output directory masked the real provider under the common module
prefix. The driver now builds the real Lake targets, checks both import paths,
re-elaborates the exact source and exercises the test consumer. The
[second replay](../../reports/external-intake/anthropic-lattices/qualified-layout-attempt02/result.json)
passed, with a nonempty working-tree status recorded during LF materialization.
A [fresh third replay](../../reports/external-intake/anthropic-lattices/qualified-layout-attempt03/result.json)
found the proof-input tree clean and checked the same first-column and consumer
statements. No prior result has been rewritten. Use the original checkout for
the historical unqualified module identity.

## Attribution

**Next supplier obligation.** The [CDF layout diagnostic](cdf-prefix-layout/README.md)
tests why contiguous high-bit intervals cannot be fed directly to low-wire
prefixes, and instantiates the existing operand-renaming and gate-count
theorems. It is a checked convention test, not an implementation of fast
CDF evaluation or admission of a second production theorem.

### License

The adapted Lean proof retains Anthropic's Apache-2.0 copyright and prominently
identifies its local changes. Exact upstream legal texts are retained in
`research-wiki/external-lean-libraries/anthropic-lattices/`. Other independently
authored project material retains its applicable existing license.
