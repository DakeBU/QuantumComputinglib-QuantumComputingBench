/- Copyright (c) 2026 Anthropic, PBC. Released under Apache 2.0.
SPDX-License-Identifier: Apache-2.0
Adapted from lattices/proof/QL/Quantum/Built/Prepare/Grover.lean in
anthropics/formal-math at 487d55985d80f85f6b749248c513ec43eae38336.
Local changes: standard RY half angles, explicit physical wire placement,
first-column proof for the local gate list, and counts of that emitted list.
See research-wiki/external-lean-libraries/anthropic-lattices/{LICENSE,NOTICE}. -/
import QuantumBlockEncoding.LatticeRotationTree
import QuantumBlockEncoding.TensorTrainWord
import QuantumBlockEncoding.PrimitiveWireRename

/-! # Preparing square roots of cumulative-weight increments

The public basis is little-endian; dyadic windows are contiguous in its
numeric index. Each round splits by the next most significant bit. This is
an ideal, enumerating reference circuit, not a reversible CDF oracle. -/
set_option autoImplicit false
namespace QuantumBlockEncoding.LatticeCDF

/-- Weight in window number `r` of length `2^d`, by subtracting endpoints. -/
def intervalMass (F : ℕ → ℚ) (d r : ℕ) : ℚ :=
  F ((r + 1) * 2^d) - F (r * 2^d)

/-- Logical standard-RY angle at a chronological prefix; only layers below the width are used. -/
noncomputable def angles (g : ℕ) (F : ℕ → ℚ) (b : ℕ) (x : PrimitiveBasis b) : ExactAngle :=
  let d := g - (b + 1)
  let r := (primitiveBasisLEEquiv b (TensorTrainWord.reverseBasis b x)).val
  let p := intervalMass F d (2*r+1) / intervalMass F (d+1) r
  .real (2 * Real.arcsin (Real.sqrt (p : ℝ)))

/-- The actual primitive list with the highest public wire decided first. -/
noncomputable def circuit (g : ℕ) (F : ℕ → ℚ) : PrimitiveCircuit g :=
  PrimitiveWireRename.circuit Fin.revPerm (LatticeRotationTree.rotationTree g (angles g F))

open LatticeRotationTree RealAmplitudePreparation Robin.ComplexLCU TensorTrainWord

private def address {b : ℕ} (x : PrimitiveBasis b) : ℕ :=
  (primitiveBasisLEEquiv b (reverseBasis b x)).val

private theorem address_snoc {b : ℕ} (x : PrimitiveBasis b) (t : Fin 2) :
    address (Fin.snoc x t) = 2 * address x + t.val := by
  change (primitiveBasisLEEquiv (b+1) (Fin.snoc x t ∘ Fin.rev)).val = _
  rw [Fin.snoc_comp_rev, primitiveBasisLEEquiv_succ_value]
  simp [address, reverseBasis, Nat.add_comm]

private theorem mass_nonneg {F : ℕ → ℚ} (hm : Monotone F) (d r : ℕ) :
    0 ≤ intervalMass F d r :=
  sub_nonneg.mpr (hm (Nat.mul_le_mul_right _ (Nat.le_succ r)))

private theorem mass_split (F : ℕ → ℚ) (d r : ℕ) :
    intervalMass F d (2*r) + intervalMass F d (2*r+1) = intervalMass F (d+1) r := by
  unfold intervalMass
  rw [pow_succ, show (2*r+1+1)*2^d = (r+1)*(2^d*2) by ring,
    show 2*r*2^d = r*(2^d*2) by ring]
  ring

/-- The zero-parent case is a weighted identity, not a cancellation by zero.
For positive parents, the closed probability interval includes both endpoints. -/
private theorem weighted_children (l r p t : ℝ) (hl : 0 ≤ l) (hr : 0 ≤ r)
    (hs : l+r=p) (ht : 0<t) :
    Real.cos (Real.arcsin (Real.sqrt (r/p))) * Real.sqrt (p/t) = Real.sqrt (l/t) ∧
    Real.sin (Real.arcsin (Real.sqrt (r/p))) * Real.sqrt (p/t) = Real.sqrt (r/t) := by
  by_cases hz : p = 0
  · have h₁ : l = 0 := by linarith
    have h₂ : r = 0 := by linarith
    simp [hz, h₁, h₂]
  have hp : 0 < p := lt_of_le_of_ne (by linarith) (Ne.symm hz)
  have hn := div_nonneg hr hp.le
  have hu : r/p ≤ 1 := (div_le_one hp).mpr (by linarith)
  have hc : 1-r/p = l/p := by field_simp; linarith
  rw [Real.cos_arcsin, Real.sq_sqrt hn, hc,
    Real.sin_arcsin (by linarith [Real.sqrt_nonneg (r/p)]) (Real.sqrt_le_one.mpr hu),
    ← Real.sqrt_mul (div_nonneg hl hp.le), ← Real.sqrt_mul hn]
  constructor <;> congr 1 <;> field_simp

