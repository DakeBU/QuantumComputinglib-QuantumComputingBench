import ProductAction
import ProductWitness
import SharedChain

/-! Check the order of factors and the distinction between leakage and return. -/

namespace SignalProduct
open Matrix QITInstrument QuantumBlockEncoding.BlockEncodingClassics
open scoped Matrix.Norms.L2Operator

-- Noncommuting factors, unequal register sizes and two nonzero selected sectors.
-- The left block has only entry (0,1) and the right only entry (1,0).
example :
    let U : Matrix (Fin (2*2)) (Fin (2*2)) ℂ := Matrix.single 2 3 1
    let V : Matrix (Fin (3*2)) (Fin (3*2)) ℂ := Matrix.single 5 4 1
    let a : Fin 2 := 1
    let b : Fin 3 := 2
    let c := productIndex a b
    signalKraus (d := 2) (separate (l := 2) (r := 3) (d := 2) U V) c c 0 0 = 1 ∧
      (signalKraus (d := 2) V b b * signalKraus (d := 2) U a a) 0 0 = 0 := by
  intro U V a b c
  dsimp only [c]
  rw [separate_block]
  simp only [Matrix.mul_apply, Fin.sum_univ_two]
  change U 2 2 * V 4 4 + U 2 3 * V 5 4 = 1 ∧ V 4 4 * U 2 2 + V 4 5 * U 3 2 = 0
  norm_num [U, V, Matrix.single_apply, show (3 : Fin (2*2)) ≠ 2 by decide,
    show (5 : Fin (3*2)) ≠ 4 by decide]

-- A three-cycle leaves the selected sector twice without returning.
-- Both leakage maps are nonzero. Orthogonality suffices.
example :
    let C : Matrix (Fin (3*1)) (Fin (3*1)) ℂ := !![0, 0, 1; 1, 0, 0; 0, 1, 0]
    let a : Fin 3 := 0
    C ∈ Matrix.unitaryGroup _ ℂ ∧ leakage (d := 1) Cᴴ a ≠ 0 ∧ leakage (d := 1) C a ≠ 0 ∧
      (leakage (d := 1) Cᴴ a)ᴴ * leakage C a = 0 := by
  intro C a
  have hz : signalKraus (d := 1) C a a = 0 := by
    ext i j
    fin_cases i
    fin_cases j
    rfl
  refine ⟨Matrix.mem_unitaryGroup_iff'.mpr ?_, ?_, ?_, (shared_iff C C a).mp ?_⟩
  · ext i j
    fin_cases i <;> fin_cases j <;>
      norm_num [Matrix.star_eq_conjTranspose, Matrix.mul_apply, C, Fin.sum_univ_succ, one_apply]
  · rw [leakage, selected_adjoint, hz, conjTranspose_zero, Matrix.mul_zero, sub_zero]
    intro e
    have h := congrArg (fun M => M 2 0) e
    change star (1 : ℂ) = 0 at h
    simp at h
  · rw [leakage, hz, Matrix.mul_zero, sub_zero]
    intro e
    exact one_ne_zero (α := ℂ) (congrArg (fun M => M 1 0) e)
  · rw [hz, Matrix.zero_mul]
    ext i j
    fin_cases i
    fin_cases j
    change (C * C) 0 0 = 0
    norm_num [Matrix.mul_apply, C, Fin.sum_univ_succ]

-- A genuinely empty chain needs no extra signal operations.
example {s d : Nat} (a : Fin s) :
    ‖(1 : Matrix (Fin d) (Fin d) ℂ) - signalKraus (d := d) 1 a a‖ ≤ 0 := by
  simpa using shared_uniform a ([] : List (Factor s d)) 0 le_rfl (by simp)

end SignalProduct
