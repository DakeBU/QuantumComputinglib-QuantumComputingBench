# Lattices canonical-node and reuse audit

Status: read-only independent reuse review, 2026-12-01. No Lean build, upstream tactic/script execution, source edit, ledger edit, or Git mutation was performed. Candidate signatures below are proposals, not elaborated or compiled declarations. This review does not evaluate the primary papers' mathematical claims.

## Scope and pins

- Upstream: `anthropics/formal-math` commit `487d55985d80f85f6b749248c513ec43eae38336`, subtree `lattices/`, Lean 4.34.1, Mathlib `d13f23b723b8a846827a245b89c10fc7d3f11612`.
- Main baseline: `DakeBU/Quantum-Computing-Block-Encoding` commit `b5373332e9cdc8e1b4cfe997ccd8966d95fcaed5`, Lean 4.29.1, Mathlib `5e932f97dd25535344f80f9dd8da3aab83df0fe6`.
- Existing contribution checkout: HEAD `806cbb515e179de7301992aae2820a5b7b4f20c4`, Lean 4.33.0, Mathlib `db584cd6d46c92f209a44c0f1c829460d327499d`. Checkout is not treated as generally clean. Targeted read-only status showed no modifications to the six production preparation/perturbation modules inspected here; the checkout was not edited.
- Read the main `AGENTS.md`, `HARNESS.md`, all three publication/proof-digestion/evidence-memory protocols, substantive-worker, source-dependency-audit, and hierarchical-proof-DAG instructions. Relevant process-memory discipline: `QBE-PM-LOW-TOKEN-CONTROL-PLANE`, `QBE-PM-VERIFIER-SEMANTIC-LEVEL`.

## Search actually performed

Searched both production `QuantumBlockEncoding/` trees and both `experiments/` trees for tree/UCRY, angle/error, perturbation, and first-column error interfaces. Cross-checked `web/library/declarations.json`, `research-wiki/block-encoding-library/compiled-lean-leaf-index.json`, and `website/research/atlas.json`. These indexes are retrieval evidence, not current-commit compilation evidence.

Searched the installed Mathlib 4.33 source for quantum/state/measurement surfaces, PMF constructors, trigonometric error inequalities, and tree-amplitude names. Read upstream `CryptoDefs/Probability.lean`, `PaperDefs/Common/Probability.lean`, `proof/Crypto/Quantum/Ket.lean`, `proof/Crypto/Quantum/Products.lean`, `proof/QL/Ket/{State,Measure,Distance,Method}/` modules, `proof/QL/Quantum/Registers/Binary.lean`, `proof/QL/Quantum/Built/Prepare/{Angle,Grover}.lean`, circuit typed basics, and the actual use in `proof/QL/P02/Q/Prep/Amp.lean`.

Consulted the attributed Lean-QuantumInfo, lean-quantum, quantum-computing-lean cards and Quantum Lean Leaf Atlas. Those records do not identify a compatible compiled tree-error theorem. Consulted ATLAS's pinned manifest and curated relevance review; its documented Bessel/spectral/convolution candidates are not this interface. The expected ignored ATLAS theorem-cache directory was absent in both checkouts, so no claim of an exhaustive external ATLAS corpus search is made. No index-generating command was run.

No existing `RotationTree`, `rotationTree`, `sum_amps_sub_sq_le`, or compiled tree-depth first-column perturbation theorem was found in these searched local surfaces. This is a bounded negative search result, not a universal absence claim.

## Canonical hosts and rejected duplicates

