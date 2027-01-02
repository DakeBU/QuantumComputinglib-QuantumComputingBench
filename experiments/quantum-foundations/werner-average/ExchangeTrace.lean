import WernerLayout

namespace FiniteTwirl
open Matrix FiniteChannel
open scoped ComplexOrder Kronecker

variable {d : Nat}

private theorem swapped_row (X : Mat (d * d)) (p q : Fin (d * d)) :
    (exchange d * X) p q =
      X (finProdFinEquiv ((finProdFinEquiv (m := d) (n := d)).symm p).swap) q := by
  let e : Fin d × Fin d ≃ Fin (d * d) := finProdFinEquiv
  have row (j : Fin (d * d)) :
      exchange d p j = if e (e.symm p).swap = j then 1 else 0 := by
    change (if e.symm p = (e.symm j).swap then (1 : ℂ) else 0) = _
    simp only [← Prod.swap_eq_iff_eq_swap, e.eq_symm_apply]
  rw [Matrix.mul_apply]
  simp only [row, ite_mul, one_mul, zero_mul, Finset.sum_ite_eq, Finset.mem_univ, if_true]
  rfl

private theorem trace_pairs (X : Mat (d * d)) :
    X.trace = ∑ i : Fin d, ∑ j : Fin d, X (finProdFinEquiv (i, j)) (finProdFinEquiv (i, j)) := by
  rw [Matrix.trace, ← (finProdFinEquiv (m := d) (n := d)).sum_comp X.diag, Fintype.sum_prod_type]
  rfl

theorem exchange_laws (d : Nat) :
    exchange d * exchange d = 1 ∧ (exchange d).trace = (d : ℂ) := by
  constructor
  · ext p q
    rw [swapped_row, Matrix.one_apply]
    simp only [exchange, Matrix.of_apply, Equiv.symm_apply_apply]
    simp only [Prod.swap_inj, Equiv.apply_eq_iff_eq]
  · rw [trace_pairs]
    simp only [exchange, Matrix.of_apply, Equiv.symm_apply_apply, Prod.swap_prod_mk, Prod.mk.injEq]
    simp [eq_comm]

theorem product_readout (A B : Mat d) :
    (jointInput A B).trace = A.trace * B.trace ∧
    (exchange d * jointInput A B).trace = (A * B).trace := by
  constructor
  · rw [← Matrix.trace_kronecker]
    exact finProdFinEquiv.symm.sum_comp (A ⊗ₖ B).diag
  · rw [trace_pairs, Finset.sum_comm, Matrix.trace]
    simp only [swapped_row, jointInput, Equiv.symm_apply_apply, Prod.swap_prod_mk,
      submatrix_apply, kroneckerMap_apply, diag_apply]
    simp only [Matrix.mul_apply]

end FiniteTwirl
