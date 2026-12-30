import CleanProbability
import Mathlib.Analysis.CStarAlgebra.Matrix
import Mathlib.Tactic.Linarith

/-! Forward bounds under the Euclidean operator norm, with no promise
that the target itself is an α-contraction. -/

open scoped Matrix.Norms.L2Operator

namespace QuantumBlockEncoding.QASCChapter9

open ConcreteSemantics BlockEncodingClassics
open scoped BigOperators

theorem column_weight {d : Nat} (v : StateVector d ℂ) :
    ‖WithLp.toLp 2 v‖ ^ 2 = ∑ i, Complex.normSq (v i) := by
  simp only [EuclideanSpace.norm_sq_eq, Complex.normSq_eq_norm_sq]

/-- The clean block contracts every vector. This uses the full complement
identity, so no normalization or division is needed on a zero vector. -/
theorem cleanBlock_contraction {s d : Nat} (U : FiniteMatrix (s*d) (s*d) ℂ)
    (a : Fin s) (hu : U ∈ _root_.Matrix.unitaryGroup (Fin (s*d)) ℂ) :
    ‖_root_.Matrix.of (signalSystemBlockProjection s d d U a)‖ ≤ 1 := by
  rw [← _root_.Matrix.l2_opNorm_toEuclideanCLM]
  apply ContinuousLinearMap.opNorm_le_bound _ zero_le_one
  intro v
  rw [one_mul]
  have h := cleanOutput_weight_add_rejected U a (WithLp.ofLp v) hu
  have hle : (∑ i, Complex.normSq (cleanOutput U a (WithLp.ofLp v) i)) ≤
      ∑ i, Complex.normSq (WithLp.ofLp v i) :=
    by rw [← h]; exact le_add_of_nonneg_right (Finset.sum_nonneg fun _ _ => Complex.normSq_nonneg _)
  rw [← column_weight, ← column_weight, cleanOutput_eq_blockAction] at hle
  exact (sq_le_sq₀ (norm_nonneg _) (norm_nonneg _)).mp hle

/-- A global necessary condition for any admissible block, including at
saturation. The scale alone need not dominate the target norm. -/
theorem target_norm_le {s d : Nat} (A : FiniteMatrix d d ℂ)
    (U : FiniteMatrix (s*d) (s*d) ℂ) (a : Fin s) (α ε : ℝ) (hα : 0 < α)
    (hu : U ∈ _root_.Matrix.unitaryGroup (Fin (s*d)) ℂ)
    (hE : ‖A - (α : ℂ) • _root_.Matrix.of (signalSystemBlockProjection s d d U a)‖ ≤ ε) :
    ‖A‖ ≤ α + ε := by
  have h := (norm_sub_norm_le _ _).trans hE
  rw [norm_smul, Complex.norm_of_nonneg hα.le] at h
  have hc := mul_le_of_le_one_right hα.le (cleanBlock_contraction U a hu)
  linarith only [h, hc]

#print axioms target_norm_le

/-- The same error bound acts on all input vectors, including non-unit vectors.
Matrix.of keeps the entries unchanged and selects Mathlib's matrix structure. -/
theorem cleanOutput_error {s d : Nat} (A : FiniteMatrix d d ℂ)
    (U : FiniteMatrix (s*d) (s*d) ℂ) (a : Fin s) (b : StateVector d ℂ)
    (α ε : ℝ)
    (hE : ‖A - (α : ℂ) • _root_.Matrix.of (signalSystemBlockProjection s d d U a)‖ ≤ ε) :
    ‖WithLp.toLp 2 (applyVec A b) - (α : ℂ) • WithLp.toLp 2 (cleanOutput U a b)‖ ≤
      ε * ‖WithLp.toLp 2 b‖ := by
  let B := _root_.Matrix.of (signalSystemBlockProjection s d d U a)
  have h := _root_.Matrix.l2_opNorm_mulVec (A - (α : ℂ) • B) (WithLp.toLp 2 b)
  change ‖WithLp.toLp 2 ((A - (α : ℂ) • B).mulVec b)‖ ≤
    ‖A - (α : ℂ) • B‖ * ‖WithLp.toLp 2 b‖ at h
  rw [_root_.Matrix.sub_mulVec, _root_.Matrix.smul_mulVec] at h
  rw [cleanOutput_eq_blockAction]
  exact h.trans (mul_le_mul_of_nonneg_right hE (norm_nonneg _))

private theorem probability_interval {d : Nat}
    (x c : EuclideanSpace ℂ (Fin d)) (α ε : ℝ) (hα : 0 < α)
    (h : ‖x - (α : ℂ) • c‖ ≤ ε) (hc : ‖c‖ ^ 2 ≤ 1) :
    (max 0 (‖x‖ - ε) / α) ^ 2 ≤ ‖c‖ ^ 2 ∧
    ‖c‖ ^ 2 ≤ min 1 (((‖x‖ + ε) / α) ^ 2) := by
  have ht := (abs_norm_sub_norm_le _ _).trans h
  rw [norm_smul, Complex.norm_of_nonneg hα.le, abs_le] at ht
  have lo : max 0 (‖x‖ - ε) / α ≤ ‖c‖ := by
    apply (div_le_iff₀ hα).mpr
    exact max_le (mul_nonneg (norm_nonneg _) hα.le) (by linarith [ht.2])
  have hi : ‖c‖ ≤ (‖x‖ + ε) / α := by
    apply (le_div_iff₀ hα).mpr
    linarith [ht.1]
  exact ⟨pow_le_pow_left₀ (div_nonneg (le_max_left _ _) hα.le) lo 2,
    le_min hc (pow_le_pow_left₀ (norm_nonneg _) hi 2)⟩

/-- Bounds for the physical success probability in the selected sector.
The normalization of the output is not needed, even when success is impossible. -/
theorem approximateConsumer {s d : Nat} (A : FiniteMatrix d d ℂ)
    (U : FiniteMatrix (s*d) (s*d) ℂ) (a : Fin s) (b : StateVector d ℂ)
    (α ε : ℝ) (hα : 0 < α)
    (hu : U ∈ _root_.Matrix.unitaryGroup (Fin (s*d)) ℂ)
    (hb : (∑ i, Complex.normSq (b i)) = 1)
    (hE : ‖A - (α : ℂ) • _root_.Matrix.of (signalSystemBlockProjection s d d U a)‖ ≤ ε) :
    let x := WithLp.toLp 2 (applyVec A b)
    let y := (α : ℂ) • WithLp.toLp 2 (cleanOutput U a b)
    let p := ∑ i, Complex.normSq (cleanOutput U a b i)
    ‖x - y‖ ≤ ε ∧
    (max 0 (‖x‖ - ε) / α) ^ 2 ≤ p ∧
    p ≤ min 1 (((‖x‖ + ε) / α) ^ 2) := by
  have h1 : ‖WithLp.toLp 2 b‖ = 1 := by
    have hsq := (column_weight b).trans hb
    nlinarith [norm_nonneg (WithLp.toLp 2 b)]
  have h := cleanOutput_error A U a b α ε hE
  rw [h1, mul_one] at h
  have hc := cleanOutput_probability_le_one U a b hu hb
  rw [← column_weight] at hc
  dsimp only
  rw [← column_weight]
  exact ⟨h, probability_interval _ _ α ε hα h hc⟩

#print axioms approximateConsumer

end QuantumBlockEncoding.QASCChapter9
