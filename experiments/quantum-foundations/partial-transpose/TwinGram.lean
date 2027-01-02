import TransposeLayout

namespace FiniteTwirl
open Matrix FiniteChannel
open scoped ComplexOrder Kronecker

variable {d : Nat}

theorem right_one (d : ℕ) :
    rightTranspose d (1 : Mat (d * d)) = 1 := by
  let e : Fin d × Fin d ≃ Fin (d * d) := finProdFinEquiv
  ext p q
  obtain ⟨⟨i, j⟩, rfl⟩ := e.surjective p
  obtain ⟨⟨k, l⟩, rfl⟩ := e.surjective q
  simp only [rightTranspose, Matrix.of_apply, e, Equiv.symm_apply_apply, Matrix.one_apply,
    Equiv.apply_eq_iff_eq, Prod.mk.injEq]
  simp [eq_comm]

theorem twin_square (d : ℕ) :
    twinMatrix d * twinMatrix d = (d : ℂ) • twinMatrix d := by
  have norm : star (twinKet d) ⬝ᵥ twinKet d = (d : ℂ) := by
    unfold dotProduct
    rw [← (finProdFinEquiv (m := d) (n := d)).sum_comp, Fintype.sum_prod_type]
    simp [twinKet]
  rw [twinMatrix, vecMulVec_mul_vecMulVec, norm]
  ext p q
  simp [Matrix.smul_apply]

theorem twin_complement (hd : 1 < d) :
    ((d : ℂ) • (1 : Mat (d * d)) - twinMatrix d).PosSemidef := by
  let M := (d : ℂ) • (1 : Mat (d * d)) - twinMatrix d
  have ht : (twinMatrix d).PosSemidef := posSemidef_vecMulVec_self_star _
  have adj : Mᴴ = M := by
    simp only [M, conjTranspose_sub, conjTranspose_smul, conjTranspose_one,
      star_natCast, ht.isHermitian.eq]
  have gram : Mᴴ * M = (d : ℂ) • M := by
    rw [adj]
    unfold M
    rw [Matrix.sub_mul, Matrix.smul_mul, Matrix.one_mul, Matrix.mul_sub (twinMatrix d),
      Matrix.mul_smul, Matrix.mul_one, twin_square, sub_self, sub_zero]
  have hdp : (0 : ℝ) < d := by exact_mod_cast (show 0 < d by omega)
  have h := (posSemidef_conjTranspose_mul_self M).smul (inv_nonneg.mpr hdp.le)
  rwa [gram, ← Complex.ofReal_natCast, Complex.coe_smul (d : ℝ) M, inv_smul_smul₀ hdp.ne'] at h

end FiniteTwirl
