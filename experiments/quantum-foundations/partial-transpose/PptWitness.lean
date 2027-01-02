import TransposePairing
import TransposePositive

namespace FiniteTwirl
open Matrix FiniteChannel
open scoped ComplexOrder Kronecker

variable {d : Nat}

theorem right_involutive (d : ℕ) (X : Mat (d * d)) :
    rightTranspose d (rightTranspose d X) = X := by
  ext p q
  simp only [rightTranspose, Matrix.of_apply, Equiv.symm_apply_apply, Prod.mk.eta,
    Equiv.apply_symm_apply]

theorem ppt_swap_test (X : Mat (d * d)) :
    star (twinKet d) ⬝ᵥ (rightTranspose d X *ᵥ twinKet d) = (exchange d * X).trace := by
  have eq := transpose_pairing (rightTranspose d X) (exchange d)
  rw [right_involutive, Matrix.trace_mul_comm X, transpose_exchange, twinMatrix,
    Matrix.mul_vecMulVec, Matrix.trace_vecMulVec, dotProduct_comm] at eq
  exact eq.symm

theorem ppt_swap_nonneg {X : Mat (d * d)} (hp : (rightTranspose d X).PosSemidef) :
    0 ≤ (exchange d * X).trace.re := by
  rw [← ppt_swap_test]
  exact (Complex.nonneg_iff.mp (hp.dotProduct_mulVec_nonneg (twinKet d))).1

theorem negative_swap {X : Mat (d * d)} (h : (exchange d * X).trace.re < 0) :
    ¬ (rightTranspose d X).PosSemidef ∧ ¬ ProductMixture X := by
  have bad : ¬ (rightTranspose d X).PosSemidef :=
    fun hp => (not_le_of_gt h) (ppt_swap_nonneg hp)
  exact ⟨bad, fun sep => bad (product_mixture_ppt sep)⟩

end FiniteTwirl
