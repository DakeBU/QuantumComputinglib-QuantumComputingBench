import ChannelEquivalences

/-! Ordinary positivity, a two-dimensional minimum and the empty family. -/

namespace FiniteChannel
open Matrix QITInstrument QITMarginal
open scoped ComplexOrder Kronecker

variable {d f r : Nat}

/-- Transpose preserves the cone and trace, but an entangled reference detects it. -/
theorem transpose_obstruction :
    let Φ : Process 2 2 := (Matrix.transposeLinearEquiv _ _ ℂ ℂ).toLinearMap
    (∀ X : Mat 2, X.PosSemidef → (Φ X).PosSemidef) ∧ TP Φ ∧ ¬ CP Φ := by
  intro Φ
  refine ⟨fun _ h => h.transpose, fun X => Matrix.trace_transpose X, ?_⟩
  intro h
  let v : Fin 2 × Fin 2 → ℂ :=
    fun p => if p = (0,1) then 1 else if p = (1,0) then -1 else 0
  have bad : star v ⬝ᵥ (choi Φ *ᵥ v) = -2 := by
    have e (u i a j : Fin 2) :
        choi Φ (u,i) (a,j) = if i = a ∧ j = u then 1 else 0 :=
      Matrix.single_apply i j 1 a u
    norm_num [dotProduct, Matrix.mulVec, Fintype.sum_prod_type, Fin.sum_univ_two, v, e]
  have hn := ((cp_iff Φ).mp h).dotProduct_mulVec_nonneg v
  rw [bad] at hn
  norm_num at hn

/-- Discard a scalar input and prepare the maximally mixed qubit. -/
noncomputable def mixed : Process 1 2 where
  toFun X := X 0 0 • ((2 : ℂ)⁻¹ • (1 : Mat 2))
  map_add' X Y := by simp only [Matrix.add_apply, add_smul]
  map_smul' c X := by simp only [Matrix.smul_apply, RingHom.id_apply, smul_eq_mul, mul_smul]

theorem mixed_rank :
    CP mixed ∧ TP mixed ∧ (choi mixed).rank = 2 := by
  have e : choi mixed = (2 : ℂ)⁻¹ • (1 : Matrix (Fin 2 × Fin 1) (Fin 2 × Fin 1) ℂ) := by
    ext ⟨u,i⟩ ⟨v,j⟩
    have hi : i = 0 := Subsingleton.elim _ _
    have hj : j = 0 := Subsingleton.elim _ _
    subst i j
    change ((Matrix.single (0 : Fin 1) (0 : Fin 1) (1 : ℂ)) 0 0 •
      ((2 : ℂ)⁻¹ • (1 : Mat 2))) u v = _
    simp [Matrix.one_apply]
  refine ⟨(cp_iff _).mpr ?_, ?_, ?_⟩
  · rw [e]
    apply Matrix.PosSemidef.one.smul
    have h : 0 ≤ ((2 : ℝ)⁻¹ : ℝ) := by norm_num
    simpa only [Complex.ofReal_inv, Complex.ofReal_ofNat] using Complex.zero_le_real.mpr h
  · intro X
    change (X 0 0 • ((2 : ℂ)⁻¹ • (1 : Mat 2))).trace = _
    simp [Matrix.trace]
    ring
  · rw [e, rank_smul_of_mem_nonZeroDivisors _
      (mem_nonZeroDivisors_of_ne_zero (by norm_num)), Matrix.rank_one]
    simp

theorem environment_threshold (r : Nat) :
    (∃ V : Lift 1 2 r, Vᴴ * V = 1 ∧ Realizes mixed V) ↔ 2 ≤ r := by
  obtain ⟨hp, ht, hr⟩ := mixed_rank
  rw [channel_iff, ← cp_iff, ← tp_iff, hr, and_iff_right hp, and_iff_right ht]

theorem empty_iff (Φ : Process d f) :
    (∃ K : Family d f 0, Represents Φ K) ↔ Φ = 0 := by
  constructor
  · rintro ⟨K,h⟩
    apply LinearMap.ext
    intro X
    simpa [branch] using h X
  · rintro rfl
    exact ⟨0, fun X => by simp [branch]⟩

end FiniteChannel
