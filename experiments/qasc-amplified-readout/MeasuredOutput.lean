import PureGap

namespace AmplifiedOutput
open FiniteChannel StateTesting

open scoped ComplexOrder

variable {d f : Nat}

theorem readout_distance {x z : EuclideanSpace ℂ (Fin d)} (hx : x ≠ 0) (hz : z ≠ 0)
    {Φ : Process d f} (hc : CP Φ) (ht : TP Φ) {E : Mat f} (he : IsTest E) :
    |gain E (Φ (rayDensity x)) - gain E (Φ (rayDensity z))| ^ 2 ≤ 1 - fidelity x z := by
  obtain ⟨px, tx, _⟩ := ray_state hx
  obtain ⟨pz, tz, _⟩ := ray_state hz
  have p := channel_positive hc ht
  have tr : (Φ (rayDensity x)).trace = (Φ (rayDensity z)).trace := by
    rw [ht, ht, tx, tz]
  have bound := (absolute_test (p _ px).isHermitian (p _ pz).isHermitian tr).1 E he
  rw [← pure_gap hx hz]
  exact pow_le_pow_left₀ (abs_nonneg _)
    (bound.trans (channel_contraction hc ht px.isHermitian pz.isHermitian)) 2

open CoherentSignal SignalWindow
open QuantumBlockEncoding ConcreteSemantics BlockEncodingClassics QASCChapter9
open scoped BigOperators Matrix.Norms.L2Operator

theorem amplified_readout {s : Nat} (A : FiniteMatrix d d ℂ)
    (U : FiniteMatrix (s * d) (s * d) ℂ) (a : Fin s) (b : StateVector d ℂ)
    (α ε : ℝ) (hα : 0 < α) (hu : U ∈ _root_.Matrix.unitaryGroup (Fin (s * d)) ℂ)
    (hb : (∑ i, Complex.normSq (b i)) = 1)
    (hE : ‖A - (α : ℂ) • _root_.Matrix.of (signalSystemBlockProjection s d d U a)‖ ≤ ε)
    (hm : ε < ‖WithLp.toLp 2 (applyVec A b)‖) (k : ℕ) (hk : branch U a b k ≠ 0)
    {Φ : Process d f} (hc : CP Φ) (ht : TP Φ) {E : Mat f} (he : IsTest E) :
    let x := WithLp.toLp 2 (applyVec A b)
    let z := WithLp.toLp 2 (branch U a b k)
    |gain E (Φ (rayDensity x)) - gain E (Φ (rayDensity z))| ≤ ε / ‖x‖ := by
  intro x z
  have ep : 0 ≤ ε := (norm_nonneg _).trans hE
  have xp : 0 < ‖x‖ := ep.trans_lt hm
  have hx : x ≠ 0 := norm_pos_iff.mp xp
  have hz : z ≠ 0 := by
    intro h
    exact hk (congrArg WithLp.ofLp h)
  have sq := (readout_distance hx hz hc ht he).trans
    (output_quality A U a b α ε hα hu hb hE hm k hk).2
  have rhs : 0 ≤ ε / ‖x‖ := div_nonneg ep xp.le
  rw [← div_pow] at sq
  exact le_of_sq_le_sq sq rhs

end AmplifiedOutput
