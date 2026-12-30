import CleanProbability
import Mathlib.Tactic.FinCases

namespace QuantumBlockEncoding.QASCChapter9

open ConcreteSemantics BlockEncodingClassics

/-- The low (system) bit controls a flip of the high (signal) bit.
The rejected system vector `r` is unnormalized. Propagating it with signal
zero (reset) or one (keep) already includes the probability of rejection.
The last three sums give success by attempt two for fresh preparation,
resetting only the signal, and keeping the entire rejected branch. -/
theorem recycleContrast :
    let U : FiniteMatrix 4 4 ℂ := !![1,0,0,0; 0,0,0,1; 0,0,1,0; 0,1,0,0]
    let b : Fin 2 → ℂ := ![3/5, 4/5]
    let weight := fun v : Fin 2 → ℂ => ∑ i, Complex.normSq (v i)
    let c := cleanOutput U (0 : Fin 2) b
    let r := fun i : Fin 2 => applyVec U (cleanInput (0 : Fin 2) b) (productIndex (1 : Fin 2) i)
    let reset := cleanOutput U (0 : Fin 2) r
    let keep := fun i : Fin 2 => applyVec U (cleanInput (1 : Fin 2) r) (productIndex (0 : Fin 2) i)
    U ∈ _root_.Matrix.unitaryGroup (Fin 4) ℂ ∧ weight b = 1 ∧
    c = ![3/5, 0] ∧ r = ![0, 4/5] ∧ weight c = 9/25 ∧ weight r = 16/25 ∧
    weight c + weight r * weight c = 369/625 ∧
    weight c + weight reset = 9/25 ∧
    weight c + weight keep = 1 := by
  intro U b weight c r reset keep
  have hu : U ∈ _root_.Matrix.unitaryGroup (Fin 4) ℂ := by
    apply _root_.Matrix.mem_unitaryGroup_iff'.mpr
    ext i j
    fin_cases i <;> fin_cases j <;>
      simp [U, _root_.Matrix.mul_apply, Fin.sum_univ_succ]
  have h0 (v : Fin 2 → ℂ) : applyVec U (cleanInput (0 : Fin 2) v) = ![v 0,0,0,v 1] := by
    funext i
    fin_cases i <;> simp [applyVec, cleanInput, U, _root_.Matrix.mulVec, dotProduct,
      Fin.sum_univ_succ, productIndex]
  have h1 (v : Fin 2 → ℂ) : applyVec U (cleanInput (1 : Fin 2) v) = ![0,v 1,v 0,0] := by
    funext i
    fin_cases i <;> simp [applyVec, cleanInput, U, _root_.Matrix.mulVec, dotProduct,
      Fin.sum_univ_succ, productIndex]
  have hc : c = ![3/5, 0] := by
    funext i
    unfold c cleanOutput
    rw [h0]
    fin_cases i <;> rfl
  have hr : r = ![0, 4/5] := by
    funext i
    unfold r
    rw [h0]
    fin_cases i <;> rfl
  have hs : reset = ![0, 0] := by
    funext i
    unfold reset cleanOutput
    rw [h0, hr]
    fin_cases i <;> rfl
  have hk : keep = ![0, 4/5] := by
    funext i
    unfold keep
    rw [h1, hr]
    fin_cases i <;> rfl
  refine ⟨hu, ?_, hc, hr, ?_⟩ <;>
    norm_num [weight, b, hc, hr, hs, hk, Fin.sum_univ_two, Complex.normSq_div, Complex.normSq_apply]

end QuantumBlockEncoding.QASCChapter9
