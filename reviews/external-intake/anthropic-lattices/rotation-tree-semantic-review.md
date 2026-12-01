# Independent bounded rotation-tree semantic/source review

Reviewer identity: `agent-task:lattices-reuse-audit`.

Verdict: **ACCEPT for the bounded experimental adapter**, with one nonblocking documentation clarification below. This is not approval of production/main integration, a whole-paper formalization, upstream replay, or a complexity result.

## Frozen inputs and independence

- Exact module: `experiments/anthropic-lattices/rotation-tree/RotationTree.lean`, SHA-256 `8d0c7fe6bd19551522169aa3b4ba0124d3f180db36df38bd5d4aa72a8181104c`.
- Formal packet: `experiments/anthropic-lattices/rotation-tree/blind-context.md`, SHA-256 `113aa72a1ae6be5a937787da27c91bc1a582a7fb03a6ae4e0c8fd5689dc83145`.
- Independent reconstruction: `lattices-20261201-blind-decoder/rotation-context-decoder.md`, identity `agent-task:rotation-context-decoder`, SHA-256 `0b69b97abb9f824f91f70c548f2fe57fa2119432b876b6bea48f4a33e2ea2ec8`.
- Raw pinned upstream: `anthropics/formal-math` commit `487d55985d80f85f6b749248c513ec43eae38336`, `lattices/proof/QL/Quantum/Built/Prepare/Grover.lean`. Raw checkout SHA-256 `ccb9b95cf3757c45ed8a983bd8da452b86d1507be22b4fbcdd7fd5807701f7a1`; exact Git-blob content SHA-256 `dfa21d8cc7736dfbe9df6acedd85ba38dfcd5fd466d8cd23f2f20617dcea8cf4`, object `6f39057d8b9a9766d530d0cc08aa64f32e19e0f4`. `SOURCE_TRANSPORT.json` independently establishes CRLF-to-LF-only byte equivalence.
- Actual ambient provider inspected: Lean 4.33.0, provider HEAD `806cbb515e179de7301992aae2820a5b7b4f20c4`, Mathlib `db584cd6d46c92f209a44c0f1c829460d327499d`. The receipt records the inspected critical file hashes. This is not the main 4.29.1 provider context.

I read the entire exact module, the packet and decoder reconstruction, the bounded raw upstream proof, and the actual 4.33 definitions of angle evaluation, primitive lists/evaluator, RY matrices, UCRY blocks/compiler, wire lift, split angles, marginals, and the existing preparation theorem. I did not consult a parent expected verdict or another source agent's proposed semantic review. Prior reuse work made me source-aware, so this is deliberately not represented as a blind decoder review.

No Lean process, build, or upstream tactic/script was run for this review. The existing focused-attempt02 result/transcript were inspected only as reported compilation/context evidence. They bind this module hash and report Lean 4.33.0 and ordinary `propext`, `Classical.choice`, `Quot.sound` axioms for the three roots. I did not independently replay that result or revalidate its complete provider closure. Source inspection found no `sorry`, `admit`, new axiom, opaque replacement, or unsafe proof in this module; that lexical observation is not a substitute for compilation.

## Mathematical reconstruction and independent check

Let `B_n = Fin n → Fin 2`, including its unique empty assignment at zero width. On the fixed all-zero input, write `v_n(θ)` for the actual emitted primitive list's first column. Chronological list evaluation multiplies later blocks on the left. Each recursion first lifts the existing lower-wire tree without changing old wire labels, then applies the exact UCRY block to the new highest wire. Its controls are all earlier wires and are distinct from the target by construction.

The existing exact compiler equality and `controlledLast_mul_lift` imply

```text
v_(n+1)(θ)(snoc(x,0)) = cos(eval(θ n x)/2) * v_n(θ)(x)
v_(n+1)(θ)(snoc(x,1)) = sin(eval(θ n x)/2) * v_n(θ)(x).
```

There is no phase correction or discarded coordinate. The module separately proves that these entries are real; taking `.re` in the private helper does not weaken the final complex-amplitude claim. The full finite sum of their squares is one by the two-branch identity `cos²+sin²=1`.

For arbitrary signed real preceding amplitudes `A,B` and angles `a,b`, the exact paired error is

```text
(cos(a)A-cos(b)B)^2 + (sin(a)A-sin(b)B)^2
  = (A-B)^2 + 2AB(1-cos(a-b)).
```

The bound uses `2AB ≤ A²+B²`, `0 ≤ 1-cos(a-b)`, and `1-cos(a-b) ≤ (a-b)²/2`. It does not require `A,B ≥ 0`. If the logical standard-RY angle difference is at most `δ`, the sine/cosine angle difference is at most `δ/2`. Summing over the complete prefix basis adds at most `δ²/4` per level because each preceding vector has squared mass one. Induction from the common empty-circuit column gives the final `n δ²/4` estimate. This checks both the source mechanism and the local factor of four without treating a trigonometric recurrence as an unproved circuit semantics assumption.

