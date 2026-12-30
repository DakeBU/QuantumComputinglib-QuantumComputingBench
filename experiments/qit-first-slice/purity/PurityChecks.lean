import Purity
import SignalInstrument
import Mathlib.Tactic.LinearCombination

/-! Boundary checks and reuse of the conditional signal calculation. -/

open scoped ComplexOrder
open QuantumBlockEncoding.ConcreteSemantics QITFirstSlice

-- Trace one fails in the empty space even before any rank assumption.
example (ρ : FiniteMatrix 0 0 ℂ) :
    ρ ∉ ({A : FiniteMatrix 0 0 ℂ | A.PosSemidef ∧ A.trace = 1} : Set _).extremePoints ℝ := by
  rw [extreme_iff_vector]
  simp [dotProduct]

-- A nonzero rank-one matrix can fail to be a state.
example :
    let A : FiniteMatrix 1 1 ℂ := (2 : ℂ) • 1
    A.rank = 1 ∧
    A ∉ ({X : FiniteMatrix 1 1 ℂ | X.PosSemidef ∧ X.trace = 1} : Set _).extremePoints ℝ := by
  intro A
  constructor
  · rw [show A = (2 : ℂ) • (1 : FiniteMatrix 1 1 ℂ) from rfl,
      Matrix.rank_smul_of_mem_nonZeroDivisors _ (mem_nonZeroDivisors_of_ne_zero (by norm_num)),
      Matrix.rank_one, Fintype.card_fin]
  · intro he
    have t : A.trace = 1 := he.1.2
    norm_num [A, Matrix.trace_smul] at t

-- The maximally mixed qubit has trace one but is not extreme.
example :
    let A : FiniteMatrix 2 2 ℂ := (2 : ℝ)⁻¹ • 1
    A.PosSemidef ∧ A.trace = 1 ∧ A.rank = 2 ∧
    A ∉ ({X : FiniteMatrix 2 2 ℂ | X.PosSemidef ∧ X.trace = 1} : Set _).extremePoints ℝ := by
  intro A
  have hp : A.PosSemidef := Matrix.PosSemidef.one.smul (by norm_num : 0 ≤ (2 : ℝ)⁻¹)
  have ht : A.trace = 1 := by norm_num [A, Matrix.trace_smul, Complex.real_smul]
  have hr : A.rank = 2 := by
    have e : A = (2 : ℂ)⁻¹ • (1 : FiniteMatrix 2 2 ℂ) := by
      ext i j
      simp [A, Complex.real_smul]
    rw [e, Matrix.rank_smul_of_mem_nonZeroDivisors _ (mem_nonZeroDivisors_of_ne_zero
      (by norm_num)), Matrix.rank_one, Fintype.card_fin]
  refine ⟨hp, ht, hr, ?_⟩
  rw [extreme_iff_rank_one A hp ht, hr]
  decide

-- A successful clean signal gives an extreme density matrix.
-- Positivity of the weight is essential for the conditioning step.
open QITInstrument in
example {s d : Nat} (U : FiniteMatrix (s*d) (s*d) ℂ) (a : Fin s) (b : StateVector d ℂ)
    (hp : 0 < weight (recorded U a) (Matrix.vecMulVec b (star b)) a) :
    let ρ := Matrix.vecMulVec b (star b)
    let Y := (weight (recorded U a) ρ a)⁻¹ • branch (recorded U a) ρ a
    Y.rank = 1 ∧
    Y ∈ ({A : FiniteMatrix d d ℂ | A.PosSemidef ∧ A.trace = 1} : Set _).extremePoints ℝ := by
  intro ρ Y
  obtain ⟨he, hy, ht, _⟩ := clean_conditioned U a b hp
  change Y = _ at he
  have hpY : Y.PosSemidef := by rwa [he]
  have htY : Y.trace = 1 := by rwa [he]
  have r : Y.rank = 1 := by
    refine (rank_one_iff_vector Y hpY htY).mpr ⟨_, ?_, he⟩
    rwa [Matrix.trace_vecMulVec, dotProduct_comm] at ht
  exact ⟨r, (extreme_iff_rank_one Y hpY htY).mpr r⟩

-- Unit trace and rank one do not imply positivity.
example :
    let A := Matrix.vecMulVec (fun i : Fin 2 => if i = 0 then (1 : ℂ) else 0)
      (fun _ : Fin 2 => (1 : ℂ))
    A.trace = 1 ∧ A.rank = 1 ∧ ¬ A.PosSemidef := by
  intro A
  refine ⟨?_, le_antisymm (Matrix.rank_vecMulVec_le _ _) ?_, ?_⟩
  · dsimp only [A]
    rw [Matrix.trace_vecMulVec]
    simp [dotProduct]
  · rw [Matrix.rank_eq_finrank_span_cols]
    apply Module.finrank_pos_iff.mpr
    let c : Submodule.span ℂ (Set.range A.col) := ⟨A.col 0, Submodule.subset_span ⟨0, rfl⟩⟩
    refine ⟨c, 0, fun h => ?_⟩
    have e := congrArg (fun x : Submodule.span ℂ (Set.range A.col) => x.val 0) h
    simp [c, A, Matrix.col, Matrix.vecMulVec_apply] at e
  · intro hp
    have h := congrArg (fun M : FiniteMatrix 2 2 ℂ => M 0 1) hp.isHermitian.eq
    simp [A, Matrix.vecMulVec_apply] at h

-- A normalized complex witness fixes the sign of the phase.
example :
    let v := fun i : Fin 2 => if i = 0 then (3 : ℂ) / 5 else 4 * Complex.I / 5
    let P := Matrix.vecMulVec v (star v)
    P 0 1 = -12 * Complex.I / 25 ∧
    P ∈ ({A : FiniteMatrix 2 2 ℂ | A.PosSemidef ∧ A.trace = 1} : Set _).extremePoints ℝ := by
  intro v P
  constructor
  · norm_num [P, v, map_ofNat, Matrix.vecMulVec_apply]
    ring
  · refine (extreme_iff_vector P).mpr ⟨v, ?_, rfl⟩
    norm_num [v, dotProduct, Fin.sum_univ_two, map_ofNat]
    linear_combination (-16 / 25 : ℂ) * Complex.I_sq