| Proposed intake surface | Existing compatible node | Decision |
| --- | --- | --- |
| A new finite pure-state carrier | `QuantumBlockEncoding.PrimitiveBasis n := Fin n → Fin 2`, finite functions to `ℂ`; Mathlib `EuclideanSpace` / `WithLp.toLp 2` | Do not introduce another state structure. `StatePreparationTarget` is a certificate container, not an independent physical-state normalization theorem. |
| QL low-bit-first preparation semantics | `QuantumBlockEncoding.RealAmplitudePreparation.prepareCircuit`, `controlledLast_mul_lift`, `prepareCircuit_firstColumn` in `QuantumBlockEncoding/RealAmplitudePreparation.lean` | Reuse the existing list evaluator and recursion. Do not import QL's circuit/register/staging hierarchy. |
| A second controlled-RY definition/compiler | `QuantumBlockEncoding.controlledRyBlockMatrix`, `compileUniformlyControlledRy`, `compileUniformlyControlledRy_eval_controlledRyBlockMatrix` in `QuantumBlockEncoding/UniformlyControlledRy.lean` | Direct reuse. These already connect emitted RY/CX lists to the independent block-diagonal specification. |
| QL normalization `QL.sum_amps_sq` | `QuantumBlockEncoding.RealAmplitudePreparation.normalized_sum_sq`, `normalized_sum_sq_LE`; circuit unitarity | Do not add a wrapper-only second normalization API. A normalization fact needed inside the new proof is an internal dependency. |
| QL reconstruction `QL.amps_mul_sqrt` | `QuantumBlockEncoding.RealAmplitudePreparation.splitAngle_firstColumn`, `prepareCircuit_firstColumn`, `prepareMatrixLE_firstColumn` | Existing local source-specific reconstruction already has actual compiler semantics. No disconnected replacement `amps` function. |
| QL one-rotation error `QL.ByBits.norm_rotBy_sub_le` | `QuantumBlockEncoding.PrimitiveRyPerturbation.liftedRy_distance`, `liftedRy_distance_le`, `eval_ry_distance_le` in `QuantumBlockEncoding/PrimitiveRyPerturbation.lean` | Duplicate functionality after half-angle adaptation. Local exact distance is `2 * |sin ((a-b)/4)|`; local upper bound is `|a-b|/2`. |
| QL generic sequential operator-error accumulation | `QuantumBlockEncoding.PrimitiveCircuitPerturbation.Aligned`, `aligned_eval_distance_le`, `aligned_eval_clm_distance_le` in `QuantumBlockEncoding/PrimitiveCircuitPerturbation.lean` | Duplicate for this objective. Existing bound is `exact.length * δ / 2` with positional preservation of physical gates and labels. |
| Another finite distribution structure | Mathlib `PMF`, `PMF.ofFintype`, `PMF.ofFintype_apply`; upstream itself uses PMF outside trusted rational machine definitions | Reject blanket transplantation of `Crypto.Distribution`. Its masses are rational; this is not all finite real/ENNReal PMFs. |
| Another measurement-completeness substrate | Existing 4.33 experiments: `QuantumBlockEncoding.MeasurementProbability.sum_norm_sq_eq`, `outcome_probability_mem_Icc`; `QuantumBlockEncoding.MeasurementCoherent.branchIsometry`, `sum_inner_eq` | Do not duplicate with QL measurement/state structures. These experiments already use Mathlib Hilbert spaces and rectangular CLMs. They are not asserted to be main production or a density/trace/circuit implementation. |

The exact preparation host and UCRY API names above exist in both baseline and 4.33 production sources. Their file hashes differ; this audit does not claim binary/source equality across toolchains. For example main has additional basis simp lemmas that are absent from the 4.33 host.

## One recommended first adapter

