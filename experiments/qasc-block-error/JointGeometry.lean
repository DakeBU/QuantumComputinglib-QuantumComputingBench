import ConditionalGeometry

/-!
# Joint constraints on distance and fidelity

The vectors carry their actual phases. Their distance compares these
representatives, while fidelity uses the squared modulus of the overlap.
-/

namespace QuantumBlockEncoding.QASCChapter9

variable {d : ℕ} {x y : EuclideanSpace ℂ (Fin d)} {ε : ℝ}

/-- Match the scaled overlap with the overlap of the two unit representatives. -/
theorem normalized_geometry (hx : 0 < ‖x‖) (hy : 0 < ‖y‖) :
    let u := (‖x‖ : ℂ)⁻¹ • x
    let v := (‖y‖ : ℂ)⁻¹ • y
    inner ℂ u v = inner ℂ x y / ((‖x‖ * ‖y‖ : ℝ) : ℂ) ∧
      ‖inner ℂ u v‖ ^ 2 = ‖inner ℂ x y‖ ^ 2 / (‖x‖ ^ 2 * ‖y‖ ^ 2) ∧
      ‖u - v‖ ^ 2 = 2 - 2 * ((inner ℂ x y).re / (‖x‖ * ‖y‖)) := by
  let u := (‖x‖ : ℂ)⁻¹ • x
  let v := (‖y‖ : ℂ)⁻¹ • y
  have hu : ‖u‖ = 1 := norm_smul_inv_norm (norm_pos_iff.mp hx)
  have hv : ‖v‖ = 1 := norm_smul_inv_norm (norm_pos_iff.mp hy)
  have hz : inner ℂ u v = inner ℂ x y / ((‖x‖ * ‖y‖ : ℝ) : ℂ) := by
    dsimp [u, v]
    rw [inner_smul_left, inner_smul_right, map_inv₀, Complex.conj_ofReal,
      Complex.ofReal_mul, div_eq_mul_inv, mul_inv_rev]
    ring
  refine ⟨hz, ?_, ?_⟩
  · rw [hz, norm_div, Complex.norm_of_nonneg (mul_pos hx hy).le, div_pow, mul_pow]
  · rw [norm_sub_sq (𝕜 := ℂ), hu, hv, hz]
    change 1 ^ 2 - 2 * (inner ℂ x y / ((‖x‖ * ‖y‖ : ℝ) : ℂ)).re + 1 ^ 2 = _
    rw [Complex.div_ofReal_re]
    ring

/-- The lower bound linking squared distance to fidelity retains the sign of the
real part until the last squaring. It remains valid for a phase flip. -/
theorem observed_joint_region (h : ‖x - y‖ ≤ ε) (hx : 0 < ‖x‖) (hy : 0 < ‖y‖) :
    let u := (‖x‖ : ℂ)⁻¹ • x
    let v := (‖y‖ : ℂ)⁻¹ • y
    let D2 := ‖u - v‖ ^ 2
    let F := ‖inner ℂ u v‖ ^ 2
    let c := (‖x‖ ^ 2 + ‖y‖ ^ 2 - ε ^ 2) / (2 * ‖x‖ * ‖y‖)
    0 ≤ D2 ∧ D2 ≤ min 4 (2 - 2 * c) ∧ (1 - D2 / 2) ^ 2 ≤ F ∧ F ≤ 1 := by
  let u := (‖x‖ : ℂ)⁻¹ • x
  let v := (‖y‖ : ℂ)⁻¹ • y
  obtain ⟨hz, hF, hD⟩ := normalized_geometry hx hy
  refine ⟨sq_nonneg _, le_min ?_ ?_, ?_, ?_⟩
  · have hu : ‖u‖ = 1 := norm_smul_inv_norm (norm_pos_iff.mp hx)
    have hv : ‖v‖ = 1 := norm_smul_inv_norm (norm_pos_iff.mp hy)
    have hb := norm_sub_le u v
    rw [hu, hv] at hb
    linarith only [pow_le_pow_left₀ (norm_nonneg _) hb 2]
  · linarith only [hD, observed_overlap_lower h hx hy]
  · have hre : 1 - ‖u - v‖ ^ 2 / 2 = (inner ℂ u v).re := by
      rw [hz, Complex.div_ofReal_re]
      linarith only [hD]
    rw [hre]
    linarith only [Complex.sq_norm_sub_sq_re (inner ℂ u v), sq_nonneg (inner ℂ u v).im]
  · rw [hF]
    exact (observed_fidelity_bounds h hx hy).2

end QuantumBlockEncoding.QASCChapter9
