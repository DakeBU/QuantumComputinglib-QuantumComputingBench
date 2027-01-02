import QuantumBlockEncoding.RealIsometryCompletion

open scoped BigOperators

set_option linter.unusedVariables false

theorem qcb_step_dimension : ∀ (N r : ℕ) (V : Matrix (Fin N) (Fin r) ℝ), V.transpose * V = 1 → r ≤ N := by
  intro N r V hV
  have hinj : Function.Injective V.mulVecLin := by
    apply Function.LeftInverse.injective (g := V.transpose.mulVecLin)
    intro x
    simp only [Matrix.mulVecLin_apply, Matrix.mulVec_mulVec, hV, Matrix.one_mulVec]
  simpa using LinearMap.finrank_le_finrank_of_injective hinj

theorem qcb_step_vacancies : ∀ (N r : ℕ) (e : Fin r ↪ Fin N), (Finset.univ \ Finset.univ.image e).card = N - r := by
  intro N r e
  rw [Finset.card_sdiff_of_subset (Finset.subset_univ _),
    Finset.card_image_of_injective _ e.injective, Finset.card_univ, Finset.card_univ,
    Fintype.card_fin, Fintype.card_fin]

theorem qcb_step_placement : ∀ (N r : ℕ) (e : Fin r ↪ Fin N), ((∃ j : Fin N, ∀ i, e i ≠ j) ↔ r < N) ∧ (r = N → Function.Surjective e) := by
  intro N r e
  have spare : (∃ j : Fin N, ∀ i, e i ≠ j) ↔ r < N := by
    rw [← tsub_pos_iff_lt, ← qcb_step_vacancies N r e, Finset.card_pos]
    simp [Finset.Nonempty]
  refine ⟨spare, ?_⟩
  intro heq j
  by_contra hmiss
  exact (Nat.ne_of_lt (spare.mp ⟨j, fun i hi => hmiss ⟨i, hi⟩⟩)) heq

theorem qcb_step_root : (∀ (N r : ℕ) (V : Matrix (Fin N) (Fin r) ℝ), V.transpose * V = 1 → r ≤ N) ∧ (∀ (N r : ℕ) (e : Fin r ↪ Fin N), ((∃ j : Fin N, ∀ i, e i ≠ j) ↔ r < N) ∧ (r = N → Function.Surjective e)) := by
  exact ⟨qcb_step_dimension, qcb_step_placement⟩