private theorem split_entry (F : ℕ → ℚ) (hm : Monotone F) (d r : ℕ) (T : ℚ)
    (hT : 0 < T) (v : Fin 2) :
    standardRyMatrix (2 * Real.arcsin (Real.sqrt
        ((intervalMass F d (2*r+1) / intervalMass F (d+1) r : ℚ) : ℝ))) v 0 *
      (Real.sqrt (((intervalMass F (d+1) r / T : ℚ) : ℝ)) : ℂ) =
      (Real.sqrt (((intervalMass F d (2*r+v.val) / T : ℚ) : ℝ)) : ℂ) := by
  have ⟨hc, hs⟩ := weighted_children (intervalMass F d (2*r)) (intervalMass F d (2*r+1))
    (intervalMass F (d+1) r) T (by exact_mod_cast mass_nonneg hm _ _)
    (by exact_mod_cast mass_nonneg hm _ _) (by exact_mod_cast mass_split F d r)
    (by exact_mod_cast hT)
  simp only [standardRyMatrix, Rat.cast_div, mul_div_cancel_left₀ _ (two_ne_zero : (2:ℝ) ≠ 0)]
  fin_cases v
  · change realRotation _ 0 0 * _ = _
    rw [realRotation_zero_zero]
    simpa only [Complex.ofReal_mul, Nat.add_zero] using congrArg Complex.ofReal hc
  · change realRotation _ 1 0 * _ = _
    rw [realRotation_one_zero]
    simpa only [Complex.ofReal_mul] using congrArg Complex.ofReal hs

/-- At depth b, the active column contains square roots of the masses of
windows of length 2^(g-b), normalized by the single root increment. -/
private theorem prefix_column (g : ℕ) (F : ℕ → ℚ) (hm : Monotone F)
    (hp : F 0 < F (2^g)) (b : ℕ) (hb : b ≤ g) (x : PrimitiveBasis b) :
    evalPrimitiveCircuit (rotationTree b (angles g F)) x (fun _ => 0) =
      (Real.sqrt (((intervalMass F (g-b) (address x) / (F (2^g)-F 0) : ℚ) : ℝ)) : ℂ) := by
  induction b with
  | zero =>
      have hx : x = (fun _ => 0) := Subsingleton.elim _ _
      have ha : address x = 0 := Nat.lt_one_iff.mp (by simp [address])
      rw [ha]
      simp only [Nat.sub_zero, intervalMass, Nat.zero_add, Nat.one_mul, Nat.zero_mul,
        div_self (ne_of_gt (sub_pos.mpr hp)), Rat.cast_one, Real.sqrt_one, Complex.ofReal_one]
      simp [hx, rotationTree, evalPrimitiveCircuit]
  | succ b ih =>
      let y := Fin.init x
      let v := x (Fin.last b)
      have hd : g-b = (g-(b+1))+1 := by omega
      have ha : address x = 2*address y + v.val := by
        simpa only [y, v, Fin.snoc_init_self] using address_snoc y v
      simp only [rotationTree, evalPrimitiveCircuit_append, eval_liftCircuit,
        compileUniformlyControlledRy_eval_controlledRyBlockMatrix]
      rw [controlledLast_mul_lift, ih (by omega), hd, ha]
      exact split_entry F hm _ _ _ (sub_pos.mpr hp) v

/-- Exact all-zero-input column of the placed ideal CDF circuit. -/
theorem ideal_firstColumn (g : ℕ) (F : ℕ → ℚ) (hm : Monotone F) (hp : F 0 < F (2^g)) :
    ∀ x : PrimitiveBasis g, let j := (primitiveBasisLEEquiv g x).val
      evalPrimitiveCircuit (circuit g F) x (fun _ => 0) =
        ((Real.sqrt (((F (j+1) - F j) / (F (2^g) - F 0) : ℚ) : ℝ)) : ℂ) := by
  intro x
  dsimp only
  rw [circuit, PrimitiveWireRename.eval_circuit, PrimitiveWireRename.matrix_apply]
  change evalPrimitiveCircuit _ (reverseBasis g x) (fun _ => 0) = _
  rw [prefix_column g F hm hp g le_rfl]
  have hr : reverseBasis g (reverseBasis g x) = x := (reverseBasis g).left_inv x
  simp only [address, hr, Nat.sub_self, intervalMass, pow_zero, Nat.mul_one]

private theorem tree_counts (θ : (b : ℕ) → PrimitiveBasis b → ExactAngle) (g : ℕ) :
    (rotationTree g θ).ryCount = 2^g - 1 ∧
    (rotationTree g θ).cxCount = 2 * (2^g - 1 - g) := by
  induction g with
  | zero => exact ⟨rfl, rfl⟩
  | succ g ih =>
    have hg : g < 2^g := Nat.lt_two_pow_self
    simp only [rotationTree, PrimitiveCircuit.ryCount_append, PrimitiveCircuit.cxCount_append,
      liftCircuit_ryCount, liftCircuit_cxCount, compileUniformlyControlledRy_ryCount,
      compileUniformlyControlledRy_cxCount, ih.1, ih.2, pow_succ]
    omega

/-- The freely placed reference emitter retains its full RY/CX list. -/
theorem reference_gate_counts (g : ℕ) (F : ℕ → ℚ) :
    (circuit g F).ryCount = 2^g - 1 ∧
    (circuit g F).cxCount = 2 * (2^g - 1 - g) := by
  simpa only [circuit, PrimitiveWireRename.ryCount, PrimitiveWireRename.cxCount] using
    tree_counts (angles g F) g

end QuantumBlockEncoding.LatticeCDF
