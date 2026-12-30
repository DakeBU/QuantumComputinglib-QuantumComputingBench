import NoLoss

/-! A nonzero trace distance can survive while simultaneous recovery fails. -/

namespace StateTesting
open Matrix FiniteChannel
open scoped MatrixOrder ComplexOrder

variable {d f : Nat}

noncomputable def dephase (d : Nat) : Process d d where
  toFun X := diagonal (fun i => X i i)
  map_add' X Y := by ext i j; by_cases h : i = j <;> simp [h]
  map_smul' c X := by ext i j; by_cases h : i = j <;> simp [h]

theorem dephase_channel (d : Nat) : CP (dephase d) ∧ TP (dephase d) := by
  have h : choi (dephase d) =
      diagonal (fun i => if i.1 = i.2 then (1 : ℂ) else 0) := by
    ext ⟨a,i⟩ ⟨b,j⟩
    change (diagonal (fun k => Matrix.single i j (1 : ℂ) k k)) a b = _
    by_cases hab : a = b
    · subst b
      by_cases hai : a = i
      · subst i
        simp [diagonal_apply, Matrix.single_apply, eq_comm]
      · simp [diagonal_apply, Matrix.single_apply, hai, Ne.symm hai]
    · simp [hab]
  refine ⟨(cp_iff _).mpr ?_, ?_⟩
  · rw [h]
    exact posSemidef_diagonal_iff.mpr (by intro i; split <;> simp)
  · intro X
    exact trace_diagonal _

private noncomputable def basisPart (k : Fin 2) : Mat 2 :=
  diagonal (fun i => if i = k then (1 : ℂ) / 2 else 0)

private noncomputable def shared : Mat 2 :=
  (1 / 4 : ℝ) • vecMulVec (fun _ => (1 : ℂ)) (star (fun _ => (1 : ℂ)))

private theorem part_pos (k : Fin 2) : (basisPart k).PosSemidef := by
  apply posSemidef_diagonal_iff.mpr
  intro i
  split
  · exact Complex.nonneg_iff.mpr (by norm_num)
  · exact le_rfl

private theorem shared_pos : shared.PosSemidef :=
  (posSemidef_vecMulVec_self_star _).smul (by norm_num : (0 : ℝ) ≤ 1 / 4)

private theorem part_trace (k : Fin 2) : (basisPart k).trace = 1 / 2 := by
  simp [basisPart, trace_diagonal]

private theorem state_trace (k : Fin 2) : (shared + basisPart k).trace = 1 := by
  rw [trace_add, part_trace]
  norm_num [shared, Matrix.trace, Fin.sum_univ_two, vecMulVec, Complex.real_smul]

private theorem no_return :
    ¬ ∃ R : Process 2 2, (∀ X, X.PosSemidef → (R X).PosSemidef) ∧
      R (dephase 2 (shared + basisPart 0)) = shared + basisPart 0 ∧
      R (dephase 2 (shared + basisPart 1)) = shared + basisPart 1 := by
  rintro ⟨R, pos, h0, h1⟩
  have comb : (3 : ℂ) • dephase 2 (shared + basisPart 0) -
      dephase 2 (shared + basisPart 1) = (4 : ℝ) • basisPart 0 := by
    ext i j
    fin_cases i <;> fin_cases j <;>
      norm_num [dephase, shared, basisPart, vecMulVec, Complex.real_smul, diagonal_apply]
  have hp := pos _ ((part_pos 0).smul (by norm_num : (0 : ℝ) ≤ 4))
  rw [← comb, map_sub, map_smul, h0, h1] at hp
  have hdet := (Complex.nonneg_iff.mp hp.det_nonneg).1
  norm_num [det_fin_two, shared, basisPart, vecMulVec, Complex.real_smul, diagonal_apply] at hdet

theorem preserved_without_recovery :
    ∃ (ρ σ : Mat 2) (Φ : Process 2 2),
      ρ.PosSemidef ∧ σ.PosSemidef ∧ ρ.trace = 1 ∧ σ.trace = 1 ∧
      CP Φ ∧ TP Φ ∧ gap ρ σ = 1 / 2 ∧ gap (Φ ρ) (Φ σ) = gap ρ σ ∧
      Φ ρ * Φ σ ≠ 0 ∧
      ¬ ∃ R : Process 2 2, (∀ X, X.PosSemidef → (R X).PosSemidef) ∧
        R (Φ ρ) = ρ ∧ R (Φ σ) = σ := by
  let ρ := shared + basisPart 0
  let σ := shared + basisPart 1
  have dif : ρ - σ = basisPart 0 - basisPart 1 := add_sub_add_left_eq_sub _ _ _
  obtain ⟨hc,ht⟩ := dephase_channel 2
  refine ⟨ρ,σ,dephase 2,shared_pos.add (part_pos 0),shared_pos.add (part_pos 1),
    state_trace 0,state_trace 1,hc,ht,?_,?_,?_,no_return⟩
  · have orth : basisPart 0 * basisPart 1 = 0 := by
      rw [basisPart, basisPart, diagonal_mul_diagonal]
      ext i j
      fin_cases i <;> fin_cases j <;> simp
    rw [gap, dif, (mass_add_iff (part_pos 0) (part_pos 1)).mpr orth, part_trace, part_trace]
    norm_num
  · have fixed (i : Fin 2) : dephase 2 (basisPart i) = basisPart i := by
      simp [dephase, basisPart]
    rw [gap, gap, ← map_sub, dif, map_sub, fixed, fixed]
  · intro h
    have hh := congrArg (fun M : Mat 2 => M 0 0) h
    norm_num [Matrix.mul_apply, Fin.sum_univ_two, ρ, σ, dephase, shared, basisPart,
      vecMulVec, Complex.real_smul, diagonal_apply] at hh

end StateTesting
