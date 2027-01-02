import MedianTail

namespace AmplifiedOutput
open FiniteChannel StateTesting SignalWindow
open QuantumBlockEncoding ConcreteSemantics BlockEncodingClassics QASCChapter9
open scoped BigOperators Matrix.Norms.L2Operator ComplexOrder

variable {d f s : Nat}

theorem reliable_estimator (A : FiniteMatrix d d ℂ)
    (U : FiniteMatrix (s * d) (s * d) ℂ) (a : Fin s) (b : StateVector d ℂ)
    (α ε : ℝ) (hα : 0 < α) (hu : U ∈ _root_.Matrix.unitaryGroup (Fin (s * d)) ℂ)
    (hb : (∑ i, Complex.normSq (b i)) = 1)
    (hE : ‖A - (α : ℂ) • _root_.Matrix.of (signalSystemBlockProjection s d d U a)‖ ≤ ε)
    (r : ℝ) (hr : ε < r) (hx : r ≤ ‖WithLp.toLp 2 (applyVec A b)‖)
    {Φ : Process d f} (hc : CP Φ) (ht : TP Φ) {E : Mat f} (he : IsTest E)
    (N n j : ℕ) (hn : 0 < n) (η : ℝ) (hη : 0 < η)
    (enough : 1 ≤ (n : ℝ) * η ^ 2) :
    let M := ⌈α / (r - ε)⌉₊
    let hit := fun k => ∑ i, Complex.normSq (branch U a b k i)
    let outcome := fun k => gain E (Φ (rayDensity (WithLp.toLp 2 (branch U a b k))))
    let p := gain E (Φ (rayDensity (WithLp.toLp 2 (applyVec A b))))
    let θ := reported M hit outcome N
    let β := ε / r + (3 / 4 : ℝ) ^ N
    0 ≤ medianRisk j n θ p (β + η) ∧
      medianRisk j n θ p (β + η) ≤ (3 / 4 : ℝ) ^ j / 2 ∧
      (2 * (j : ℝ) + 1) * n * calls M hit N ≤ 4 * (2 * (j : ℝ) + 1) * n * M := by
  intro M hit outcome p θ β
  obtain ⟨_, valid, _, _, upper, cost⟩ :=
    capped_estimator A U a b α ε hα hu hb hE r hr hx hc ht he N n hn η hη
  have small : tailRisk n θ p (β + η) ≤ 1 / 4 := by
    apply upper.trans
    apply one_div_le_one_div_of_le (by norm_num)
    linarith only [enough]
  obtain ⟨positive, tail⟩ := median_tail hn valid small j
  refine ⟨positive, tail, ?_⟩
  have h := mul_le_mul_of_nonneg_left cost
    (by positivity : 0 ≤ 2 * (j : ℝ) + 1)
  rw [mul_assoc (2 * (j : ℝ) + 1)]
  exact h.trans_eq (by ring)

end AmplifiedOutput
