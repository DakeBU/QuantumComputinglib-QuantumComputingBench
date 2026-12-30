import Mathlib.Analysis.Matrix.PosDef
import Mathlib.LinearAlgebra.Matrix.Trace

/-! Finite instruments with a recorded outcome and an unobserved alternative. -/

namespace QITInstrument

open scoped ComplexOrder

variable {I A D F : Type*} [Fintype A] [Fintype D] [Fintype F]
  (K : I → A → Matrix F D ℂ) (ρ : Matrix D D ℂ)

noncomputable def effect (i : I) : Matrix D D ℂ :=
  ∑ a, (K i a).conjTranspose * K i a

noncomputable def branch (i : I) : Matrix F F ℂ :=
  ∑ a, K i a * ρ * (K i a).conjTranspose

noncomputable def weight (i : I) : ℝ := (branch K ρ i).trace.re

theorem effect_positive (i : I) : (effect K i).PosSemidef := by
  apply Matrix.posSemidef_sum
  intro a _
  exact Matrix.posSemidef_conjTranspose_mul_self _

theorem branch_positive (hρ : ρ.PosSemidef) (i : I) :
    (branch K ρ i).PosSemidef :=
  Matrix.posSemidef_sum Finset.univ fun a _ => hρ.mul_mul_conjTranspose_same (K i a)

theorem trace_effect (i : I) : (branch K ρ i).trace = (effect K i * ρ).trace := by
  rw [branch, effect, Matrix.sum_mul, Matrix.trace_sum, Matrix.trace_sum]
  exact Finset.sum_congr rfl fun a _ => Matrix.trace_mul_cycle _ _ _

theorem trace_weight (hρ : ρ.PosSemidef) (i : I) :
    (branch K ρ i).trace = (weight K ρ i : ℂ) := by
  apply Complex.ext
  · rfl
  · exact (Complex.nonneg_iff.mp (branch_positive K ρ hρ i).trace_nonneg).2.symm

theorem weight_nonneg (hρ : ρ.PosSemidef) (i : I) : 0 ≤ weight K ρ i :=
  (Complex.nonneg_iff.mp (branch_positive K ρ hρ i).trace_nonneg).1

theorem zero_iff (hρ : ρ.PosSemidef) (i : I) :
    weight K ρ i = 0 ↔ branch K ρ i = 0 := by
  rw [← (branch_positive K ρ hρ i).trace_eq_zero_iff, trace_weight K ρ hρ, Complex.ofReal_eq_zero]

theorem conditioned_density (hρ : ρ.PosSemidef) (i : I) (hp : 0 < weight K ρ i) :
    ((weight K ρ i)⁻¹ • branch K ρ i).PosSemidef ∧
    ((weight K ρ i)⁻¹ • branch K ρ i).trace = 1 := by
  refine ⟨(branch_positive K ρ hρ i).smul (inv_nonneg.mpr hp.le), ?_⟩
  rw [Matrix.trace_smul, trace_weight K ρ hρ, Complex.real_smul, Complex.ofReal_inv,
    inv_mul_cancel₀ (Complex.ofReal_ne_zero.mpr hp.ne')]

variable [Fintype I] [DecidableEq D]

/-- Discarding the record preserves trace on all matrices. -/
theorem discard_trace (hK : ∑ i, effect K i = 1) :
    (∑ i, branch K ρ i).trace = ρ.trace := by
  rw [Matrix.trace_sum]
  simp_rw [trace_effect]
  rw [← Matrix.trace_sum, ← Matrix.sum_mul, hK, Matrix.one_mul]

theorem discard_density (hK : ∑ i, effect K i = 1) (hρ : ρ.PosSemidef) (ht : ρ.trace = 1) :
    (∑ i, branch K ρ i).PosSemidef ∧ (∑ i, branch K ρ i).trace = 1 :=
  ⟨Matrix.posSemidef_sum Finset.univ fun i _ => branch_positive K ρ hρ i,
    (discard_trace K ρ hK).trans ht⟩

theorem weight_sum (hK : ∑ i, effect K i = 1) (ht : ρ.trace = 1) :
    ∑ i, weight K ρ i = 1 := by
  have h := congrArg Complex.re ((discard_trace K ρ hK).trans ht)
  simpa only [Matrix.trace_sum, Complex.re_sum, Complex.one_re, weight] using h

theorem probabilities (hK : ∑ i, effect K i = 1) (hρ : ρ.PosSemidef) (ht : ρ.trace = 1) :
    (∑ i, weight K ρ i = 1) ∧ ∀ i, 0 ≤ weight K ρ i ∧ weight K ρ i ≤ 1 := by
  refine ⟨weight_sum K ρ hK ht, fun i => ⟨weight_nonneg K ρ hρ i, ?_⟩⟩
  rw [← weight_sum K ρ hK ht]
  exact Finset.single_le_sum (fun j _ => weight_nonneg K ρ hρ j) (Finset.mem_univ i)

end QITInstrument
