import ReferenceBudget

/-! The identity and a qubit channel with three traceless Kraus operators. -/

namespace ChannelTesting
open Matrix FiniteChannel QITInstrument QITMarginal
open scoped ComplexOrder Kronecker

noncomputable def qubitErrors : Family 2 2 3 :=
  ![!![3 / 5, 0; 0, -(3 / 5)], !![0, 4 / 5; 0, 0], !![0, 0; 4 / 5, 0]]

noncomputable def qubitNoise : Process 2 2 where
  toFun X := branch (fun _ : Unit => qubitErrors) X ()
  map_add' X Y := by simp only [branch, Matrix.mul_add, Matrix.add_mul, Finset.sum_add_distrib]
  map_smul' c X := by
    simp only [branch, Matrix.mul_smul, Matrix.smul_mul, Finset.smul_sum, RingHom.id_apply]

private theorem qubitErrors_complete : effect (fun _ : Unit => qubitErrors) () = 1 := by
  ext i j
  fin_cases i <;> fin_cases j <;>
    norm_num [effect, Fin.sum_univ_three, qubitErrors, Matrix.mul_apply, Fin.sum_univ_two,
      Complex.star_def, map_ofNat, Matrix.cons_val_two, Matrix.one_apply]

/-- The diagonal Kraus operator forces equal populations, and the two
matrix units force both off-diagonal entries to vanish. -/
private theorem unique_marginal (ρ : Mat 2) :
    ρ.trace = 1 ∧ Vanishes (fun _ : Fin 1 => 1) qubitErrors ρ ↔
      ρ = (2 : ℂ)⁻¹ • (1 : Mat 2) := by
  constructor
  · rintro ⟨ht, h⟩
    have hz := h 0 0
    have h01 := h 0 1
    have h10 := h 0 2
    norm_num [qubitErrors, Matrix.cons_val_two, trace_fin_two, Matrix.mul_apply, Fin.sum_univ_two]
      at ht hz h01 h10
    ext i j
    fin_cases i <;> fin_cases j <;> norm_num [Matrix.one_apply]
    · linear_combination ht / 2 + 5 * hz / 6
    · exact h10
    · exact h01
    · linear_combination ht / 2 - 5 * hz / 6
  · rintro rfl
    refine ⟨by norm_num [trace_smul], ?_⟩
    intro i j
    fin_cases j <;> norm_num [qubitErrors, Matrix.smul_mul, trace_smul, trace_fin_two]

private theorem qubit_data :
    Represents (LinearMap.id : Process 2 2) (fun _ : Fin 1 => 1) ∧
    Represents qubitNoise qubitErrors ∧ TP (LinearMap.id : Process 2 2) ∧ TP qubitNoise := by
  have hk : Represents (LinearMap.id : Process 2 2) (fun _ : Fin 1 => 1) := by
    intro X
    simp [branch]
  have hl : Represents qubitNoise qubitErrors := fun _ => rfl
  have ht : TP (LinearMap.id : Process 2 2) := fun _ => rfl
  have hu : TP qubitNoise := (tp_effect hl).mpr qubitErrors_complete
  exact ⟨hk, hl, ht, hu⟩

theorem qubit_threshold :
    CP (LinearMap.id : Process 2 2) ∧ TP (LinearMap.id : Process 2 2) ∧
    CP qubitNoise ∧ TP qubitNoise ∧
      ∀ r, Feasible LinearMap.id qubitNoise r ↔ 2 ≤ r := by
  obtain ⟨hk, hl, ht, hu⟩ := qubit_data
  let τ := (2 : ℂ)⁻¹ • (1 : Mat 2)
  have hτ : τ.PosSemidef :=
    PosSemidef.one.smul (by norm_num [Complex.nonneg_iff] : 0 ≤ (2 : ℂ)⁻¹)
  have hr : τ.rank = 2 := by
    unfold τ
    rw [rank_smul_of_mem_nonZeroDivisors _
      (mem_nonZeroDivisors_of_ne_zero (by norm_num)), rank_one, Fintype.card_fin]
  refine ⟨represents_cp hk, ht, represents_cp hl, hu, ?_⟩
  intro r
  rw [dimension_iff hk hl ht hu r]
  constructor
  · rintro ⟨ρ, _, htr, hle, hv⟩
    have he : ρ = τ := (unique_marginal ρ).mp ⟨htr,hv⟩
    rwa [he, hr] at hle
  · intro h
    obtain ⟨htr, hv⟩ := (unique_marginal τ).mpr rfl
    exact ⟨τ, hτ, htr, hr.le.trans h, hv⟩

theorem qubit_separation :
    ∃ Φ Ψ : Process 2 2, CP Φ ∧ TP Φ ∧ CP Ψ ∧ TP Ψ ∧
      Feasible Φ Ψ 2 ∧ ¬ Feasible Φ Ψ 1 := by
  obtain ⟨hp, ht, hq, hu, h⟩ := qubit_threshold
  exact ⟨LinearMap.id, qubitNoise, hp, ht, hq, hu, (h 2).mpr le_rfl,
    fun p => (by decide : ¬ (2 ≤ 1)) ((h 1).mp p)⟩

/-- A mixed input can have the right marginal but the wrong cross terms. -/
theorem same_marginal :
    ∃ (X : Joint 2 2) (ψ : Fin 2 × Fin 2 → ℂ),
      X.PosSemidef ∧ X.trace = 1 ∧ star ψ ⬝ᵥ ψ = 1 ∧
      traceRight X = traceRight (vecMulVec ψ (star ψ)) ∧
      Perfect LinearMap.id qubitNoise (vecMulVec ψ (star ψ)) ∧
      ¬ Perfect LinearMap.id qubitNoise X := by
  obtain ⟨hk, hl, ht, hu⟩ := qubit_data
  let C : Joint 2 2 := (2 : ℂ)⁻¹ • (1 : Joint 2 2)
  let X := C * Cᴴ
  have x : X = (4 : ℂ)⁻¹ • (1 : Joint 2 2) := by
    unfold X C
    rw [conjTranspose_smul, conjTranspose_one, Matrix.smul_mul, Matrix.mul_smul, one_mul,
        smul_smul]
    norm_num [Complex.star_def]
  have hx : X.PosSemidef := posSemidef_self_mul_conjTranspose C
  have tx : X.trace = 1 := by rw [x, trace_smul, trace_one]; norm_num
  have red : traceRight X = (2 : ℂ)⁻¹ • (1 : Mat 2) := by
    rw [x]
    ext i j
    by_cases hij : i = j <;> norm_num [traceRight, Matrix.one_apply, hij, Fin.sum_univ_two]
  obtain ⟨tρ, hv⟩ := (unique_marginal _).mpr red
  obtain ⟨ψ,hψ,hred⟩ := (purification_iff (r := 2) _ (positive_traceRight X hx)
    tρ).mpr (rank_le_width _)
  refine ⟨X, ψ, hx, tx, hψ, hred.symm, (pure_iff hk hl ht hu hψ).mpr ?_, ?_⟩
  · rwa [hred]
  · intro perfect
    have z := (factor_iff hk hl ht hu C tx).mp perfect 0 0
    have entry := congrArg (fun M : Joint 2 2 => M (0,0) (0,0)) z
    norm_num [C, conjTranspose_smul, Matrix.smul_mul, Matrix.mul_smul,
      Complex.star_def, kronecker_apply, qubitErrors] at entry

end ChannelTesting
