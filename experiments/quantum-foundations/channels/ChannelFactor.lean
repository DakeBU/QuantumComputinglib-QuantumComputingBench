import Purification

namespace FiniteChannel
open Matrix QITMarginal
open scoped ComplexOrder

/-- A positive matrix factors through any prescribed number of columns at least its rank. -/
theorem psd_columns {n : Type} [Fintype n] [DecidableEq n] (C : Matrix n n ℂ)
    (r : Nat) (hp : C.PosSemidef) (hr : C.rank ≤ r) :
    ∃ V : Matrix n (Fin r) ℂ, V * Vᴴ = C := by
  by_cases h0 : C.trace = 0
  · exact ⟨0, by rw [Matrix.zero_mul, hp.trace_eq_zero_iff.mp h0]⟩
  have ht : C.trace = (C.trace.re : ℂ) :=
    Complex.eq_re_of_ofReal_le (r := 0) (by simpa using hp.trace_nonneg)
  have hreal := (Complex.nonneg_iff.mp hp.trace_nonneg).1
  have hinv : 0 ≤ C.trace⁻¹ := by
    rw [ht, ← Complex.ofReal_inv]
    exact Complex.zero_le_real.mpr (inv_nonneg.mpr hreal)
  let e := Fintype.equivFin n
  let ρ := (C.trace⁻¹ • C).submatrix e.symm e.symm
  have hρ : ρ.PosSemidef := (hp.smul hinv).submatrix e.symm
  have htrace : ρ.trace = 1 := by
    calc
      ρ.trace = (C.trace⁻¹ • C).trace := e.symm.sum_comp (C.trace⁻¹ • C).diag
      _ = 1 := by rw [trace_smul, smul_eq_mul, inv_mul_cancel₀ h0]
  have hrank : ρ.rank ≤ r := by
    unfold ρ
    rw [rank_submatrix, rank_smul_of_mem_nonZeroDivisors _
      (mem_nonZeroDivisors_of_ne_zero (inv_ne_zero h0))]
    exact hr
  obtain ⟨ψ, _, hψ⟩ := (purification_iff ρ hρ htrace).mpr hrank
  let W := Matrix.of fun i k => ψ (i, k)
  have hW : W * Wᴴ = ρ := (traceRight_outer ψ).symm.trans hψ
  let V := W.submatrix e (Equiv.refl (Fin r))
  have hV : V * Vᴴ = C.trace⁻¹ • C := by
    unfold V
    rw [conjTranspose_submatrix, submatrix_mul_equiv, hW]
    ext i j
    simp [ρ]
  refine ⟨(Real.sqrt C.trace.re : ℂ) • V, ?_⟩
  rw [conjTranspose_smul, Complex.star_def, Complex.conj_ofReal, Matrix.smul_mul,
    Matrix.mul_smul, smul_smul, ← Complex.ofReal_mul, Real.mul_self_sqrt hreal, ← ht,
    hV, smul_smul, mul_inv_cancel₀ h0, one_smul]

end FiniteChannel
