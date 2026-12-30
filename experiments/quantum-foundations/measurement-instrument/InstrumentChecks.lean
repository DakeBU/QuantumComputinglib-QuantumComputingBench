import SignalInstrument
import ExtendedInstrument
import Mathlib.Tactic.FinCases

/-! Explicit finite checks of zero branches and hidden alternatives. -/

namespace QITInstrument

open scoped ComplexOrder

private abbrev QubitOp := Matrix (Fin 2) (Fin 2) ℂ

private def P : QubitOp := !![1, 0; 0, 0]
private def Q : QubitOp := !![0, 0; 0, 1]
private def T : QubitOp := !![0, 1; 0, 0]

private def measure (j : Fin 2) (_ : Unit) : QubitOp := if j = 0 then P else Q

-- The input is supported outside a nonzero effect. No output state
-- can be obtained on this branch by scalar rescaling.
example : (∑ j, effect measure j = 1) ∧ Q.PosSemidef ∧ Q.trace = 1 ∧
    effect measure 0 ≠ 0 ∧ weight measure Q 0 = 0 ∧
    ∀ r : ℝ, (r • branch measure Q 0).trace ≠ 1 := by
  have hQ : Q.PosSemidef := by
    have h : Q.conjTranspose * Q = Q := by
      ext i j
      fin_cases i <;> fin_cases j <;> simp [Q, Matrix.mul_apply, Fin.sum_univ_two]
    simpa only [h] using Matrix.posSemidef_conjTranspose_mul_self Q
  have hz : branch measure Q 0 = 0 := by
    ext i j
    fin_cases i <;> fin_cases j <;>
      simp [branch, measure, P, Q, Matrix.vecMul, dotProduct, Fin.sum_univ_two]
  refine ⟨?_, hQ, ?_, ?_, (zero_iff measure Q hQ 0).mpr hz, ?_⟩
  · ext i j
    fin_cases i <;> fin_cases j <;>
      simp [effect, measure, P, Q, Matrix.mul_apply, Fin.sum_univ_two]
  · simp [Matrix.trace, Q, Fin.sum_univ_two]
  · intro h
    have he := congrArg (fun M : QubitOp => M 0 0) h
    simp [effect, measure, P, Matrix.mul_apply, Fin.sum_univ_two] at he
  · simp [hz]

-- Hiding the alternative gives one certain outcome in both cases.
-- Dephasing preserves Q, while a reset sends Q to the orthogonal P.
private def coarse (B : QubitOp) (_ : Unit) (a : Fin 2) : QubitOp :=
  if a = 0 then P else B

example : effect (coarse Q) () = 1 ∧ effect (coarse T) () = 1 ∧
    branch (coarse Q) Q () = Q ∧ branch (coarse T) Q () = P ∧ Q ≠ P := by
  refine ⟨?_, ?_, ?_, ?_, ?_⟩
  · ext i j
    fin_cases i <;> fin_cases j <;>
      simp [effect, coarse, P, Q, Matrix.mul_apply, Fin.sum_univ_two]
  · ext i j
    fin_cases i <;> fin_cases j <;>
      simp [effect, coarse, P, T, Matrix.mul_apply, Fin.sum_univ_two]
  · ext i j
    fin_cases i <;> fin_cases j <;>
      simp [branch, coarse, P, Q, Matrix.vecMul, dotProduct, Fin.sum_univ_two]
  · ext i j
    fin_cases i <;> fin_cases j <;>
      simp [branch, coarse, P, Q, T, Matrix.vecMul, dotProduct, Fin.sum_univ_two]
  · intro h
    have he := congrArg (fun M : QubitOp => M 0 0) h
    simp [P, Q] at he

end QITInstrument
