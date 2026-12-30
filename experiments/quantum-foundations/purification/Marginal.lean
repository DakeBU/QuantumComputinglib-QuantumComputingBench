import MarginalBase

/-! Partial trace in the system-first convention. -/

namespace QITMarginal
open scoped ComplexOrder Kronecker
open Matrix

theorem trace_traceRight {D R : Type*} [Fintype D] [Fintype R]
    (X : Matrix (D × R) (D × R) ℂ) : (traceRight X).trace = X.trace := by
  simp only [Matrix.trace, diag_apply, traceRight, of_apply, Fintype.sum_prod_type]

theorem positive_traceRight {D R : Type*} [Fintype R]
    (X : Matrix (D × R) (D × R) ℂ) (hp : X.PosSemidef) : (traceRight X).PosSemidef := by
  have h : traceRight X = ∑ k : R, X.submatrix (fun i => (i, k)) (fun i => (i, k)) := by
    ext i j
    simp only [traceRight, of_apply, Matrix.sum_apply, submatrix_apply]
  rw [h]
  exact Matrix.posSemidef_sum _ fun k _ => hp.submatrix (fun i => (i, k))

theorem test_local {D R : Type*} [Fintype D] [Fintype R] [DecidableEq R]
    (X : Matrix (D × R) (D × R) ℂ) (M : Matrix D D ℂ) :
    (X * (M ⊗ₖ (1 : Matrix R R ℂ))).trace = (traceRight X * M).trace := by
  simp only [Matrix.trace, diag_apply, Matrix.mul_apply, Fintype.sum_prod_type,
    kronecker_apply, one_apply, traceRight, of_apply]
  refine Finset.sum_congr rfl fun i _ => ?_
  rw [Finset.sum_comm]
  refine Finset.sum_congr rfl fun j _ => ?_
  rw [Finset.sum_mul]
  refine Finset.sum_congr rfl fun k _ => ?_
  simp

theorem characterize {D R : Type*} [Fintype D] [DecidableEq D]
    [Fintype R] [DecidableEq R] (X : Matrix (D × R) (D × R) ℂ) (Y : Matrix D D ℂ) :
    Y = traceRight X ↔ ∀ M : Matrix D D ℂ,
      (X * (M ⊗ₖ (1 : Matrix R R ℂ))).trace = (Y * M).trace := by
  rw [Matrix.ext_iff_trace_mul_right]
  simp_rw [test_local]
  exact forall_congr' fun _ => eq_comm

theorem traceRight_outer {D R : Type*} [Fintype R] (ψ : D × R → ℂ) :
    let C : Matrix D R ℂ := Matrix.of fun i k => ψ (i, k)
    traceRight (Matrix.vecMulVec ψ (star ψ)) = C * Cᴴ := by
  intro C
  ext i j
  simp only [traceRight, C, of_apply, vecMulVec_apply, Pi.star_apply, Matrix.mul_apply,
    conjTranspose_apply]

end QITMarginal
