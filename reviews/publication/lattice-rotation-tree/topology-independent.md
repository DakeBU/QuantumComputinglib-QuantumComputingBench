# Independent topology audit — two Grover.lean regions

Auditor: Codex, delegated agent `/root/lattice_topology_dec8`, 2026-12-08, Asia/Shanghai. This is an AI source analyst, not a human attestation or an independent proof assistant. This section (including its terminal newline) was written and hashed before opening the source-first review. Source-only packet, pinned Git tree and relevant upstream helpers were the mathematical inputs for this phase; no local theorem, lesson, decoder, historic verdict or final reviewer input.

Source binding: `anthropics/formal-math` commit `487d55985d80f85f6b749248c513ec43eae38336`, `lattices/proof/QL/Quantum/Built/Prepare/Grover.lean`. Resolved commit:path to Git blob `6f39057d8b9a9766d530d0cc08aa64f32e19e0f4`; hashed actual raw blob bytes (21,532 bytes, SHA-256 `dfa21d8cc7736dfbe9df6acedd85ba38dfcd5fd466d8cd23f2f20617dcea8cf4`). Raw inclusive line slices, with original terminators: 46–72 `034d791093251e33247d9aff04868e7ee096419ed42573e0873adfe2d2cc1d52`; 169–176 `85eb2f6b07de45cb7bc29e35cc975c2d26897889681583928fb3d25b16784d61` (176 blank).

## Independent inventory (before comparison)

The two roots are sibling results, not one implying the other. Both depend on the same low-bit-first amplitude definition (28–30): at depth 0 all entries are 1; at depth b+1 the low child at r uses cos(θ b r) times its parent; the high child at 2^b+r uses sin(θ b r) times that same parent (r < 2^b). The definition on arbitrary natural arguments uses subtraction in its else branch. Only valid residues enter the estimates. Alternative child labels/parities select a formula; a proof of the full estimate must account for BOTH children, not pick one proof branch.

| Lines | Root 1: finite squared-error sum |
|---|---|
| 46–47 | θ, θ′: ℕ → ℕ → ℝ; ε:ℝ, l:ℕ. Uniform absolute angle difference ≤ ε only for b<l and r<2^b. Conclusion: Σ over r<2^l of the squared real amplitude difference ≤ (l:ℝ) ε². No separate ε≥0 assumption (at l=0 premise is empty); not an unsquared norm bound. |
| 48–50 | Induction on l, base by the common unit amplitude, successor b with restricted-depth IH needed. |
| 51–55 | Pair both children r and 2^b+r. With parents A,B and their angles u,v, child squared errors sum to (A cos u−B cos v)²+(A sin u−B sin v)²; expand precisely these two branches using r<2^b and subtraction cancellation. |
| 56–58 | Apply h at depth b and r, bound (u−v)² ≤ ε²; cosine lower bound 1−(u−v)²/2 ≤ cos(u−v) gives 1−cos(u−v) ≤ ε²/2. |
| 59–66 | The child sum equals (A−B)²+2AB(1−cos(u−v)), by cosine subtraction and the two unit circle identities. Bound by (A−B)²+(A²+B²)ε²/2 using 2AB≤A²+B², 0≤1−cos(u−v), and 0≤A²+B²; rearrange. No positivity of A,B or AB. |
| 67–69 | sum_succ (32–34) splits the doubled range into the two offsets; sum pairwise bound and distribute. sum_amps_sq (36–43) for each angle tree gives 1+1; derived by induction, range split, trig normalization. Thus exactly one additive ε² per level. |
| 70–72 | Instantiate IH with h restricted from c<b+1 to c<b; convert the successor cast and add b ε²+ε². |

