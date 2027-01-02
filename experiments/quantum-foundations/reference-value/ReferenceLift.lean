import OneUseLayout
import ReferenceIsometry

namespace ChannelTesting
open Matrix FiniteChannel QITMarginal StateTesting
open scoped Kronecker

variable {d f r s : Nat}

/-- A change of reference commutes with each Kraus operator on the system. -/
private theorem amplify_reference {Φ : Process d f} (hc : CP Φ)
    (R : Matrix (Fin s) (Fin r) ℂ) (X : Joint d r) :
    amplify Φ (((1 : Mat d) ⊗ₖ R) * X * ((1 : Mat d) ⊗ₖ R)ᴴ) =
      ((1 : Mat f) ⊗ₖ R) * amplify Φ X * ((1 : Mat f) ⊗ₖ R)ᴴ := by
  obtain ⟨K, hk⟩ := of_choi Φ _ (cp_choi Φ hc) le_rfl
  rw [represents_amplify hk, represents_amplify hk]
  simp only [QITInstrument.branch, QITInstrument.extended, Matrix.mul_sum, Matrix.sum_mul]
  refine Finset.sum_congr rfl fun i _ => ?_
  have commute : (K i ⊗ₖ (1 : Mat s)) * ((1 : Mat d) ⊗ₖ R) =
      ((1 : Mat f) ⊗ₖ R) * (K i ⊗ₖ (1 : Mat r)) := by
    simp only [← mul_kronecker_mul, Matrix.one_mul, Matrix.mul_one]
  have adj := congrArg Matrix.conjTranspose commute
  rw [conjTranspose_mul, conjTranspose_mul] at adj
  rw [← Matrix.mul_assoc, ← Matrix.mul_assoc, commute,
    Matrix.mul_assoc _ _ (K i ⊗ₖ (1 : Mat s))ᴴ, adj]
  simp only [Matrix.mul_assoc]

/-- The same isometry carries the readouts of all completely positive maps,
even for unnormalized purifications and unequal reference dimensions. -/
theorem shared_isometry (v : Fin d × Fin r → ℂ) (w : Fin d × Fin s → ℂ)
    (hrs : r ≤ s)
    (hsame : traceRight (vecMulVec v (star v)) = traceRight (vecMulVec w (star w))) :
    ∃ B : Matrix (Fin (f * s)) (Fin (f * r)) ℂ, Bᴴ * B = 1 ∧
      ∀ Φ : Process d f, CP Φ →
        readout Φ (vecMulVec w (star w)) = B * readout Φ (vecMulVec v (star v)) * Bᴴ := by
  obtain ⟨V, hV⟩ := purification_isometry v w hrs hsame
  let R := toEuclideanLin.symm V.toLinearMap
  have hR : R.toEuclideanLin = V.toLinearMap := LinearEquiv.apply_symm_apply _ _
  have iso : Rᴴ * R = 1 := by
    apply (toLpLin 2 2).injective
    rw [toLpLin_mul_same, toLpLin_one]
    change (toEuclideanLin Rᴴ).comp R.toEuclideanLin = _
    rw [toEuclideanLin_conjTranspose_eq_adjoint, hR, LinearIsometry.adjoint_comp_self']
  have hvw : ((1 : Mat d) ⊗ₖ R) *ᵥ v = w := by
    funext ⟨i, a⟩
    have row : R *ᵥ (fun k => v (i,k)) = fun k => w (i,k) := by
      change WithLp.ofLp (R.toEuclideanLin (WithLp.toLp 2 (fun k => v (i,k)))) = _
      rw [hR]
      exact congrArg WithLp.ofLp (hV i)
    simpa [mulVec, dotProduct, Fintype.sum_prod_type, one_apply, kronecker_apply]
      using congrFun row a
  refine ⟨((1 : Mat f) ⊗ₖ R).submatrix finProdFinEquiv.symm finProdFinEquiv.symm, ?_, ?_⟩
  · rw [conjTranspose_submatrix, submatrix_mul_equiv, conjTranspose_kronecker,
      conjTranspose_one, ← mul_kronecker_mul, Matrix.one_mul, iso, one_kronecker_one,
      submatrix_one_equiv]
  · intro Φ hc
    rw [readout, readout, conjTranspose_submatrix, submatrix_mul_equiv, submatrix_mul_equiv,
      ← amplify_reference hc, mul_vecMulVec, vecMulVec_mul, ← star_mulVec, hvw]

end ChannelTesting