Recommend the mathematical mechanism behind [`QL.sum_amps_sub_sq_le`](https://github.com/anthropics/formal-math/blob/487d55985d80f85f6b749248c513ec43eae38336/lattices/proof/QL/Quantum/Built/Prepare/Grover.lean#L46), but prove it on actual local primitive-circuit first columns under Lean 4.33.

Upstream's exact source-level signature is:

```lean
theorem QL.sum_amps_sub_sq_le
    {θ θ' : ℕ → ℕ → ℝ} {ε : ℝ} {l : ℕ}
    (h : ∀ b < l, ∀ r < 2 ^ b, |θ b r - θ' b r| ≤ ε) :
    ∑ r ∈ Finset.range (2 ^ l), (QL.amps θ l r - QL.amps θ' l r) ^ 2
      ≤ l * ε ^ 2
```

Its recurrence splits the new highest output bit while its angle depends on the already prepared lower bits. That matches the local `RealAmplitudePreparation` recursion, not the reverse/high-bit-first halving circuit also present in the upstream file. An actual upstream consumer is the private `QL.P02.Prep.l2Le_angles` at `proof/QL/P02/Q/Prep/Amp.lean:157`, which uses it at line 161. This confirms the theorem is not merely an unused normalization leaf; no P02 claim is thereby admitted locally.

Bounded local implementation shape: one experimental, list-valued helper parameterizes the existing recursion by `angles : (b : ℕ) → PrimitiveBasis b → ExactAngle`:

```lean
-- Proposed internal compiler specialization; not a new state or circuit semantics API.
angleTreeCircuit angles 0 = []
angleTreeCircuit angles (n + 1) =
  (angleTreeCircuit angles n).map RealAmplitudePreparation.liftGate ++
    compileUniformlyControlledRy n Fin.castSucc (Fin.last n)
      Fin.castSucc_ne_last (angles n)
```

Proposed nontrivial theorem signature (name/helper placement provisional, not checked):

```lean
theorem angleTree_firstColumn_sq_error_le
    (n : ℕ)
    (angles approximate : (b : ℕ) → PrimitiveBasis b → ExactAngle)
    (δ : ℝ) (hδ : 0 ≤ δ)
    (h : ∀ b, b < n → ∀ x,
      |(angles b x).eval - (approximate b x).eval| ≤ δ) :
    (∑ x : PrimitiveBasis n,
      ‖evalPrimitiveCircuit (angleTreeCircuit approximate n) x (fun _ => 0) -
        evalPrimitiveCircuit (angleTreeCircuit angles n) x (fun _ => 0)‖ ^ 2)
      ≤ (n : ℝ) * δ ^ 2 / 4
```

The `1/4` is essential: `QL.amps` uses `cos θ`/`sin θ`; `QuantumBlockEncoding.standardRyMatrix α` uses `cos (α/2)`/`sin (α/2)`. Thus the norm error is at most `sqrt n * δ / 2`. This is a state/first-column bound, not an operator-distance theorem. No phase quotient is taken.

**Error location is part of the contract:** `δ` bounds each logical, conditional standard-RY block angle supplied **before exact UCRY decomposition**. It does not bound arbitrary independently rounded physical RY instructions after decomposition. For the latter, continue using `PrimitiveCircuitPerturbation.Aligned` and its existing gate-list bound. The exact compiler has half-sum/half-difference transforms; do not conflate the two rounding loci.

Required actual dependencies:

- `QuantumBlockEncoding.RealAmplitudePreparation.lastBasisEquiv`, `liftGate`, `eval_liftCircuit`, `controlledLast_mul_lift`.
- `QuantumBlockEncoding.compileUniformlyControlledRy_eval_controlledRyBlockMatrix`, `standardRyMatrix`, `evalPrimitiveCircuit_append`, `evalPrimitiveCircuit_unitary`.
- Mathlib `Real.one_sub_sq_div_two_le_cos` from `Mathlib.Analysis.SpecialFunctions.Trigonometric.Bounds` (confirmed in Mathlib 4.33 at line 123), elementary trig identities, finite sums, `two_mul_le_add_sq`, and the existing basis sum equivalence.
- If exposing the norm corollary, use the canonical `WithLp.toLp 2` / Euclidean norm rather than the default function norm.

The novelty of this adapter is the first-column tree-depth estimate plus its exact compiler bridge. Merely renaming `QL.amps`, restating its normalization, or wrapping the existing telescoping gate bound would not meet the criterion.

## Real consumers and boundaries

1. Primary existing consumer: `QuantumBlockEncoding.HermiteStatePreparation.hermiteCircuit`, `hermite_firstColumn`, and `hermite_stateAction` in `QuantumBlockEncoding/HermiteStatePreparation.lean`. This is the explicit **exponential reference tree**, with `2^n-1` RY gates, and is suitable for a first logical-angle rounding consumer. The consumer bridge must identify its recursively generated split-angle tables with the new helper; do not assume this identification as a theorem premise.
2. `QuantumBlockEncoding.CubicDiagonalOracle.cubicN2PrimitiveCircuit` and finite Möttönen/Li–Luo examples already use the UCRY compiler, but an operator-level controlled-block perturbation estimate is a different theorem. They are potential later consumers, not discharged uses of the proposed first-column theorem.
3. `QuantumBlockEncoding.ConstructiveHermitePreparation.prepare` is the polynomial TT/isometry route, not the same binary amplitude tree. The new estimate does not improve its polynomial resource theorem. Its current conditional error theorem remains `QuantumBlockEncoding.PrimitiveCircuitPerturbation.prepare_conditional_distance_le`.

Angle-table computation, stable finite-bit arcsin/arccos evaluation, a proved approximation supplier, physical postdecomposition synthesis, and resource accounting remain open. No general polynomial-time arbitrary data-loading conclusion follows.

## Representation, toolchain, import, and attribution risks

- Upstream `QL.Bits g` is ZMod-2-valued; the local primitive basis is Fin-2-valued. `QL.Bits.equivFin` and `QuantumBlockEncoding.primitiveBasisLEEquiv` encode little-endian values but are not definitionally identical. A literal QL import needs a carrier/bit-order bridge; the recommended local proof avoids importing that hierarchy.
- `Crypto.Quantum.nsq`/`knorm` are explicit sum-of-squares/square-root quantities. `QuantumBlockEncoding.RealAmplitudePreparation.normSq` is the real-amplitude specialization. Prefer Mathlib Euclidean norm when crossing to Hilbert-space consumers; the default Pi norm is not L2.
- Upstream `Crypto.prodRev` is reverse list product, first index executed first. Local `evalPrimitiveCircuit (g :: rest) = evalPrimitiveCircuit rest * evalPrimitiveGate g` has the compatible chronological direction. No gate reordering is justified by name similarity.
- Upstream `QL.Ket.born` assigns an arbitrary pure fallback when its input is not normalized; upstream `PMF.weighted` similarly defaults on zero/infinite total mass. Do not transplant these totalizations as literal physical definitions without a sealed valid-input contract.
- Upstream 4.34.1 is not import-compatible evidence for 4.33.0 or main 4.29.1. In particular upstream imports `Mathlib.Basic.Real.Basic` and `Mathlib.Basic.Complex.BigOperators`; neither path exists in the inspected Mathlib 4.33 checkout. The useful trig bound already exists under its 4.33 path, so a bounded independently checked adaptation is preferable to dragging the full QL dependency closure into the project.
- Upstream Lean headers and `lattices/LICENSE`/`NOTICE` identify Apache-2.0 and Anthropic copyright; local project is MIT. An adapted source fragment must preserve the appropriate upstream copyright/license/notice treatment and must not be relabelled as wholly MIT-origin. No source was copied into production during this audit.
- ATLAS v1 metadata records CC BY-NC 4.0 plus the upstream no-training rider and Lean 4.29.0. It is separately licensed retrieval memory, not an admitted proof or a shortcut around local/Mathlib reuse. The duckki reference card records no top-level license at the inspected revision; do not copy it.

## Compact handoff

Objective/frontier: canonical reuse decision for one Lean 4.33 tree-robustness adapter.

Delta: rejected duplicate state/circuit/probability/normalization/generic-perturbation intake; identified the stronger depth-based first-column bound and the exact local compiler host, half-angle conversion, error locus, and first real consumer.

Failure class: `NONE` for the audit. Literal upstream imports are `API_BLOCKED`/toolchain-bound; that is not negative mathematics. No proof-bearing frontier advanced, no publication/purification status changed.

Salvage: the two-branch trig estimate and tree induction are useful; QL foundational APIs and source paper complexity claims are outside this first adapter.

Direction fingerprint: local/Mathlib/canonical-reuse audit, independent of primary source theorem evaluation and independent of the parent's proof implementation. No subagents were spawned.

Risk/confidence: high confidence in the located names and factor-of-four/error-locus boundary; moderate confidence in absence of a duplicate over the searched local surfaces; no current-run compile or axiom-cleanliness claim. Public admission still needs actual focused/full gates and independent source/statement review. This audit is not a source-blind decoder review and should not be presented as one.

Files changed: only this owned note and `SOURCE_HASHES.json`. Source hashes are SHA-256 of read bytes; no generated ledger or production module was altered.
