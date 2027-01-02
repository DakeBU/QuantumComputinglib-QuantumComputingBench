import TransposeLayout

namespace FiniteTwirl
open Matrix FiniteChannel
open scoped ComplexOrder Kronecker

variable {d : Nat}

theorem transpose_product (A B : Mat d) :
    rightTranspose d (jointInput A B) = jointInput A Bᵀ := by
  ext p q
  simp [rightTranspose, jointInput]

theorem product_mixture_ppt {X : Mat (d * d)} (h : ProductMixture X) :
    (rightTranspose d X).PosSemidef := by
  obtain ⟨n, w, A, B, hw, _, hstate, rfl⟩ := h
  have distribute (Y : Fin n → Mat (d * d)) :
      rightTranspose d (∑ i, (w i : ℂ) • Y i) =
        ∑ i, (w i : ℂ) • rightTranspose d (Y i) := by
    ext p q
    simp only [rightTranspose, of_apply, Matrix.sum_apply, Matrix.smul_apply]
  rw [distribute]
  refine Matrix.posSemidef_sum _ fun i _ => ?_
  rw [transpose_product]
  have hp := (hstate i).1.kronecker (hstate i).2.2.1.transpose
  exact (hp.submatrix finProdFinEquiv.symm).smul (Complex.zero_le_real.mpr (hw i))

end FiniteTwirl
