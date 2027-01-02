import ReadoutLayout

namespace AmplifiedOutput
open FiniteChannel StateTesting Matrix
open scoped ComplexOrder

variable {d : Nat}

/-- A dyad with left vector `x` acts on the ray of `x` by its trace. -/
private theorem mul_ray (x : EuclideanSpace ℂ (Fin d)) (v : Fin d → ℂ) (a : ℝ) :
    (a • vecMulVec x.ofLp v) * rayDensity x =
      (a • vecMulVec x.ofLp v).trace • rayDensity x := by
  rw [rayDensity, Matrix.smul_mul, Matrix.mul_smul, vecMulVec_mul_vecMulVec,
    vecMulVec_smul, trace_smul, trace_vecMulVec, dotProduct_comm, smul_assoc,
    smul_comm ((‖x‖ ^ 2)⁻¹ : ℝ)]

theorem ray_state {x : EuclideanSpace ℂ (Fin d)} (hx : x ≠ 0) :
    (rayDensity x).PosSemidef ∧ (rayDensity x).trace = 1 ∧
      rayDensity x * rayDensity x = rayDensity x := by
  have ht : (rayDensity x).trace = 1 := by
    rw [rayDensity, trace_smul, trace_vecMulVec, ← EuclideanSpace.inner_eq_star_dotProduct,
      inner_self_eq_norm_sq_to_K, Complex.real_smul, Complex.ofReal_inv, Complex.ofReal_pow]
    exact inv_mul_cancel₀ (pow_ne_zero 2 (Complex.ofReal_ne_zero.mpr (norm_ne_zero_iff.mpr hx)))
  refine ⟨?_, ht, ?_⟩
  · exact (posSemidef_vecMulVec_self_star x.ofLp).smul (inv_nonneg.mpr (sq_nonneg ‖x‖))
  · calc
      _ = (rayDensity x).trace • rayDensity x := mul_ray x (star x.ofLp) _
      _ = rayDensity x := by rw [ht, one_smul]

theorem ray_overlap {x z : EuclideanSpace ℂ (Fin d)} (hx : x ≠ 0) (hz : z ≠ 0) :
    (rayDensity x * rayDensity z).trace = (fidelity x z : ℂ) ∧
      rayDensity x * rayDensity z * rayDensity x = fidelity x z • rayDensity x := by
  -- The two contractions give conjugate inner products.
  have ht : (rayDensity x * rayDensity z).trace = (fidelity x z : ℂ) := by
    rw [rayDensity, rayDensity, Matrix.smul_mul, Matrix.mul_smul, vecMulVec_mul_vecMulVec,
      vecMulVec_smul, trace_smul, trace_smul, trace_smul, trace_vecMulVec,
      dotProduct_comm (star x.ofLp), ← EuclideanSpace.inner_eq_star_dotProduct,
      ← EuclideanSpace.inner_eq_star_dotProduct, smul_eq_mul, ← inner_conj_symm z x,
      Complex.mul_conj, Complex.normSq_eq_norm_sq, Complex.real_smul, Complex.real_smul, fidelity,
      Complex.ofReal_div, Complex.ofReal_mul, Complex.ofReal_inv, Complex.ofReal_inv]
    have hx' := Complex.ofReal_ne_zero.mpr (pow_ne_zero 2 (norm_ne_zero_iff.mpr hx))
    have hz' := Complex.ofReal_ne_zero.mpr (pow_ne_zero 2 (norm_ne_zero_iff.mpr hz))
    field_simp
  refine ⟨ht, ?_⟩
  rw [← Complex.coe_smul, ← ht]
  have h : rayDensity x * rayDensity z =
      ((‖x‖ ^ 2)⁻¹ : ℝ) • vecMulVec x.ofLp (star x.ofLp ᵥ* rayDensity z) := by
    rw [rayDensity, Matrix.smul_mul, vecMulVec_mul]
  rw [h, mul_ray]

end AmplifiedOutput