## Whole-module declaration/binder audit

| Declaration(s) in `QuantumBlockEncoding.LatticeRotationTree` | Role and finding |
| --- | --- |
| `rotationTree` | Literal recursive list constructor on the canonical primitive API. Width and the arbitrary exact angle family are carrier/input data. No oracle, state structure, ancillary carrier, or new evaluator is introduced. |
| private `column`, `entry_succ`, `column_succ`, `entry_real` | Internal providers. The emitted-list bridge is derived from actual local compiler/lift theorems. The real helper is justified by `entry_real`, rather than silently replacing a complex output by its real part. |
| private `sum_snoc`, `column_mass` | Internal finite-index decomposition and mass providers. The zero-width basis is inhabited and has cardinality one. Neither mass nor compiler correctness is passed as an extra public theorem premise. |
| private `split_error` | Signed-amplitude inequality under exactly the stated angle-nearness hypothesis. The multiplication inequality handles negative `2AB` correctly through the nonnegativity of `1-cos(a-b)` and `A²+B²`. |
| private `column_error_sq_le` | Tree induction with a uniform logical-angle hypothesis over every used level and every prefix. No reachability exception, phase quotient, or dropped branch. |
| `firstColumn_error_sq_le` | Public canonical-node result. Parameters `n,θ,φ,δ` are the theorem's dimensions/data; `near` is the source-analog angle premise. No normalization or circuit-correctness conclusion has been shifted into a public binder. No extra binder was found. |
| `tableAngles` | Literal recursive extraction of existing split angles. The equality transport only reconciles equal lengths; it does not permute wires. It is zero-extended outside the requested width and retains the existing zero-pair split convention inside the width. |
| private `rotationTree_congr` | Internal extensionality over used levels. This proves why unused levels are irrelevant rather than adding an equality premise to the public consumer. |
| `rotationTree_tableAngles` | Unconditional literal primitive-list equality for every real table, including signed and zero tables. No normalization/preparation claim is inferred from this equality alone. |
| `normalized_target_error_sq_le` | Public local consumer. Pointwise nonnegativity and positive actual squared mass are explicit inherited target/provider conditions, not a claimed premise of the upstream angle theorem. The normalization/preparation bridge is supplied by `prepareCircuit_firstColumn` inside the proof, not assumed as an extra public input. `near` is the conditional approximation premise. |

All 14 explicit declarations, including private providers, were read. The module's public payload is two constructors and three theorems; private implementation facts do not receive separate paper credit.

## Edge cases and semantic limits

- **Zero width:** `B_0` is a singleton and the output is the scalar `1`; both first columns coincide. The first error theorem is true for every real `δ` because its premise is vacuous and both sides are zero. No separate `δ ≥ 0` premise is missing. At positive width, the level-zero near condition forces `δ ≥ 0`.
- **Arbitrary signed angle-tree amplitudes:** covered by the mass and split-error proofs. No nonnegative-column assumption is hidden in the first error theorem.
- **Signed input tables:** literal list equality is unconditional. The normalized-target theorem retains its explicit nonnegativity restriction. Removing it is not justified: at zero width, sole table value `-1` would have normalized target `-1` while the empty circuit outputs `+1`, giving squared error `4` at claimed zero bound. The module does not make that false extension.
- **Zero total mass:** excluded from the normalized-target theorem. It does not define or certify a normalized zero vector. Table extraction and list equality remain well-defined.
- **Zero subtrees with positive total mass:** valid and retained. The local `splitAngle` is zero when both amplitudes vanish. Nearness still ranges over every prefix, including these branches; approximate earlier rotations may populate branches that were ideally zero.
- **Phase:** all claims are literal complex-vector statements, not ray equivalence. The half-angle sign convention is the actual matrix `[[cos,-sin],[sin,cos]]`; a logical `2π` change is not silently identified with zero error. No uncontrolled global-phase simplification is used.
- **Error locus:** the uniform bound concerns logical conditional standard-RY entries before exact UCRY half-add/half-sub decomposition. It is not a bound for independently rounded physical RY gates after decomposition. No whole-operator, arbitrary-input-column, measurement-TV, or fidelity conclusion is asserted.
- **Ancillas and ordering:** circuits inhabit precisely `PrimitiveCircuit n`; no additional wire, dirty workspace, postselection, tracing out, or residual ancilla sector is hidden. Earlier wires keep their labels. The theorem sums every output basis assignment.
- **Cost:** `n` counts logical tree levels, not compiled depth. There is no new classical table/angle supplier, finite-bit stability, T-count, or polynomial-time state-loading theorem. The table consumer retains its exponential reference circuit. The polynomial TT/Hermite route is not newly certified or improved.

