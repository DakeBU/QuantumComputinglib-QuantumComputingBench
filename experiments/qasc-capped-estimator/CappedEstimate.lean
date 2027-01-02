import FirstReport
import BernoulliCount

namespace AmplifiedOutput
open FiniteChannel StateTesting SignalWindow
open QuantumBlockEncoding ConcreteSemantics BlockEncodingClassics QASCChapter9
open scoped BigOperators Matrix.Norms.L2Operator ComplexOrder

variable {d f s : Nat}

theorem capped_estimator (A : FiniteMatrix d d ℂ)
    (U : FiniteMatrix (s * d) (s * d) ℂ) (a : Fin s) (b : StateVector d ℂ)
    (α ε : ℝ) (hα : 0 < α) (hu : U ∈ _root_.Matrix.unitaryGroup (Fin (s * d)) ℂ)
    (hb : (∑ i, Complex.normSq (b i)) = 1)
    (hE : ‖A - (α : ℂ) • _root_.Matrix.of (signalSystemBlockProjection s d d U a)‖ ≤ ε)
    (r : ℝ) (hr : ε < r) (hx : r ≤ ‖WithLp.toLp 2 (applyVec A b)‖)
    {Φ : Process d f} (hc : CP Φ) (ht : TP Φ) {E : Mat f} (he : IsTest E)
    (N n : ℕ) (hn : 0 < n) (η : ℝ) (hη : 0 < η) :
    let M := ⌈α / (r - ε)⌉₊
    let hit := fun k => ∑ i, Complex.normSq (branch U a b k i)
    let outcome := fun k => gain E (Φ (rayDensity (WithLp.toLp 2 (branch U a b k))))
    let q := gain E (Φ (rayDensity (WithLp.toLp 2 (cleanOutput U a b))))
    let p := gain E (Φ (rayDensity (WithLp.toLp 2 (applyVec A b))))
    let θ := reported M hit outcome N
    let β := ε / r + (3 / 4 : ℝ) ^ N
    θ = (1 - (1 - mean M hit) ^ N) * q ∧ θ ∈ Set.Icc (0 : ℝ) 1 ∧
      |θ - p| ≤ β ∧ 0 ≤ tailRisk n θ p (β + η) ∧
      tailRisk n θ p (β + η) ≤ 1 / (4 * n * η ^ 2) ∧
      (n : ℝ) * calls M hit N ≤ 4 * n * M := by
  intro M hit outcome q p θ β
  obtain ⟨hm, lo, hi, fail, _, cost⟩ := certified_trial A U a b α ε hα hu hb hE r hr hx N
  have formula : θ = (1 - (1 - mean M hit) ^ N) * q :=
    first_report hm hit outcome q (ray_outcome U a b hu hb Φ E) N
  have margin := hr.trans_le hx
  have clean : cleanOutput U a b ≠ 0 := by
    intro h
    have w := (conditionalConsumer A U a b α ε hα hu hb hE margin).1
    simp [h] at w
  have cy : WithLp.toLp 2 (cleanOutput U a b) ≠ 0 := by
    intro h
    exact clean (congrArg WithLp.ofLp h)
  obtain ⟨py, ty, _⟩ := ray_state cy
  have qok : q ∈ Set.Icc (0 : ℝ) 1 := by
    have valid := channel_positive hc ht _ py
    refine ⟨gain_nonneg he.1 valid, ?_⟩
    have h := gain_le he valid
    rw [ht, ty, Complex.one_re] at h
    exact h
  have ep : 0 ≤ ε := (norm_nonneg _).trans hE
  have bias : |p - q| ≤ ε / r := by
    have clean0 : branch U a b 0 ≠ 0 := clean
    exact (amplified_readout A U a b α ε hα hu hb hE margin 0 clean0 hc ht he).trans
      (div_le_div_of_nonneg_left ep (ep.trans_lt hr) hx)
  have nonneg : 0 ≤ (1 - mean M hit) ^ N := pow_nonneg (sub_nonneg.mpr hi) _
  have capped : (1 - mean M hit) ^ N ≤ 1 :=
    fail.trans (pow_le_one₀ (by norm_num) (by norm_num))
  have ok : θ ∈ Set.Icc (0 : ℝ) 1 := by
    rw [formula]
    exact ⟨mul_nonneg (sub_nonneg.mpr capped) qok.1,
      (mul_le_of_le_one_left qok.1 (sub_le_self _ nonneg)).trans qok.2⟩
  have err : |θ - p| ≤ β := by
    have loss : |q - θ| ≤ (3 / 4 : ℝ) ^ N := by
      rw [formula, sub_mul, one_mul, sub_sub_cancel,
        abs_of_nonneg (mul_nonneg nonneg qok.1)]
      exact (mul_le_of_le_one_right nonneg qok.2).trans fail
    rw [abs_sub_comm]
    exact (abs_sub_le p q θ).trans (add_le_add bias loss)
  obtain ⟨nonnegRisk, upper⟩ := biased_tail hn ok err hη
  refine ⟨formula, ok, err, nonnegRisk, upper, ?_⟩
  exact (mul_le_mul_of_nonneg_left cost (Nat.cast_nonneg n)).trans_eq (by ring)

end AmplifiedOutput
