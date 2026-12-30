import ApproximateConsumer
import JointGeometry

/-! Joint success and fidelity bounds for an approximate clean block. -/

open scoped Matrix.Norms.L2Operator

namespace QuantumBlockEncoding.QASCChapter9

open ConcreteSemantics BlockEncodingClassics
open scoped BigOperators

/-- A strict target margin certifies success and both fidelity estimates.
No assertion about a normalized output is made on an impossible branch. -/
theorem conditionalConsumer {s d : Nat} (A : FiniteMatrix d d ℂ)
    (U : FiniteMatrix (s*d) (s*d) ℂ) (a : Fin s) (b : StateVector d ℂ)
    (α ε : ℝ) (hα : 0 < α)
    (hu : U ∈ _root_.Matrix.unitaryGroup (Fin (s*d)) ℂ)
    (hb : (∑ i, Complex.normSq (b i)) = 1)
    (hE : ‖A - (α : ℂ) • _root_.Matrix.of (signalSystemBlockProjection s d d U a)‖ ≤ ε)
    (hm : ε < ‖WithLp.toLp 2 (applyVec A b)‖) :
    let x := WithLp.toLp 2 (applyVec A b)
    let y := (α : ℂ) • WithLp.toLp 2 (cleanOutput U a b)
    let F := ‖inner ℂ x y‖ ^ 2 / (‖x‖ ^ 2 * ‖y‖ ^ 2)
    let t := min α (Real.sqrt (‖x‖ ^ 2 - ε ^ 2))
    0 < (∑ i, Complex.normSq (cleanOutput U a b i)) ∧
    y ≠ 0 ∧
    1 - F ≤ ε ^ 2 / ‖x‖ ^ 2 ∧
    ((‖x‖ ^ 2 + t ^ 2 - ε ^ 2) / (2 * ‖x‖ * t)) ^ 2 ≤ F := by
  obtain ⟨he, hlo, hhi⟩ := approximateConsumer A U a b α ε hα hu hb hE
  have hc := hhi.trans (min_le_left _ _)
  rw [← column_weight] at hc
  have hcap : ‖(α : ℂ) • WithLp.toLp 2 (cleanOutput U a b)‖ ≤ α := by
    rw [norm_smul, Complex.norm_of_nonneg hα.le]
    exact mul_le_of_le_one_right hα.le (by nlinarith)
  refine ⟨lt_of_lt_of_le ?_ hlo, nonzero_of_strict_margin he hm,
    conditional_infidelity_le he hm, capped_fidelity_lower he hm hcap⟩
  exact pow_pos (div_pos (lt_max_of_lt_right (sub_pos.mpr hm)) hα) 2

#print axioms conditionalConsumer

/-- For a nonzero target image and positive success probability, both rays
are defined even when the prior strict margin fails. -/
theorem observedConsumer {s d : Nat} (A : FiniteMatrix d d ℂ)
    (U : FiniteMatrix (s*d) (s*d) ℂ) (a : Fin s) (b : StateVector d ℂ)
    (α ε : ℝ) (hα : 0 < α)
    (hu : U ∈ _root_.Matrix.unitaryGroup (Fin (s*d)) ℂ)
    (hb : (∑ i, Complex.normSq (b i)) = 1)
    (hE : ‖A - (α : ℂ) • _root_.Matrix.of (signalSystemBlockProjection s d d U a)‖ ≤ ε)
    (hx : 0 < ‖WithLp.toLp 2 (applyVec A b)‖)
    (hp : 0 < ∑ i, Complex.normSq (cleanOutput U a b i)) :
    let x := WithLp.toLp 2 (applyVec A b)
    let c := WithLp.toLp 2 (cleanOutput U a b)
    let p := ∑ i, Complex.normSq (cleanOutput U a b i)
    let t := α * Real.sqrt p
    let u := (‖x‖ : ℂ)⁻¹ • x
    let v := (‖c‖ : ℂ)⁻¹ • c
    let D2 := ‖u - v‖ ^ 2
    let F := ‖inner ℂ u v‖ ^ 2
    let h := (‖x‖ ^ 2 + t ^ 2 - ε ^ 2) / (2 * ‖x‖ * t)
    0 ≤ D2 ∧ D2 ≤ min 4 (2 - 2 * h) ∧ (1 - D2 / 2) ^ 2 ≤ F ∧ F ≤ 1 := by
  let c := WithLp.toLp 2 (cleanOutput U a b)
  let y := (α : ℂ) • c
  have hy : ‖y‖ = α * Real.sqrt (∑ i, Complex.normSq (cleanOutput U a b i)) := by
    rw [← column_weight, Real.sqrt_sq (norm_nonneg _)]
    exact (norm_smul _ _).trans (congrArg (· * ‖c‖) (Complex.norm_of_nonneg hα.le))
  have hypos : 0 < ‖y‖ := hy.symm ▸ mul_pos hα (Real.sqrt_pos.mpr hp)
  have hv : (‖y‖ : ℂ)⁻¹ • y = (‖c‖ : ℂ)⁻¹ • c := by
    have hα0 : (α : ℂ) ≠ 0 := Complex.ofReal_ne_zero.mpr hα.ne'
    unfold y
    rw [norm_smul, Complex.norm_of_nonneg hα.le, Complex.ofReal_mul, mul_inv_rev,
      smul_smul, mul_assoc, inv_mul_cancel₀ hα0, mul_one]
  have h := (approximateConsumer A U a b α ε hα hu hb hE).1
  have hregion := observed_joint_region h hx hypos
  dsimp only at hregion
  rw [hv, hy] at hregion
  exact hregion

#print axioms observedConsumer

end QuantumBlockEncoding.QASCChapter9
