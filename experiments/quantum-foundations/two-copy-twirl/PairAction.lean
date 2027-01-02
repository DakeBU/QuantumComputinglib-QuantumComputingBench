import DoubleLayout

namespace FiniteTwirl
open Matrix FiniteChannel
open scoped ComplexOrder Kronecker

variable {G : Type} [Group G] [Fintype G] {d : Nat}

private theorem tensor_trace (A : Mat d) :
    (tensorSquare A).trace = A.trace * A.trace := by
  rw [← Matrix.trace_kronecker]
  exact finProdFinEquiv.symm.sum_comp (A ⊗ₖ A).diag

theorem pair_representation (U : G →* Mat d) (hu : ∀ g, (U g)ᴴ * U g = 1) :
    ∃ V : G →* Mat (d * d), (∀ g, V g = tensorSquare (U g)) ∧
      (∀ g, (V g)ᴴ * V g = 1) ∧ characterMass V / Fintype.card G = fourthMoment U := by
  let V : G →* Mat (d * d) := {
    toFun := fun g => tensorSquare (U g)
    map_one' := by
      rw [map_one, tensorSquare, one_kronecker_one, submatrix_one_equiv]
    map_mul' := by
      intro g h
      simp only [map_mul, tensorSquare, mul_kronecker_mul, submatrix_mul_equiv]
  }
  refine ⟨V, fun _ => rfl, ?_, ?_⟩
  · intro g
    change (tensorSquare (U g))ᴴ * tensorSquare (U g) = 1
    simp only [tensorSquare, conjTranspose_submatrix, conjTranspose_kronecker,
      submatrix_mul_equiv, ← mul_kronecker_mul, hu, one_kronecker_one, submatrix_one_equiv]
  · unfold characterMass fourthMoment
    congr 1
    refine Finset.sum_congr rfl fun g _ => ?_
    change ‖(tensorSquare (U g)).trace‖ ^ 2 = _
    rw [tensor_trace, norm_mul, ← sq, ← pow_mul]

end FiniteTwirl