| Lines | Root 2: exact action on the zero ket |
|---|---|
| 169–171 | For each width g and any real θ, gate b uses control x with target bit b zero, angle θ b (val(x) mod 2^b), and the one-qubit rotBy; ctl and submatrix(split b)(split b) reindex to the full register. prodRev acts on ket 0, applying qubits in increasing order. Output at each x: real amps θ g x.val embedded into ℂ. State identity only, not matrix identity or approximate synthesis. |
| 172–174 | Apply prodRev_rotBy_mulVec (98–112) with identity permutation, specialized lower-residue angle. Its dependence premise (j≤i) is proved: updating bit i to zero leaves every digit k<j unchanged, hence the residue modulo 2^j by Bits.val_mod_congr and Function.update_of_ne. Includes j=i. |
| 173,175–176 | Pointwise second equality: x.val<2^g removes modulus at total width (the proof rewrites the other direction to use amps_mod); amps_mod (88–95) expresses amps at r mod 2^g as the product over b<g selecting cosine/sine by floor(r/2^b) mod 2 and parent residue r mod 2^b. Finset.prod_range reconciles range and Fin indexing. 176 has no mathematical content. Both the dependence and pointwise obligations are necessary. |

The helper at 98–112 uses the general ordered-coordinate product on ket 0, single-coordinate action under ket support and independent prior factors, first column of rotBy, case split on the ZMod 2 bit, real product cast into ℂ. amps_mod itself uses depth induction, finite product extension, modulo-power successor, and the binary digit alternatives. Sources checked in the same Git tree: QL/Ket/Method/Prepare.lean (split, ctl_split_mulVec, prodRev_mulVec_ket), QL/Ket/Operator/Control.lean (ctl_mulVec), Crypto/Quantum/Products.lean (prodRev), QL/Quantum/Built/Prepare/Phase.lean (rotBy), QL/Quantum/Registers/Binary.lean (val bound, digit formula, modulo congruence), all relative to lattices/proof/.

Boundary: no asserted bound for arbitrary input vectors/operators, arbitrary bit order, compiled gates or stage/resource cost, probability-to-angle conversion, high-bit-first construction, Born/nonnegative amplitudes, Gaussian or lattice theorem. Neither root provides an approximation between two physically compiled circuits; a derived comparison combining the exact ket identities and the real bound is not a third theorem in these slices. Proof scripts are present; this is a textual dependency check, not a build or transitive axiom audit. No assessment of local implementations, publication status or a purification classification.

## Comparison (after freezing the first 5,751 bytes)

Source-only inventory SHA-256: `ea9e041ec066469c52b500ffc4f2ed5e58063947aceeadf743ba99f48270ee89`. Compared only with `reviewer-source-first.md`, SHA-256 `39ff57a970180c81342b4f784ce8542053a5fcd69d1a5c8e7ef6d42bbd4d9a58`. Its identity line binds to the same raw Git object and line cuts.

| Source obligation | Reviewer-source-first.md lines | Finding |
|---|---|---|
| Definition and statement, 46–47; induction, 48–50 | 11–15 | Matches types, quantifiers, residue tree, domain, signs, zero case and squared (not unsquared) conclusion. |
| Paired recurrence, 51–55; angle bound and identity, 56–62; comparison, 63–66 | 16–18 | Both children, both unit-circle identities, cosine-difference estimate, same constants and sign-safe inequalities. |
| Range summation, both normalizations and restricted IH, 67–72 | 15,19 | Correct AND structure, depth increment and final cast arithmetic. |
| Register, controls, order and vector formula, 169–171 | 23,29 | Correct domain, ordered application, zero ket and real-to-complex levels. Verified the reviewer's additional descriptions of Bits.val, ctl and the full 2-by-2 rotation (including sign) against its cited defining files. |
| Helper specialization, 172–173; no-future-bit dependence, 174 | 25–26,29 | Correct permutation, specialization and proof of self/later-bit independence; helper's controlled action and first-column reading identified. |
| Identification of product and amplitudes, 173,175; empty 176 | 25,27 | Correct modulus, parity cases, product indexing and total-width bound. |
| Shared versus independent dependencies, hypotheses and boundary | 7,11–13,19,23,25–33 | Correctly separates the two roots and branches; distinguishes prerequisite lemmas from target publications and derived state comparisons from claimed theorems. |

**Verdict: covered, bounded source topology only.** No missing definition, mathematical formula, proof paragraph, necessary condition, unresolved proof branch, or scope-expanding inference identified for these two regions in this review. This is not a claim that every tactic token or every transitive imported lemma was audited. No other local evidence, build, lessons, mappings, classification, final review, full-file/whole-lattice proof or status was evaluated or endorsed.
