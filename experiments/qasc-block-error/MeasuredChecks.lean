import ConditionalConsumer
import Mathlib.Tactic.FinCases

/-! Boundary checks for the staged measured-block results. -/

open scoped Matrix.Norms.L2Operator
namespace QuantumBlockEncoding.QASCChapter9

open ConcreteSemantics BlockEncodingClassics

-- Two columns each have weight one. Their coherent sum has weight
-- four on input weight two, ruling out operator norm at most one.
private def coherent : FiniteMatrix 2 2 ℂ := !![1, 1; 0, 0]

example : (∀ j, (∑ i, Complex.normSq (coherent i j)) = 1) ∧ 1 < ‖coherent‖ := by
  constructor
  · intro j
    fin_cases j <;> simp [coherent, Fin.sum_univ_two]
  · let v : StateVector 2 ℂ := fun _ => 1
    by_contra! h
    have herr := _root_.Matrix.l2_opNorm_mulVec coherent (WithLp.toLp 2 v)
    change ‖WithLp.toLp 2 (applyVec coherent v)‖ ≤ ‖coherent‖ * ‖WithLp.toLp 2 v‖ at herr
    have hh := pow_le_pow_left₀ (norm_nonneg _)
      (herr.trans (mul_le_of_le_one_left (norm_nonneg _) h)) 2
    rw [column_weight, column_weight] at hh
    norm_num [coherent, applyVec, _root_.Matrix.mulVec, dotProduct, v, Fin.sum_univ_two,
      Complex.normSq_apply] at hh

-- At ε = ‖A b‖ the signal flip can reject with certainty.
private def flipSignal : FiniteMatrix (2*1) (2*1) ℂ := !![0, 1; 1, 0]

example :
    flipSignal ∈ _root_.Matrix.unitaryGroup (Fin (2*1)) ℂ ∧
    ‖(1 : FiniteMatrix 1 1 ℂ) - _root_.Matrix.of
      (signalSystemBlockProjection 2 1 1 flipSignal 0)‖ = 1 ∧
    (∑ i, Complex.normSq (cleanOutput flipSignal (0 : Fin 2) (fun _ : Fin 1 => 1) i)) = 0 := by
  have hb : _root_.Matrix.of (signalSystemBlockProjection 2 1 1 flipSignal 0) = 0 := by
    ext i j
    fin_cases i
    fin_cases j
    rfl
  refine ⟨?_, by rw [hb, sub_zero, norm_one], ?_⟩
  · apply _root_.Matrix.mem_unitaryGroup_iff'.mpr
    change star (flipSignal : FiniteMatrix 2 2 ℂ) * flipSignal = 1
    ext i j
    fin_cases i <;> fin_cases j <;>
      simp [flipSignal, _root_.Matrix.mul_apply, Fin.sum_univ_two]
  · rw [cleanOutput_eq_blockAction]
    change (∑ i, Complex.normSq
      (applyVec (_root_.Matrix.of (signalSystemBlockProjection 2 1 1 flipSignal 0))
        (fun _ : Fin 1 => 1) i)) = 0
    rw [hb]
    simp [applyVec]

-- No signal qubits, α = 1, A = 2I, error exactly 1. The strict-margin
-- conclusion must remain usable even though ‖A‖ exceeds α.
example :
    let U : FiniteMatrix (1*1) (1*1) ℂ := 1
    let A : FiniteMatrix 1 1 ℂ := 1 + 1
    let b : StateVector 1 ℂ := fun _ => 1
    let x := WithLp.toLp 2 (applyVec A b)
    let y := (↑(1 : ℝ) : ℂ) • WithLp.toLp 2 (cleanOutput U (0 : Fin 1) b)
    1 - ‖inner ℂ x y‖ ^ 2 / (‖x‖ ^ 2 * ‖y‖ ^ 2) ≤ (1 : ℝ) ^ 2 / ‖x‖ ^ 2 := by
  intro U A b x y
  have hu : U ∈ _root_.Matrix.unitaryGroup (Fin (1*1)) ℂ := one_mem _
  have hb : (∑ i, Complex.normSq (b i)) = 1 := by simp [b]
  have hB : _root_.Matrix.of (signalSystemBlockProjection 1 1 1 U 0) = 1 := by
    ext i j
    fin_cases i
    fin_cases j
    rfl
  have hE : ‖A - (↑(1 : ℝ) : ℂ) •
      _root_.Matrix.of (signalSystemBlockProjection 1 1 1 U 0)‖ ≤ 1 := by
    rw [hB, Complex.ofReal_one, one_smul, show A = 1 + 1 from rfl, add_sub_cancel_right, norm_one]
  have hm : 1 < ‖x‖ := by
    apply (sq_lt_sq₀ zero_le_one (norm_nonneg _)).mp
    unfold x
    rw [column_weight]
    norm_num [applyVec, A, _root_.Matrix.add_mulVec, b, Complex.normSq_apply]
  exact (conditionalConsumer A U 0 b 1 1 zero_lt_one hu hb hE hm).2.2.1

