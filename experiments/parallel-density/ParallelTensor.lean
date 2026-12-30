import ParallelIndex

/-! Parallel encoders in signal-first order, with independent system registers. -/

namespace ParallelBlock

open Matrix QuantumBlockEncoding.BlockEncodingClassics QITInstrument
open QuantumBlockEncoding.Robin.ComplexLCU QuantumBlockEncoding.QASCChapter9
open scoped Kronecker

theorem parallel_unitary {l d r e : Nat} (U : Sq (l*d)) (V : Sq (r*e))
    (hu : U ∈ Matrix.unitaryGroup _ ℂ) (hv : V ∈ Matrix.unitaryGroup _ ℂ) :
    parallel U V ∈ Matrix.unitaryGroup _ ℂ :=
  reindex_unitary _ _ (Matrix.kronecker_mem_unitary hu hv)

private theorem wires_inverse {l d r e : Nat}
    (a : Fin l) (b : Fin r) (i : Fin d) (j : Fin e) :
    (wires l d r e).symm (productIndex (productIndex a b) (finProdFinEquiv (i, j))) =
      (productIndex a i, productIndex b j) := by
  simp only [← pair_index, wires, Equiv.symm_trans_apply, Equiv.symm_apply_apply,
    Equiv.prodCongr_symm, Equiv.prodCongr_apply, Equiv.prodProdProdComm_symm,
    Equiv.prodProdProdComm_apply, Equiv.symm_symm, Prod.map_apply]

/-- The input pair is (a,b) and the output pair is (c,f). -/
theorem parallel_entry {l d r e : Nat} (U : Sq (l*d)) (V : Sq (r*e))
    (a c : Fin l) (b f : Fin r) :
    signalKraus (parallel U V) (productIndex a b) (productIndex c f) =
      flat (signalKraus U a c) (signalKraus V b f) := by
  ext i j
  obtain ⟨⟨x, y⟩, rfl⟩ := finProdFinEquiv.surjective i
  obtain ⟨⟨z, w⟩, rfl⟩ := finProdFinEquiv.surjective j
  simp only [parallel, flat, signalKraus, Matrix.of_apply, coe_reindexAlgEquiv,
    reindex_apply, submatrix_apply, wires_inverse, Equiv.symm_apply_apply, kronecker_apply]

theorem parallel_scaled {l d r e : Nat} (U : Sq (l*d)) (V : Sq (r*e))
    (a : Fin l) (b : Fin r) (α β : ℝ) :
    ((α * β : ℝ) : ℂ) • signalKraus (parallel U V) (productIndex a b) (productIndex a b) =
      flat ((α : ℂ) • signalKraus U a a) ((β : ℂ) • signalKraus V b b) := by
  rw [parallel_entry]
  ext i j
  obtain ⟨⟨x, y⟩, rfl⟩ := finProdFinEquiv.surjective i
  obtain ⟨⟨z, w⟩, rfl⟩ := finProdFinEquiv.surjective j
  simp only [flat, coe_reindexAlgEquiv, reindex_apply, submatrix_apply,
    Equiv.symm_apply_apply, kronecker_apply, Matrix.smul_apply, smul_eq_mul, Complex.ofReal_mul]
  ring

theorem parallel_output {l d r e : Nat} (U : Sq (l*d)) (V : Sq (r*e))
    (a : Fin l) (b : Fin r) (x : Fin (d*e) → ℂ) :
    cleanOutput (parallel U V) (productIndex a b) x =
      (flat (signalKraus U a a) (signalKraus V b b)).mulVec x := by
  rw [← signal_action, parallel_entry]

/-- U interchanges the two basis states of its second signal sector.
At signal pair (1,2), the transition from system (0,0) to (1,0)
would be read as a change of the second signal without reordering. -/
theorem wrong_order :
    let U : Sq (2*2) := equivPermutationMatrix (Equiv.swap 2 3)
    let V : Sq (3*2) := 1
    let s := productIndex (1 : Fin 2) (2 : Fin 3)
    U ∈ Matrix.unitaryGroup _ ℂ ∧ V ∈ Matrix.unitaryGroup _ ℂ ∧
      signalKraus (d := 2*2) (parallel (l := 2) (d := 2) (r := 3) (e := 2) U V) s s 2 0 = 1 ∧
      signalKraus (d := 2*2) (flat (d := 2*2) (e := 3*2) U V) s s 2 0 = 0 := by
  intro U V s
  refine ⟨equivPermutationMatrix_unitary _, (Matrix.unitaryGroup _ ℂ).one_mem, ?_, ?_⟩
  · dsimp only [s]
    rw [parallel_entry]
    change U 3 2 * V 4 4 = 1
    simp [U, V, equivPermutationMatrix]
  · simp only [signalKraus, Matrix.of_apply, flat, coe_reindexAlgEquiv, reindex_apply,
      submatrix_apply]
    have row : (finProdFinEquiv (m := 2*2) (n := 3*2)).symm
        (@productIndex (2*3) (2*2) s (2 : Fin (2*2))) =
        (3, 4) := by
      dsimp only [s]
      decide
    have col : (finProdFinEquiv (m := 2*2) (n := 3*2)).symm
        (@productIndex (2*3) (2*2) s (0 : Fin (2*2))) =
        (3, 2) := by
      dsimp only [s]
      decide
    rw [row, col, kronecker_apply]
    simp [V, show (4 : Fin (3*2)) ≠ 2 by decide]

end ParallelBlock
