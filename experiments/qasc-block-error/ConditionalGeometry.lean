import Mathlib.Analysis.InnerProductSpace.PiL2
import Mathlib.Analysis.Real.Sqrt
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/-!
# Conditional geometry of a pair of complex vectors

Here `x` is the target and `y` the scaled accepted vector. The vector error
can be supplied by a separate operator estimate on a unit input. The Gram
bound also covers zero vectors. Statements about normalized vectors require
positive norms or derive them from a strict error margin.
-/

namespace QuantumBlockEncoding.QASCChapter9

variable {d : ℕ} {x y : EuclideanSpace ℂ (Fin d)} {ε : ℝ}

private theorem sq_error (h : ‖x - y‖ ≤ ε) :
    ‖x‖ ^ 2 - 2 * (inner ℂ x y).re + ‖y‖ ^ 2 ≤ ε ^ 2 := by
  have hs := (sq_le_sq₀ (norm_nonneg _) ((norm_nonneg _).trans h)).mpr h
  rw [norm_sub_sq (𝕜 := ℂ)] at hs
  exact hs

/-- Completing the square leaves the nonnegative remainder
`(re ⟪x,y⟫ - ‖y‖²)² + (im ⟪x,y⟫)²` in the squared error times `‖y‖²`. -/
theorem gram_error_le (h : ‖x - y‖ ≤ ε) :
    ‖x‖ ^ 2 * ‖y‖ ^ 2 - ‖inner ℂ x y‖ ^ 2 ≤ ε ^ 2 * ‖y‖ ^ 2 := by
  have hs := mul_le_mul_of_nonneg_right (sq_error h) (sq_nonneg ‖y‖)
  linarith only [hs, Complex.sq_norm_sub_sq_re (inner ℂ x y),
    sq_nonneg ((inner ℂ x y).re - ‖y‖ ^ 2), sq_nonneg (inner ℂ x y).im]

theorem nonzero_of_strict_margin (h : ‖x - y‖ ≤ ε) (hm : ε < ‖x‖) :
    y ≠ 0 := by
  intro hz
  rw [hz, sub_zero] at h
  exact hm.not_ge h

/-- The infidelity bound uses the target norm in the denominator. -/
theorem conditional_infidelity_le (h : ‖x - y‖ ≤ ε) (hm : ε < ‖x‖) :
    1 - ‖inner ℂ x y‖ ^ 2 / (‖x‖ ^ 2 * ‖y‖ ^ 2) ≤ ε ^ 2 / ‖x‖ ^ 2 := by
  have hx := lt_of_le_of_lt ((norm_nonneg _).trans h) hm
  have hy := norm_pos_iff.mpr (nonzero_of_strict_margin h hm)
  field_simp
  linarith only [gram_error_le h]

/-- At an observed accepted norm, the signed real part retains phase information. -/
theorem observed_overlap_lower (h : ‖x - y‖ ≤ ε) (hx : 0 < ‖x‖) (hy : 0 < ‖y‖) :
    (‖x‖ ^ 2 + ‖y‖ ^ 2 - ε ^ 2) / (2 * ‖x‖ * ‖y‖) ≤
      (inner ℂ x y).re / (‖x‖ * ‖y‖) := by
  field_simp
  linarith only [sq_error h]

/-- Inequalities for the squared fidelity, also valid for a negative real overlap. -/
theorem observed_fidelity_bounds (h : ‖x - y‖ ≤ ε) (hx : 0 < ‖x‖) (hy : 0 < ‖y‖) :
    (max 0 ((‖x‖ ^ 2 + ‖y‖ ^ 2 - ε ^ 2) / (2 * ‖x‖ * ‖y‖))) ^ 2 ≤
      ‖inner ℂ x y‖ ^ 2 / (‖x‖ ^ 2 * ‖y‖ ^ 2) ∧
      ‖inner ℂ x y‖ ^ 2 / (‖x‖ ^ 2 * ‖y‖ ^ 2) ≤ 1 := by
  rw [← mul_pow, ← div_pow]
  have hpos := mul_pos hx hy
  constructor
  · apply pow_le_pow_left₀ (le_max_left _ _)
    exact max_le (div_nonneg (norm_nonneg _) hpos.le)
      ((observed_overlap_lower h hx hy).trans
        (div_le_div_of_nonneg_right (Complex.re_le_norm _) hpos.le))
  · exact pow_le_one₀ (div_nonneg (norm_nonneg _) hpos.le)
      ((div_le_iff₀ hpos).mpr (by rw [one_mul]; exact norm_inner_le_norm _ _))