-- A phase flip has squared distance four and fidelity one. It violates
-- the strict margin but has positive target norm and positive success.
example :
    let b : StateVector 1 ℂ := fun _ => 1
    let x := WithLp.toLp 2 b
    let v := WithLp.toLp 2 (cleanOutput (-1 : FiniteMatrix (1*1) (1*1) ℂ) (0 : Fin 1) b)
    ‖x - v‖ ^ 2 = 4 ∧ ‖inner ℂ x v‖ ^ 2 = 1 := by
  intro b x v
  let U : FiniteMatrix (1*1) (1*1) ℂ := -1
  have hu : U ∈ _root_.Matrix.unitaryGroup (Fin (1*1)) ℂ := by
    simp [U, _root_.Matrix.mem_unitaryGroup_iff']
  have hb : (∑ i, Complex.normSq (b i)) = 1 := by simp [b]
  have hB : _root_.Matrix.of (signalSystemBlockProjection 1 1 1 U 0) = -1 := by
    ext i j
    fin_cases i
    fin_cases j
    rfl
  have hE : ‖(1 : FiniteMatrix 1 1 ℂ) - (↑(1 : ℝ) : ℂ) •
      _root_.Matrix.of (signalSystemBlockProjection 1 1 1 U 0)‖ ≤ 2 := by
    rw [hB, Complex.ofReal_one, one_smul]
    exact (norm_sub_le _ _).trans (by norm_num)
  have hx : ‖x‖ = 1 := by
    have hs : ‖x‖ ^ 2 = 1 := (column_weight b).trans hb
    nlinarith [norm_nonneg x]
  have hc : cleanOutput U (0 : Fin 1) b = -b := by
    rw [cleanOutput_eq_blockAction]
    change applyVec (_root_.Matrix.of (signalSystemBlockProjection 1 1 1 U 0)) b = -b
    rw [hB]
    rw [applyVec, _root_.Matrix.neg_mulVec, _root_.Matrix.one_mulVec]
  have hv : v = -x := by
    change WithLp.toLp 2 (cleanOutput U (0 : Fin 1) b) = -x
    rw [hc, WithLp.toLp_neg]
  have hp : (∑ i, Complex.normSq (cleanOutput U (0 : Fin 1) b i)) = 1 := by
    simp [hc, b]
  have hA : applyVec (1 : FiniteMatrix 1 1 ℂ) b = b := _root_.Matrix.one_mulVec _
  have ho := observedConsumer 1 U 0 b 1 2 zero_lt_one hu hb hE
    (by rw [hA]; exact hx.symm ▸ zero_lt_one) (by rw [hp]; exact zero_lt_one)
  have hD : ‖x - v‖ ^ 2 = 4 := by
    rw [hv, sub_neg_eq_add, ← two_smul ℝ x, norm_smul, hx]
    norm_num
  have hvn : ‖v‖ = 1 := by rw [hv, norm_neg, hx]
  have bounds := ho.2.2
  rw [hA] at bounds
  change (1 - ‖(‖x‖ : ℂ)⁻¹ • x - (‖v‖ : ℂ)⁻¹ • v‖ ^ 2 / 2) ^ 2 ≤
    ‖inner ℂ ((‖x‖ : ℂ)⁻¹ • x) ((‖v‖ : ℂ)⁻¹ • v)‖ ^ 2 ∧
    ‖inner ℂ ((‖x‖ : ℂ)⁻¹ • x) ((‖v‖ : ℂ)⁻¹ • v)‖ ^ 2 ≤ 1 at bounds
  simp only [hx, hvn, Complex.ofReal_one, inv_one, one_smul, hD] at bounds
  exact ⟨hD, le_antisymm bounds.2 (by linarith only [bounds.1])⟩

end QuantumBlockEncoding.QASCChapter9
