import Mathlib.Analysis.SpecificLimits.Normed
import Mathlib.Tactic.FieldSimp

/-! Product weights of independent rejection histories and the stopping law. -/

namespace QuantumBlockEncoding.QASCChapter9.Fresh

variable {ι : Type*} (S : Finset ι) (w : ι → ℝ)

/-- Every failure has its own coordinate. Summing only over constant
histories would lose the cross terms already at the second attempt. -/
noncomputable def survival (k : ℕ) : ℝ :=
  ∑ f ∈ Fintype.piFinset (fun _ : Fin k => S), ∏ j, w (f j)

/-- First success on attempt k+1. -/
noncomputable def first (p : ℝ) (k : ℕ) : ℝ := survival S w k * p

/-- Charge the full budget if all attempts fail. -/
noncomputable def capped (p : ℝ) (N : ℕ) : ℝ :=
  (∑ k ∈ Finset.range N, ((k : ℝ) + 1) * first S w p k) + N * survival S w N

variable {p : ℝ}

theorem tail (h : p + ∑ i ∈ S, w i = 1) (k : ℕ) :
    survival S w k = (1 - p) ^ k := by
  rw [survival, ← Finset.sum_pow', show (∑ i ∈ S, w i) = 1 - p by linarith]

theorem capped_sum (h : p + ∑ i ∈ S, w i = 1) (N : ℕ) :
    capped S w p N = ∑ k ∈ Finset.range N, (1 - p) ^ k := by
  induction N with
  | zero => simp [capped]
  | succ N ih =>
    unfold capped at ih ⊢
    rw [Finset.sum_range_succ, Finset.sum_range_succ, ← ih, first,
      tail S w h N, tail S w h (N+1), pow_succ, Nat.cast_succ]
    ring

theorem capped_cost (h : p + ∑ i ∈ S, w i = 1) (hp : 0 < p) (N : ℕ) :
    capped S w p N = (1 - (1 - p) ^ N) / p := by
  rw [capped_sum S w h, eq_div_iff hp.ne']
  have he := geom_sum_mul (1 - p) N
  linarith only [he]

theorem impossible (h : (∑ i ∈ S, w i) = 1) (N : ℕ) :
    survival S w N = 1 ∧ first S w 0 N = 0 ∧ capped S w 0 N = N := by
  have h0 : (0 : ℝ) + ∑ i ∈ S, w i = 1 := by rwa [zero_add]
  simp [first, tail S w h0, capped_sum S w h0]

/-- Total mass and first moment are claims of convergence. -/
theorem stopping_law (h : p + ∑ i ∈ S, w i = 1) (hp : 0 < p) (hp1 : p ≤ 1) :
    (∀ k, 0 ≤ first S w p k) ∧ HasSum (first S w p) 1 ∧
    HasSum (fun k : ℕ => ((k : ℝ) + 1) * first S w p k) (1 / p) := by
  have hlo := sub_nonneg.mpr hp1
  have hhi : 1 - p < 1 := sub_lt_self _ hp
  have hs := hasSum_geometric_of_lt_one hlo hhi
  have hm := hasSum_coe_mul_geometric_of_norm_lt_one
    (r := 1 - p) (by rwa [Real.norm_of_nonneg hlo])
  refine ⟨fun k => ?_, ?_, ?_⟩
  · rw [first, tail S w h]
    exact mul_nonneg (pow_nonneg hlo _) hp.le
  · convert! (hs.mul_right p) using 1
    · funext k
      rw [first, tail S w h]
    · rw [sub_sub_cancel, inv_mul_cancel₀ hp.ne']
  · convert! ((hm.add hs).mul_right p) using 1
    · funext k
      simp only [first, tail S w h]
      ring
    · rw [sub_sub_cancel]
      field_simp
      ring

end QuantumBlockEncoding.QASCChapter9.Fresh