## Bounded source proof coverage

Source scope is exactly [`Grover.lean:46–72`](https://github.com/anthropics/formal-math/blob/487d55985d80f85f6b749248c513ec43eae38336/lattices/proof/QL/Quantum/Built/Prepare/Grover.lean#L46) and the lower-bit actual-state bridge at [`169–176`](https://github.com/anthropics/formal-math/blob/487d55985d80f85f6b749248c513ec43eae38336/lattices/proof/QL/Quantum/Built/Prepare/Grover.lean#L169). The nearby `amps` definition, sum decomposition, and mass theorem at 28–43 were read as necessary dependency context; the review does not claim all of `Grover.lean` or a paper was covered.

| Source region | Disposition and local realization |
| --- | --- |
| 46–47, exact angle-nearness and squared-error statement | Covered by `firstColumn_error_sq_le` with explicit finite named-bit representation and standard-RY half-angle conversion. This is an adaptation, not a literal same-signature import. |
| 48–50, width induction and zero base | Covered by private `column_error_sq_le`; zero-dimensional carrier behavior is checked explicitly above. |
| 51–55, paired child amplitudes and recurrence unfolding | Covered by `entry_succ`, `column_succ`, `sum_snoc`, and the paired sum in `column_error_sq_le`. Local implementation uses the actual compiler equality, not an independent assumed recurrence. |
| 56–58, angle nearness to cosine estimate | Covered by `split_error`, with `Real.one_sub_sq_div_two_le_cos`; local caller first divides logical angle differences by two. |
| 59–66, signed cross-term identity and inequality | Covered by the exact identity and sign-safe product inequality in `split_error`. |
| 67–69, sum the child inequalities and use both unit masses | Covered by `sum_snoc`, `Finset.sum_le_sum`, and `column_mass` for both actual columns. |
| 70–72, restricted induction hypothesis and final arithmetic | Covered by restricting `near` to earlier levels and adding `δ²/4`. |
| 169–171, lower-bit controlled rotations act on the zero ket with `amps` coefficients | Covered at the mechanism/semantic level by the local `rotationTree` constructor and proved `entry_succ`/`entry_real`. Source angle depends on the lower-bit residue; local angle depends on the same prefix assignment. Source `ZMod 2` and local `Fin 2` are different carriers, so no unproved definitional equality is claimed. |
| 172–175, lower-bit dependence and product/amplitude identification | Covered by the local prefix block action and recursive first-column calculation. Replaced implementation route is explicit: the local proof uses existing exact UCRY and spectator-lift providers instead of QL's `prodRev_rotBy_mulVec`/integer-modulus machinery. |
| 176, terminator/spacing | No substantive source obligation. |

No missing substantive step was found inside these two bounded regions. The formal module does not import QL, so this review authorizes no solid Lean dependency edge from the upstream theorem; it is a reviewed source-mechanism adaptation proved in the local setting.

Explicitly outside this review: `amps_mul_sqrt`, high-bit-first halving/bisection, computed-angle staging, Gaussian/lattice preparation, source paper algorithm/complexity claims, the complete upstream dependency hierarchy, and any whole-paper root. The local normalized-table consumer is verified against the existing local preparation semantics, not advertised as a proof of those excluded source theorems.

## Decoder comparison and disposition

The packet reproduces the actual public signatures and relevant definitions. Its stated evaluator, RY convention, label-preserving lift and specialized controlled block agree with the inspected 4.33 provider. The decoder correctly reconstructs all-branches quantification, real but potentially signed generic outputs, the `δ/2` half-angle, zero-width behavior without an extra sign premise, unconditional list equality versus conditional normalized target, and the phase/error-locus/ancilla/cost exclusions. I found no material disagreement between the decoder and the actual module in the reviewed scope.

The decoder appropriately refuses to independently certify proofs/compiler internals and does not invent a general repeated-control theorem. In this specialization, `Fin.castSucc` selects pairwise distinct lower controls anyway. Its zero-target and signed-zero-width explanations are consistent with the actual definitions.

**Nonblocking documentation clarification:** the `tableAngles` comment at local lines 155–156 says “with zero only at unused levels outside the requested width.” Read literally, “only” could exclude valid zero split angles within used levels. The implementation correctly permits them, and both packet and decoder explain them. Prefer wording such as “zero-extended at unused levels outside the requested width.” This is a prose ambiguity, not a mathematical/signature repair; no source edits were made here.

Required disposition: accept only the exact bounded experimental module/consumer semantics above. Production publication, main integration, current-main Lean migration, whole upstream or paper admission, and full repository gates remain separate and unchanged. This review does not advance or certify the migration work. The independently supplied compilation evidence is contextual, not a fresh reviewer-run gate.
