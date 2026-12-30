import SignalLayout
import QuantumBlockEncoding.Robin.ComplexLCU

/-! Two separate signal registers, with the system coordinate last. -/

namespace SignalProduct

open QuantumBlockEncoding.BlockEncodingClassics QITInstrument
open QuantumBlockEncoding.Robin.ComplexLCU

private theorem pair_index {s d : Nat} (x : Fin s) (i : Fin d) :
    finProdFinEquiv (x, i) = productIndex x i := by
  apply Fin.ext
  change i.val + d * x.val = x.val * d + i.val
  ac_rfl

/-- Group the active signal with the system and place the spectator last.
The matrix in this order is a direct sum of identical unitary blocks. -/
private theorem spectator_unitary {n s d t : Nat}
    (e : Fin n ≃ ((Fin s × Fin d) × Fin t))
    (U : Matrix (Fin (s*d)) (Fin (s*d)) ℂ) (hu : U ∈ Matrix.unitaryGroup _ ℂ) :
    (Matrix.of fun i j =>
      if (e i).2 = (e j).2 then
        U (productIndex (e i).1.1 (e i).1.2) (productIndex (e j).1.1 (e j).1.2)
      else 0) ∈ Matrix.unitaryGroup (Fin n) ℂ := by
  let f := e.trans (Equiv.prodCongr finProdFinEquiv (Equiv.refl (Fin t)))
  have h := reindex_unitary f.symm _ (blockDiagonal_unitary (fun _ : Fin t => U) (fun _ => hu))
  convert h using 1
  ext i j
  change _ = if (e i).2 = (e j).2 then
      U (finProdFinEquiv ((e i).1.1, (e i).1.2)) (finProdFinEquiv ((e j).1.1, (e j).1.2))
    else 0
  rw [pair_index, pair_index]
  rfl

theorem separate_unitary {l r d : Nat}
    (U : Matrix (Fin (l*d)) (Fin (l*d)) ℂ) (V : Matrix (Fin (r*d)) (Fin (r*d)) ℂ)
    (hu : U ∈ Matrix.unitaryGroup _ ℂ) (hv : V ∈ Matrix.unitaryGroup _ ℂ) :
    separate U V ∈ Matrix.unitaryGroup _ ℂ := by
  let split := (pack l r d).symm.trans (Equiv.prodAssoc _ _ _)
  let left := (split.trans (Equiv.prodCongr (Equiv.refl _) (Equiv.prodComm _ _))).trans
    (Equiv.prodAssoc _ _ _).symm
  let right := split.trans (Equiv.prodComm _ _)
  exact (Matrix.unitaryGroup _ ℂ).mul_mem
    (spectator_unitary left U hu) (spectator_unitary right V hv)

private theorem pack_index {l r d : Nat} (a : Fin l) (b : Fin r) (i : Fin d) :
    pack l r d ((a, b), i) = productIndex (productIndex a b) i := by
  change finProdFinEquiv (finProdFinEquiv (a, b), i) = _
  rw [pair_index, pair_index]

/-- Each spectator forces its own intermediate signal to stay in the
selected sector. Only the sum over the system coordinate remains. -/
theorem separate_block {l r d : Nat}
    (U : Matrix (Fin (l*d)) (Fin (l*d)) ℂ) (V : Matrix (Fin (r*d)) (Fin (r*d)) ℂ)
    (a : Fin l) (b : Fin r) :
    signalKraus (separate U V) (productIndex a b) (productIndex a b) =
      signalKraus U a a * signalKraus V b b := by
  ext i j
  simp only [signalKraus, Matrix.of_apply, separate, Matrix.mul_apply]
  rw [← pack_index, ← pack_index, ← (pack l r d).sum_comp, Fintype.sum_prod_type]
  simp only [liftLeft, liftRight, Matrix.of_apply, Equiv.symm_apply_apply]
  rw [Finset.sum_eq_single (a, b)]
  · simp
  · rintro ⟨x, y⟩ _ h
    by_cases hx : x = a
    · have hy : b ≠ y := fun h' => h (Prod.ext hx h'.symm)
      simp [hy]
    · simp [hx]
  · simp

end SignalProduct
