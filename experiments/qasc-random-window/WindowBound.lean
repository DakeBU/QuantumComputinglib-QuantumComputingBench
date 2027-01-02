import WindowLayout

namespace SignalWindow

open CoherentSignal
open scoped Real

/-- Near the top of the angle range, reflect the phase about a multiple of 2π. -/
theorem side_bound {p L : ℝ} (hl : 0 < L) (hp : L ≤ p) (hq : p < 1) :
    0 < Real.sin (2 * angle p) ∧
      Real.sin (4 * (budget L : ℝ) * angle p) ≤ (budget L : ℝ) * Real.sin (2 * angle p) := by
  let θ := angle p
  let M := budget L
  have hs : 0 < Real.sqrt p := Real.sqrt_pos.mpr (hl.trans_le hp)
  have hs' : Real.sqrt p < 1 := by
    simpa only [Real.sqrt_one] using (Real.sqrt_lt_sqrt_iff (hl.trans_le hp).le).mpr hq
  have ha : 0 < θ := Real.arcsin_pos.mpr hs
  have hb : θ < π / 2 := Real.arcsin_lt_pi_div_two.mpr hs'
  have hsin : 0 < Real.sin (2 * θ) :=
    Real.sin_pos_of_pos_of_lt_pi (by positivity) (by linarith only [hb])
  refine ⟨hsin, ?_⟩
  change Real.sin (4 * (M : ℝ) * θ) ≤ (M : ℝ) * Real.sin (2 * θ)
  have hm : 0 ≤ (M : ℝ) := Nat.cast_nonneg _
  rcases le_total θ (π / 4) with h | h
  · have hceil : 1 ≤ (M : ℝ) * Real.sqrt L :=
      (div_le_iff₀ (Real.sqrt_pos.mpr hl)).mp (Nat.le_ceil _)
    have hsθ : Real.sin θ = Real.sqrt p :=
      Real.sin_arcsin (by linarith only [hs]) hs'.le
    refine (Real.sin_le_one _).trans (hceil.trans (mul_le_mul_of_nonneg_left ?_ hm))
    refine (Real.sqrt_le_sqrt hp).trans ?_
    rw [← hsθ]
    exact Real.sin_le_sin_of_le_of_le_pi_div_two (by linarith only [ha, hb])
      (by linarith only [h]) (by linarith only [ha])
  · rcases le_total 1 ((M : ℝ) * Real.sin (2 * θ)) with hbig | hsmall
    · exact (Real.sin_le_one _).trans hbig
    have hd : 0 ≤ π - 2 * θ := by linarith only [hb]
    have hlin := Real.mul_le_sin hd (by linarith only [h])
    rw [Real.sin_pi_sub] at hlin
    have hphase : 2 * (M : ℝ) * (π - 2 * θ) ≤ π := by
      calc
        _ = (M : ℝ) * (2 / π * (π - 2 * θ)) * π := by field_simp
        _ ≤ 1 * π := mul_le_mul_of_nonneg_right
          ((mul_le_mul_of_nonneg_left hlin hm).trans hsmall) Real.pi_pos.le
        _ = π := one_mul _
    rw [show 4 * (M : ℝ) * θ = (M : ℝ) * (2 * π) - 2 * (M : ℝ) * (π - 2 * θ) by ring,
      Real.sin_nat_mul_two_pi_sub]
    exact (neg_nonpos.mpr (Real.sin_nonneg_of_nonneg_of_le_pi
      (mul_nonneg (mul_nonneg (by norm_num) hm) hd) hphase)).trans (mul_nonneg hm hsin.le)

end SignalWindow
