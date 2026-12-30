import MixedInstrument
import Mathlib.LinearAlgebra.Matrix.Kronecker

/-! Extend each branch by an arbitrary finite spectator. -/

namespace QITInstrument

open scoped Kronecker ComplexOrder

variable {I A D F R : Type*} [Fintype A]
  (K : I → A → Matrix F D ℂ)

noncomputable def extended (R : Type*) [DecidableEq R] (i : I) (a : A) :
    Matrix (F × R) (D × R) ℂ := K i a ⊗ₖ (1 : Matrix R R ℂ)

private theorem sum_tensor {T : Type*} (x : A → Matrix T T ℂ) (S : Matrix R R ℂ) :
    (∑ a, x a ⊗ₖ S) = (∑ a, x a) ⊗ₖ S := by
  ext ⟨u, j⟩ ⟨v, k⟩
  simp only [Matrix.sum_apply, Matrix.kronecker_apply, Finset.sum_mul]

variable [Fintype R] [DecidableEq R]

theorem extended_product [Fintype D] (ρ : Matrix D D ℂ) (σ : Matrix R R ℂ) (i : I) :
    branch (extended K R) (ρ ⊗ₖ σ) i = branch K ρ i ⊗ₖ σ := by
  simp only [branch, extended, Matrix.conjTranspose_kronecker, Matrix.conjTranspose_one,
    ← Matrix.mul_kronecker_mul, Matrix.one_mul, Matrix.mul_one, sum_tensor]

variable [Fintype F]

theorem extended_effect (i : I) :
    effect (extended K R) i = effect K i ⊗ₖ (1 : Matrix R R ℂ) := by
  simp only [effect, extended, Matrix.conjTranspose_kronecker, Matrix.conjTranspose_one,
    ← Matrix.mul_kronecker_mul, Matrix.one_mul, sum_tensor]

variable [Fintype I] [DecidableEq D]

theorem extended_complete (hK : ∑ i, effect K i = 1) :
    ∑ i, effect (extended K R) i = 1 := by
  simp_rw [extended_effect]
  rw [sum_tensor, hK, Matrix.one_kronecker_one]

/-- Positivity holds on the entire joint cone, without a product-input premise. -/
theorem extended_instrument [Fintype D] (hK : ∑ i, effect K i = 1)
    (X : Matrix (D × R) (D × R) ℂ) (hX : X.PosSemidef) :
    (∀ i, (branch (extended K R) X i).PosSemidef) ∧
    (∑ i, branch (extended K R) X i).trace = X.trace :=
  ⟨branch_positive _ X hX, discard_trace _ X (extended_complete K hK)⟩

end QITInstrument
