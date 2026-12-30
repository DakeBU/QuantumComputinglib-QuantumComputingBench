import ExtendedInstrument
import Marginal

/-! Local operations on correlated joint inputs. -/

namespace QITMarginal
open Matrix QITInstrument
open scoped Kronecker

variable {I A D F R : Type*} [Fintype D] [Fintype F] [Fintype R] [DecidableEq R]

private theorem push_test (B : Matrix F D ℂ) (X : Matrix D D ℂ) (M : Matrix F F ℂ) :
    (B * X * Bᴴ * M).trace = (X * (Bᴴ * M * B)).trace := by
  rw [Matrix.mul_assoc B X, Matrix.mul_assoc B, Matrix.trace_mul_comm B]
  simp only [Matrix.mul_assoc]

private theorem sandwich [DecidableEq F] (B : Matrix F D ℂ) (X : Matrix (D × R) (D × R) ℂ) :
    let C := B ⊗ₖ (1 : Matrix R R ℂ)
    traceRight (C * X * Cᴴ) = B * traceRight X * Bᴴ := by
  intro C
  symm
  apply (characterize _ _).mpr
  intro M
  rw [push_test, push_test, ← test_local X]
  simp only [C, Matrix.conjTranspose_kronecker, Matrix.conjTranspose_one,
    ← Matrix.mul_kronecker_mul, Matrix.one_mul]

variable [Fintype A] (K : I → A → Matrix F D ℂ) (X : Matrix (D × R) (D × R) ℂ)

theorem branch_marginal [DecidableEq F] (i : I) :
    traceRight (branch (extended K R) X i) = branch K (traceRight X) i := by
  unfold branch extended
  rw [show ∀ f : A → Matrix (F × R) (F × R) ℂ, traceRight (∑ a, f a) =
    ∑ a, traceRight (f a) from by
      intro f
      ext j k
      simp only [traceRight, of_apply, Matrix.sum_apply]
      rw [Finset.sum_comm]]
  exact Finset.sum_congr rfl fun a _ => sandwich (K i a) X

theorem weight_marginal [DecidableEq F] (i : I) :
    weight (extended K R) X i = weight K (traceRight X) i := by
  rw [weight, weight, ← branch_marginal, trace_traceRight]

/-- Discarding the outcome preserves every expectation on the reference. -/
theorem no_signalling [Fintype I] [DecidableEq D] [DecidableEq F]
    (hK : ∑ i, effect K i = 1) (M : Matrix R R ℂ) :
    ((∑ i, branch (extended K R) X i) * ((1 : Matrix F F ℂ) ⊗ₖ M)).trace =
    (X * ((1 : Matrix D D ℂ) ⊗ₖ M)).trace := by
  have move (B : Matrix F D ℂ) :
      ((B ⊗ₖ (1 : Matrix R R ℂ)) * X * (B ⊗ₖ (1 : Matrix R R ℂ))ᴴ) *
        ((1 : Matrix F F ℂ) ⊗ₖ M) =
      (B ⊗ₖ (1 : Matrix R R ℂ)) * (X * ((1 : Matrix D D ℂ) ⊗ₖ M)) *
        (B ⊗ₖ (1 : Matrix R R ℂ))ᴴ := by
    simp only [Matrix.mul_assoc, Matrix.conjTranspose_kronecker, Matrix.conjTranspose_one,
      ← Matrix.mul_kronecker_mul, Matrix.one_mul, Matrix.mul_one]
  rw [← discard_trace (extended K R) (X * _) (extended_complete K hK)]
  simp only [branch, extended, Matrix.sum_mul, move]

end QITMarginal
