import CoherentStep
import RotationAA

namespace CoherentSignal
open QuantumBlockEncoding ConcreteSemantics BlockEncodingClassics QASCChapter9
open scoped BigOperators Real

variable {n s d : Nat}

theorem signed_amplitudes (U : FiniteMatrix n n ℂ) (x : StateVector n ℂ)
    (S : Finset (Fin n)) (hu : U ∈ _root_.Matrix.unitaryGroup (Fin n) ℂ)
    (hx : weight Finset.univ x = 1) (k : ℕ) :
    let v := applyVec U x
    let θ := angle (weight S v)
    ∀ i, if i ∈ S then
      (Real.sin θ : ℂ) * run U x S k i = (Real.sin ((2 * (k : ℝ) + 1) * θ) : ℂ) * v i
    else
      (Real.cos θ : ℂ) * run U x S k i = (Real.cos ((2 * (k : ℝ) + 1) * θ) : ℂ) * v i := by
  intro v θ i
  obtain ⟨hp, hq⟩ := bounds v S (total U x hu hx)
  obtain ⟨ha, hb⟩ := rotation hp hq k
  rw [trajectory U x S hu hx]
  change if i ∈ S then (_ : ℂ) * scaled S v (coeff (weight S v) k) i = _
    else (_ : ℂ) * scaled S v (coeff (weight S v) k) i = _
  by_cases hi : i ∈ S
  · rw [if_pos hi, scaled, if_pos hi, ← mul_assoc, ← Complex.ofReal_mul]
    exact congrArg (fun r : ℝ => (r : ℂ) * v i) ha
  · rw [if_neg hi, scaled, if_neg hi, ← mul_assoc, ← Complex.ofReal_mul]
    exact congrArg (fun r : ℝ => (r : ℂ) * v i) hb

private theorem weights (v : StateVector n ℂ) (S : Finset (Fin n)) (c : ℝ × ℝ) :
    weight S (scaled S v c) = c.1 ^ 2 * weight S v ∧
    weight Sᶜ (scaled S v c) = c.2 ^ 2 * weight Sᶜ v := by
  constructor
  · rw [weight, weight, Finset.mul_sum]
    exact Finset.sum_congr rfl (fun i hi => by simp [scaled, hi, pow_two])
  · rw [weight, weight, Finset.mul_sum]
    exact Finset.sum_congr rfl (fun i hi => by simp [scaled, Finset.mem_compl.mp hi, pow_two])

theorem amplified_weight (U : FiniteMatrix n n ℂ) (x : StateVector n ℂ)
    (S : Finset (Fin n)) (hu : U ∈ _root_.Matrix.unitaryGroup (Fin n) ℂ)
    (hx : weight Finset.univ x = 1) (k : ℕ) :
    let θ := angle (weight S (applyVec U x))
    weight Finset.univ (run U x S k) = 1 ∧
      weight S (run U x S k) = Real.sin ((2 * (k : ℝ) + 1) * θ) ^ 2 := by
  intro θ
  let v := applyVec U x
  let p := weight S v
  have hv := total U x hu hx
  obtain ⟨hp, hq⟩ := bounds v S hv
  obtain ⟨ha, hb⟩ := rotation hp hq k
  obtain ⟨hs, hc⟩ := angle_sq hp hq
  obtain ⟨wa, wb⟩ := weights v S (coeff p k)
  have good : weight S (run U x S k) = Real.sin ((2 * (k : ℝ) + 1) * θ) ^ 2 := by
    rw [trajectory U x S hu hx]
    refine wa.trans ?_
    rw [mul_comm]
    exact (show _ from (congrArg (fun t => t * (coeff p k).1 ^ 2) hs).symm.trans
      ((mul_pow _ _ 2).symm.trans (congrArg (· ^ 2) ha)))
  have bad : weight Sᶜ (run U x S k) = Real.cos ((2 * (k : ℝ) + 1) * θ) ^ 2 := by
    rw [trajectory U x S hu hx]
    refine wb.trans ?_
    rw [complement v S hv, mul_comm]
    exact (show _ from (congrArg (fun t => t * (coeff p k).2 ^ 2) hc).symm.trans
      ((mul_pow _ _ 2).symm.trans (congrArg (· ^ 2) hb)))
  refine ⟨?_, good⟩
  have partition : weight S (run U x S k) + weight Sᶜ (run U x S k) =
      weight Finset.univ (run U x S k) := Finset.sum_add_sum_compl S _
  rw [← partition, good, bad, Real.sin_sq_add_cos_sq]

end CoherentSignal