/-- Minimize the observed lower bound over positive accepted norms up to the cap.
After clearing denominators the comparison reduces to a product of two differences. -/
private theorem cap_minimum {r s e α : ℝ} (hr : 0 < r) (hs : 0 < s)
    (he : e ^ 2 < r ^ 2) (hcap : s ≤ α) :
    let t := min α (Real.sqrt (r ^ 2 - e ^ 2))
    0 < (r ^ 2 + t ^ 2 - e ^ 2) / (2 * r * t) ∧
      (r ^ 2 + t ^ 2 - e ^ 2) / (2 * r * t) ≤
        (r ^ 2 + s ^ 2 - e ^ 2) / (2 * r * s) := by
  let q := r ^ 2 - e ^ 2
  let t := min α (Real.sqrt q)
  have hq : 0 < q := sub_pos.mpr he
  have ha : 0 < α := hs.trans_le hcap
  have ht : 0 < t := lt_min ha (Real.sqrt_pos.mpr hq)
  have hsqrt := Real.sq_sqrt hq.le
  have hprod : 0 ≤ (s - t) * (s * t - q) := by
    rcases le_total α (Real.sqrt q) with hsmall | hlarge
    · rw [show t = α from min_eq_left hsmall]
      apply mul_nonneg_of_nonpos_of_nonpos (sub_nonpos.mpr hcap)
      apply sub_nonpos.mpr
      calc
        s * α ≤ α * α := mul_le_mul_of_nonneg_right hcap ha.le
        _ = α ^ 2 := (sq α).symm
        _ ≤ (Real.sqrt q) ^ 2 := pow_le_pow_left₀ ha.le hsmall _
        _ = q := hsqrt
    · rw [show t = Real.sqrt q from min_eq_right hlarge]
      have heq : s * Real.sqrt q - q = Real.sqrt q * (s - Real.sqrt q) := by
        linarith only [hsqrt]
      rw [heq, mul_left_comm]
      exact mul_nonneg (Real.sqrt_nonneg q) (mul_self_nonneg _)
  constructor
  · exact div_pos (by linarith only [he, sq_nonneg t]) (by positivity)
  · apply (div_le_div_iff₀ (by positivity) (by positivity)).mpr
    dsimp [q] at hprod
    linarith only [mul_nonneg (show 0 ≤ 2 * r by positivity) hprod]

/-- The strict-margin fidelity floor improves when the cap binds. -/
theorem capped_fidelity_lower {α : ℝ} (h : ‖x - y‖ ≤ ε) (hm : ε < ‖x‖)
    (hcap : ‖y‖ ≤ α) :
    let t := min α (Real.sqrt (‖x‖ ^ 2 - ε ^ 2))
    ((‖x‖ ^ 2 + t ^ 2 - ε ^ 2) / (2 * ‖x‖ * t)) ^ 2 ≤
      ‖inner ℂ x y‖ ^ 2 / (‖x‖ ^ 2 * ‖y‖ ^ 2) := by
  have he := (norm_nonneg _).trans h
  have hx := he.trans_lt hm
  have hy := norm_pos_iff.mpr (nonzero_of_strict_margin h hm)
  obtain ⟨hpos, hmin⟩ := cap_minimum hx hy ((sq_lt_sq₀ he hx.le).mpr hm) hcap
  exact (pow_le_pow_left₀ hpos.le (hmin.trans (le_max_right _ _)) 2).trans
    (observed_fidelity_bounds h hx hy).1

end QuantumBlockEncoding.QASCChapter9
