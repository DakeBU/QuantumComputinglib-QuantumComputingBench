import Leakage

/-! Norm estimates for coherent reuse of a single signal register. -/

namespace SignalProduct
open Matrix QITInstrument
open scoped Matrix.Norms.L2Operator

private theorem unitary_adj {n : Nat} (U : Matrix (Fin n) (Fin n) ℂ)
    (h : U ∈ Matrix.unitaryGroup _ ℂ) : Uᴴ ∈ Matrix.unitaryGroup _ ℂ := by
  rw [Matrix.mem_unitaryGroup_iff', Matrix.star_eq_conjTranspose, conjTranspose_conjTranspose]
  exact Matrix.mem_unitaryGroup_iff.mp h

/-- This argument never squares a possibly negative lower bound. -/
theorem leakage_bound {s d : Nat} (U : Matrix (Fin (s*d)) (Fin (s*d)) ℂ) (a : Fin s)
    (A : Matrix (Fin d) (Fin d) ℂ) (hu : U ∈ Matrix.unitaryGroup _ ℂ)
    (ha : A ∈ Matrix.unitaryGroup _ ℂ) (δ : ℝ) (hA : ‖A - signalKraus U a a‖ ≤ δ) :
    ‖leakage U a‖ ^ 2 ≤ 2 * δ := by
  have hd := (norm_nonneg _).trans hA
  have hadj : ‖Aᴴ - (signalKraus U a a)ᴴ‖ ≤ δ := by
    rwa [← conjTranspose_sub, Matrix.l2_opNorm_conjTranspose]
  have h := (two_estimates _ _ _ _ δ δ hadj hA).1
  rw [Matrix.l2_opNorm_conjTranspose, show Aᴴ * A = 1 from Matrix.mem_unitaryGroup_iff'.mp ha] at h
  rw [sq, ← Matrix.l2_opNorm_conjTranspose_mul_self, leakage_gram,
    show Uᴴ * U = 1 from Matrix.mem_unitaryGroup_iff'.mp hu, selected_one]
  exact h.trans ((add_le_add
    (mul_le_of_le_one_left hd (selected_contraction U a hu))
    (mul_le_of_le_one_left hd (unitary_bound A ha))).trans_eq (two_mul δ).symm)

theorem shared_error {s d : Nat} (a : Fin s)
    (U V : Matrix (Fin (s*d)) (Fin (s*d)) ℂ) (A B : Matrix (Fin d) (Fin d) ℂ)
    (hu : U ∈ Matrix.unitaryGroup _ ℂ) (hv : V ∈ Matrix.unitaryGroup _ ℂ)
    (ha : A ∈ Matrix.unitaryGroup _ ℂ) (hb : B ∈ Matrix.unitaryGroup _ ℂ)
    (δ ε : ℝ) (hA : ‖A - signalKraus U a a‖ ≤ δ) (hB : ‖B - signalKraus V a a‖ ≤ ε) :
    ‖A * B - signalKraus (U * V) a a‖ ≤ δ + ε + 2 * Real.sqrt (δ * ε) := by
  have hd := (norm_nonneg _).trans hA
  have he := (norm_nonneg _).trans hB
  have hadj : ‖Aᴴ - signalKraus Uᴴ a a‖ ≤ δ := by
    rwa [selected_adjoint, ← conjTranspose_sub, Matrix.l2_opNorm_conjTranspose]
  have left := leakage_bound _ a _ (unitary_adj U hu) (unitary_adj A ha) δ hadj
  have right := leakage_bound V a B hv hb ε hB
  have hgap : ‖signalKraus U a a * signalKraus V a a - signalKraus (U * V) a a‖ ≤
      2 * Real.sqrt (δ * ε) := by
    have ret := leakage_gram Uᴴ V a
    rw [selected_adjoint, conjTranspose_conjTranspose, conjTranspose_conjTranspose] at ret
    rw [norm_sub_rev, ← ret]
    refine (Matrix.l2_opNorm_mul _ _).trans ?_
    rw [Matrix.l2_opNorm_conjTranspose]
    apply (sq_le_sq₀ (by positivity) (by positivity)).mp
    rw [mul_pow, mul_pow, Real.sq_sqrt (mul_nonneg hd he)]
    exact (mul_le_mul left right (sq_nonneg _) (by positivity)).trans_eq (by ring)
  have hs := (two_estimates _ _ _ _ δ ε hA hB).1
  have ht := hs.trans (add_le_add (mul_le_of_le_one_left he (selected_contraction U a hu))
    (mul_le_of_le_one_left hd (unitary_bound B hb)))
  rw [add_comm ε δ] at ht
  exact (norm_sub_le_norm_sub_add_norm_sub _ _ _).trans (add_le_add ht hgap)

end SignalProduct
