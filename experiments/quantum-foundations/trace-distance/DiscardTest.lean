import GapMetric
import Decision

/-! The trace channel erases a bit which was perfectly distinguishable. -/

namespace StateTesting
open Matrix FiniteChannel
open scoped ComplexOrder

variable {d f : Nat}

noncomputable def forget (d : Nat) : Process d 1 where
  toFun X := X.trace • (1 : Mat 1)
  map_add' X Y := by rw [trace_add, add_smul]
  map_smul' c X := by rw [trace_smul, RingHom.id_apply, smul_assoc]

theorem forget_channel (d : Nat) : CP (forget d) ∧ TP (forget d) := by
  have h : choi (forget d) = 1 := by
    ext ⟨u,i⟩ ⟨v,j⟩
    change ((Matrix.single i j (1 : ℂ)).trace • (1 : Mat 1)) u v = _
    have uv : u = v := Subsingleton.elim _ _
    subst v
    by_cases h : j = i
    · subst j
      simp [Matrix.trace]
    · simp [Matrix.trace, one_apply, Ne.symm h]
  refine ⟨(cp_iff _).mpr (by rw [h]; exact PosSemidef.one), ?_⟩
  intro X
  change (X.trace • (1 : Mat 1)).trace = _
  simp [Matrix.trace]

theorem forget_states {ρ σ : Mat d} (tρ : ρ.trace = 1) (tσ : σ.trace = 1) :
    forget d ρ = forget d σ := by
  change ρ.trace • (1 : Mat 1) = σ.trace • (1 : Mat 1)
  rw [tρ, tσ]

theorem strict_loss :
    ∃ ρ σ : Mat 2, ρ.PosSemidef ∧ σ.PosSemidef ∧ ρ.trace = 1 ∧ σ.trace = 1 ∧
      gap ρ σ = 1 ∧ CP (forget 2) ∧ TP (forget 2) ∧
      gap (forget 2 ρ) (forget 2 σ) = 0 := by
  let ρ : Mat 2 := diagonal (fun i => if i = 0 then 1 else 0)
  let σ : Mat 2 := diagonal (fun i => if i = 0 then 0 else 1)
  have hp : ρ.PosSemidef := posSemidef_diagonal_iff.mpr (by intro i; split <;> simp)
  have hn : σ.PosSemidef := posSemidef_diagonal_iff.mpr (by intro i; split <;> simp)
  have tr : ρ.trace = 1 := by simp [ρ, trace_diagonal]
  have ts : σ.trace = 1 := by simp [σ, trace_diagonal, Fin.sum_univ_two]
  have ht : IsTest ρ := by
    refine ⟨hp, ?_⟩
    unfold ρ
    rw [← diagonal_one, diagonal_sub]
    exact posSemidef_diagonal_iff.mpr (by intro i; split <;> simp)
  obtain ⟨hc, htp⟩ := forget_channel 2
  refine ⟨ρ, σ, hp, hn, tr, ts, ?_, hc, htp, ?_⟩
  · refine le_antisymm (state_bounds hp hn tr ts).2 ?_
    have test := (gap_test hp.isHermitian hn.isHermitian (tr.trans ts.symm)).1 ρ ht
    simpa [gain, ρ, σ, diagonal_mul_diagonal, trace_diagonal, Fin.sum_univ_two] using test
  · have h := (channel_positive hc htp ρ hp).isHermitian
    rw [← forget_states tr ts]
    exact (gap_zero_iff h h).mpr rfl

theorem no_empty_state (ρ : Mat 0) : ρ.trace ≠ 1 := by simp [Matrix.trace]

end StateTesting
