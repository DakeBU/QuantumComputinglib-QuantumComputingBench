import TransposeLayout

namespace FiniteTwirl
open Matrix FiniteChannel
open scoped ComplexOrder Kronecker

variable {d : Nat}

theorem transpose_exchange (d : ℕ) :
    rightTranspose d (exchange d) = twinMatrix d := by
  ext p q
  simp only [rightTranspose, exchange, Matrix.of_apply, Equiv.symm_apply_apply,
    Prod.swap_prod_mk, Prod.mk.injEq, twinMatrix, vecMulVec_apply, Pi.star_apply, twinKet]
  split_ifs <;> simp_all [eq_comm]

theorem transpose_pairing (X Y : Mat (d * d)) :
    (rightTranspose d X * Y).trace = (X * rightTranspose d Y).trace := by
  have trace_mul (A B : Mat (d * d)) :
      (A * B).trace = ∑ p : Fin (d * d) × Fin (d * d), A p.1 p.2 * B p.2 p.1 := by
    rw [Fintype.sum_prod_type]
    rfl
  let e : Fin d × Fin d ≃ Fin (d * d) := finProdFinEquiv
  let switch := fun p : Fin (d * d) × Fin (d * d) =>
    (e ((e.symm p.1).1, (e.symm p.2).2), e ((e.symm p.2).1, (e.symm p.1).2))
  have invol : Function.Involutive switch := by
    intro p
    simp [switch]
  rw [trace_mul, trace_mul]
  refine Fintype.sum_equiv (invol.toPerm switch) _ _ fun p => ?_
  change X (switch p).1 (switch p).2 * Y p.2 p.1 =
    X (switch p).1 (switch p).2 * Y (switch (switch p)).2 (switch (switch p)).1
  rw [invol p]

end FiniteTwirl
