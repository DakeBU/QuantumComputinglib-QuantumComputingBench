import QuantumBlockEncoding.LatticeRotationTree

/- Replay: lake env lean reviews/publication/lattice-reader-correction/ActiveZero.lean
   A positive-norm table may have an active split with a literal zero angle.
   This is a counterexample to the old wording, not to a Lean theorem. -/
open QuantumBlockEncoding RealAmplitudePreparation LatticeRotationTree

example : ∃ f : PrimitiveBasis 2 → ℝ,
    (∀ x, 0 ≤ f x) ∧ 0 < normSq f ∧
    tableAngles 2 f 1 (fun _ => 1) = ExactAngle.rational 0 := by
  classical
  let f : PrimitiveBasis 2 → ℝ := fun x => if x 0 = 0 then 1 else 0
  refine ⟨f, fun x => ?_, ?_, ?_⟩
  · dsimp [f]
    split <;> norm_num
  · apply Finset.sum_pos' (fun x _ => sq_nonneg (f x))
    refine ⟨fun _ => 0, Finset.mem_univ _, ?_⟩
    norm_num [f]
  · have h (v : Fin 2) :
        Fin.snoc (α := fun _ : Fin 2 => Fin 2) (fun _ => 1) v 0 = 1 :=
      Fin.snoc_castSucc (α := fun _ : Fin 2 => Fin 2) v (fun _ => 1) (0 : Fin 1)
    simp [tableAngles, f, h, splitAngle, pairNorm]
