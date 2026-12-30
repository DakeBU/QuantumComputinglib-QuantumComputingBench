import InstrumentMarginal
import ReferenceBoundary
import Mathlib.Tactic.FinCases

/-! Regression checks for normalization, index order, phase, padding and emptiness. -/

open QITMarginal Matrix
open scoped ComplexOrder

-- Bell vector with a common phase. Using a complex amplitude exercises conjugation.
example :
    let ψ : Fin 2 × Fin 2 → ℂ := fun p => if p.1 = p.2 then (1 + Complex.I) / 2 else 0
    star ψ ⬝ᵥ ψ = 1 ∧
    traceRight (vecMulVec ψ (star ψ)) = (2 : ℝ)⁻¹ • (1 : Matrix (Fin 2) (Fin 2) ℂ) := by
  intro ψ
  have h : traceRight (vecMulVec ψ (star ψ)) =
      (2 : ℝ)⁻¹ • (1 : Matrix (Fin 2) (Fin 2) ℂ) := by
    ext i j
    fin_cases i <;> fin_cases j <;>
      norm_num [traceRight, ψ, vecMulVec_apply, Fin.sum_univ_two, Complex.real_smul, one_apply,
        Complex.star_def, map_ofNat, div_mul_div_comm, mul_add, add_mul, Complex.I_mul_I] <;> ring
  refine ⟨?_, h⟩
  have t := congrArg Matrix.trace h
  rw [trace_traceRight, trace_vecMulVec, dotProduct_comm] at t
  norm_num [Matrix.trace_smul, Complex.real_smul] at t
  exact t

-- Omitting the conjugate, or transposing the result, reverses this sign.
example :
    let ψ : Fin 2 × Fin 1 → ℂ := fun p => if p.1 = 0 then 1 else Complex.I
    traceRight (vecMulVec ψ (star ψ)) 0 1 = -Complex.I := by
  intro ψ
  simp [traceRight, ψ, vecMulVec_apply]

-- This covers r = 0, 1, 2 and all larger choices simultaneously.
example (r : Nat) :
    let A : Matrix (Fin 2) (Fin 2) ℂ := (2 : ℝ)⁻¹ • 1
    (∃ ψ : Fin 2 × Fin r → ℂ, star ψ ⬝ᵥ ψ = 1 ∧
      traceRight (vecMulVec ψ (star ψ)) = A) ↔ 2 ≤ r := by
  intro A
  have hp : A.PosSemidef := Matrix.PosSemidef.one.smul (by norm_num : 0 ≤ (2 : ℝ)⁻¹)
  have ht : A.trace = 1 := by norm_num [A, Matrix.trace_smul, Complex.real_smul]
  have e : A = (2 : ℂ)⁻¹ • (1 : Matrix (Fin 2) (Fin 2) ℂ) := by
    ext i j
    simp [A, Complex.real_smul]
  rw [purification_iff A hp ht, e, Matrix.rank_smul_of_mem_nonZeroDivisors _
    (mem_nonZeroDivisors_of_ne_zero (by norm_num)), Matrix.rank_one, Fintype.card_fin]

-- No unit vector is needed for the comparison of zero marginals.
example (s : Nat) :
    ∃ V : EuclideanSpace ℂ (Fin 0) →ₗᵢ[ℂ] EuclideanSpace ℂ (Fin s), V 0 = 0 := by
  obtain ⟨V, _⟩ := purification_isometry (d := 1) 0 0 (Nat.zero_le s) (by
    ext i j
    simp [traceRight])
  exact ⟨V, map_zero V⟩
