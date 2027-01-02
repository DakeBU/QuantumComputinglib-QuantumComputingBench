import MeasuredOutput

namespace AmplifiedOutput
open StateTesting
open scoped ComplexOrder

variable {d : Nat}

example {x : EuclideanSpace ℂ (Fin d)} (hx : x ≠ 0) {c : ℂ} (hc : c ≠ 0) :
    gap (rayDensity x) (rayDensity (c • x)) = 0 := by
  rw [← sq_eq_zero_iff, pure_gap hx (smul_ne_zero hc hx), fidelity,
    inner_smul_right, inner_self_eq_norm_sq_to_K, norm_mul, norm_pow,
    RCLike.norm_ofReal, abs_norm, norm_smul]
  have xn := norm_ne_zero_iff.mpr hx
  have cn := norm_ne_zero_iff.mpr hc
  field_simp
  ring

example {x z : EuclideanSpace ℂ (Fin d)} (hx : x ≠ 0) (hz : z ≠ 0)
    (orthogonal : inner ℂ x z = 0) :
    gap (rayDensity x) (rayDensity z) = 1 := by
  have hs := pure_gap hx hz
  simp only [fidelity, orthogonal, norm_zero, ne_eq, OfNat.ofNat_ne_zero,
    not_false_eq_true, zero_pow, zero_div, sub_zero] at hs
  obtain ⟨px, tx, _⟩ := ray_state hx
  obtain ⟨pz, tz, _⟩ := ray_state hz
  nlinarith [(state_bounds px pz tx tz).1]

end AmplifiedOutput
