import DoubleLayout

namespace FiniteTwirl
open Matrix FiniteChannel
open scoped ComplexOrder Kronecker

variable {d : Nat}

theorem exchange_commutes (A : Mat d) :
    tensorSquare A * exchange d = exchange d * tensorSquare A := by
  let e : Fin d × Fin d ≃ Fin (d * d) := finProdFinEquiv
  ext p q
  have col (i : Fin (d * d)) :
      exchange d i q = if i = e (e.symm q).swap then 1 else 0 := by
    change (if e.symm i = (e.symm q).swap then (1 : ℂ) else 0) = _
    simp only [e.symm_apply_eq]
  have row (j : Fin (d * d)) :
      exchange d p j = if e (e.symm p).swap = j then 1 else 0 := by
    change (if e.symm p = (e.symm j).swap then (1 : ℂ) else 0) = _
    simp only [← Prod.swap_eq_iff_eq_swap, e.eq_symm_apply]
  rw [Matrix.mul_apply, Matrix.mul_apply]
  simp only [col, row, mul_ite, ite_mul, mul_one, one_mul, mul_zero, zero_mul,
    Finset.sum_ite_eq, Finset.sum_ite_eq', Finset.mem_univ, if_true]
  simp only [tensorSquare, submatrix_apply, e, Equiv.symm_apply_apply, kroneckerMap_apply,
    Prod.fst_swap, Prod.snd_swap, mul_comm]

theorem pair_dimension (hd : 1 < d) :
    Module.finrank ℂ (pairSpan d) = 2 := by
  let i : Fin d := ⟨0, Nat.zero_lt_of_lt hd⟩
  let j : Fin d := ⟨1, hd⟩
  have ne : i ≠ j := fun eq => Nat.zero_ne_one (congrArg Fin.val eq)
  let p := finProdFinEquiv (i, j)
  let q := finProdFinEquiv (j, i)
  have li : LinearIndependent ℂ ![(1 : Mat (d * d)), exchange d] := by
    rw [linearIndependent_fin2]
    change exchange d ≠ 0 ∧ ∀ a : ℂ, a • exchange d ≠ (1 : Mat (d * d))
    constructor
    · intro h
      have entry := congrFun (congrFun h p) q
      simp only [exchange, Matrix.of_apply, p, q, Equiv.symm_apply_apply] at entry
      simp at entry
    · intro a h
      have entry := congrFun (congrFun h p) p
      simp only [exchange, Matrix.smul_apply, Matrix.of_apply, p, Equiv.symm_apply_apply] at entry
      simp [ne] at entry
  have h := finrank_span_eq_card li
  rw [Matrix.range_cons_cons_empty, Fintype.card_fin] at h
  exact h

end FiniteTwirl
