import ReadoutLayout

namespace AmplifiedOutput
open Matrix FiniteChannel StateTesting
open scoped MatrixOrder ComplexOrder

variable {d : Nat}

/-- A Hermitian cubic and its second trace determine the half trace norm. -/
theorem mass_of_cubic {H : Mat d} (hh : H.IsHermitian) (c : ℝ)
    (h3 : H * H * H = c • H) (ht : (H * H).trace = 2 * (c : ℂ)) :
    (mass H / 2) ^ 2 = c := by
  have adj : Hᴴ = H := hh
  have pos := posSemidef_conjTranspose_mul_self H
  rw [adj] at pos
  have cp := (Complex.nonneg_iff.mp pos.trace_nonneg).1
  rw [ht] at cp
  have cn : 0 ≤ c := by
    simp at cp
    linarith
  rcases cn.eq_or_lt with hc | hc
  · have zero : H = 0 := by
      apply Matrix.conjTranspose_mul_self_eq_zero.mp
      rw [adj]
      exact pos.trace_eq_zero_iff.mp (by rw [ht, ← hc]; simp)
    rw [(mass_zero_iff hh).mpr zero, ← hc]
    norm_num
  have square : (Real.sqrt c • CFC.abs H) ^ 2 = (H * H) ^ 2 := by
    rw [smul_pow, CFC.abs_sq, Real.sq_sqrt hc.le, sq, ← Matrix.mul_assoc, h3,
        Matrix.smul_mul]
    change c • (Hᴴ * H) = _
    rw [adj]
  have eq : Real.sqrt c • CFC.abs H = H * H := by
    have p := ((Matrix.nonneg_iff_posSemidef.mp (CFC.abs_nonneg H)).smul
      (Real.sqrt_nonneg c)).nonneg
    exact (CFC.sqrt_sq _ p).symm.trans ((congrArg CFC.sqrt square).trans (CFC.sqrt_sq _ pos.nonneg))
  have link := congrArg (fun X : Mat d => X.trace.re) eq
  simp [ht, Complex.real_smul, Complex.mul_re] at link
  have val : mass H / 2 = Real.sqrt c := by
    apply mul_left_cancel₀ (Real.sqrt_pos.mpr hc).ne'
    unfold mass
    rw [mul_div_assoc', Real.mul_self_sqrt hc.le]
    linarith
  rw [val, Real.sq_sqrt hc.le]

end AmplifiedOutput
