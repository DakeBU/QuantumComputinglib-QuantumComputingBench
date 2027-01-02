import ScaleAA

namespace CoherentSignal

theorem angle_sq {p : ℝ} (hp : 0 ≤ p) (h : p ≤ 1) :
    Real.sin (angle p) ^ 2 = p ∧ Real.cos (angle p) ^ 2 = 1 - p := by
  have hs : Real.sin (angle p) ^ 2 = p := by
    have hl : -1 ≤ Real.sqrt p := le_trans (by norm_num) (Real.sqrt_nonneg p)
    rw [angle, Real.sin_arcsin hl (Real.sqrt_le_one.mpr h), Real.sq_sqrt hp]
  exact ⟨hs, by rw [Real.cos_sq', hs]⟩

/-- The weighted coefficients rotate by twice the initial angle, even at the endpoints. -/
theorem rotation {p : ℝ} (hp : 0 ≤ p) (h : p ≤ 1) (k : ℕ) :
    let θ := angle p
    (Real.sin θ * (coeff p k).1 = Real.sin ((2 * (k : ℝ) + 1) * θ)) ∧
    (Real.cos θ * (coeff p k).2 = Real.cos ((2 * (k : ℝ) + 1) * θ)) := by
  obtain ⟨hs, hc⟩ := angle_sq hp h
  dsimp only
  generalize angle p = θ at hs hc ⊢
  induction k with
  | zero => simp [coeff]
  | succ k ih =>
    have step : (2 * ((k : ℝ) + 1) + 1) * θ = (2 * (k : ℝ) + 1) * θ + 2 * θ := by ring
    rw [Nat.cast_succ, step, Real.sin_add, Real.cos_add, Real.sin_two_mul,
      Real.cos_two_mul_eq_one_sub, hs, ← ih.1, ← ih.2]
    simp only [coeff]
    constructor
    · rw [← hc]
      ring
    · rw [← hs]
      ring

end CoherentSignal
