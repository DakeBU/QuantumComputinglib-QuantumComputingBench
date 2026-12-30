import ParallelIndex

/-! The right gate prepares the ket and the left adjoint supplies the bra. -/

namespace ParallelBlock
open Matrix QuantumBlockEncoding.BlockEncodingClassics QITInstrument
open QuantumBlockEncoding.Robin.ComplexLCU QITMarginal
open scoped Kronecker ComplexOrder

private theorem address_apply {d r : Nat} (z : Fin d × Fin r) (i : Fin d) :
    address d r (z,i) = productIndex (slot z) i := pair_index (slot z) i

theorem sandwich_block {d r : Nat} (P Q : Prep d r) (z w : Fin d × Fin r) :
    signalKraus (sandwich P Q) (slot z) (slot w) =
      traceRight (vecMulVec (prepared Q z) (star (prepared P w))) := by
  ext i j
  simp only [signalKraus, of_apply, sandwich, ← address_apply, coe_reindexAlgEquiv,
    reindex_apply, submatrix_apply, Equiv.symm_apply_apply]
  rw [Matrix.mul_apply, Fintype.sum_prod_type]
  simp only [equivPermutationMatrix_mul_apply, exchange, Equiv.coe_fn_symm_mk,
    kronecker_apply, conjTranspose_apply, Matrix.one_apply, Fintype.sum_prod_type]
  simp [traceRight, prepared, vecMulVec_apply, mul_comm]

theorem sandwich_unitary {d r : Nat} (P Q : Prep d r)
    (hp : P ∈ Matrix.unitaryGroup _ ℂ) (hq : Q ∈ Matrix.unitaryGroup _ ℂ) :
    sandwich P Q ∈ Matrix.unitaryGroup _ ℂ := by
  have hs : Pᴴ ∈ Matrix.unitaryGroup _ ℂ := by
    apply Matrix.mem_unitaryGroup_iff'.mpr
    rw [← Matrix.star_eq_conjTranspose, star_star]
    exact hp.2
  have he : (1 : Sq d) ∈ Matrix.unitaryGroup _ ℂ := (Matrix.unitaryGroup _ ℂ).one_mem
  apply reindex_unitary
  exact (Matrix.unitaryGroup _ ℂ).mul_mem (Matrix.kronecker_mem_unitary hs he)
    ((Matrix.unitaryGroup _ ℂ).mul_mem (equivPermutationMatrix_unitary (exchange d r))
      (Matrix.kronecker_mem_unitary hq he))

end ParallelBlock
