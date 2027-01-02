import SignalRay
import ConditionalConsumer

namespace AmplifiedOutput
open CoherentSignal SignalWindow
open QuantumBlockEncoding ConcreteSemantics BlockEncodingClassics QASCChapter9
open scoped BigOperators Matrix.Norms.L2Operator

variable {n s d : Nat}

private theorem invariant (x y : EuclideanSpace ℂ (Fin d)) (c : ℂ) (hc : c ≠ 0) :
    fidelity x (c • y) = fidelity x y := by
  rw [fidelity, fidelity, inner_smul_right, norm_mul, norm_smul, mul_pow, mul_pow,
    mul_left_comm (‖x‖ ^ 2),
    mul_div_mul_left _ _ (pow_ne_zero 2 (norm_ne_zero_iff.mpr hc))]

theorem output_quality (A : FiniteMatrix d d ℂ)
    (U : FiniteMatrix (s * d) (s * d) ℂ) (a : Fin s) (b : StateVector d ℂ)
    (α ε : ℝ) (hα : 0 < α) (hu : U ∈ _root_.Matrix.unitaryGroup (Fin (s * d)) ℂ)
    (hb : (∑ i, Complex.normSq (b i)) = 1)
    (hE : ‖A - (α : ℂ) • _root_.Matrix.of (signalSystemBlockProjection s d d U a)‖ ≤ ε)
    (hm : ε < ‖WithLp.toLp 2 (applyVec A b)‖) (k : ℕ) (hk : branch U a b k ≠ 0) :
    let x := WithLp.toLp 2 (applyVec A b)
    let y := (α : ℂ) • WithLp.toLp 2 (cleanOutput U a b)
    let z := WithLp.toLp 2 (branch U a b k)
    fidelity x z = fidelity x y ∧ 1 - fidelity x z ≤ ε ^ 2 / ‖x‖ ^ 2 := by
  intro x y z
  obtain ⟨c, hc, eq⟩ := success_ray U a b hu hb k hk
  have hy : z = (c : ℂ) • WithLp.toLp 2 (cleanOutput U a b) := by
    dsimp [z]
    rw [eq]
    rfl
  have en : fidelity x z = fidelity x y := by
    rw [hy, invariant x _ _ (Complex.ofReal_ne_zero.mpr hc)]
    exact (invariant x _ _ (Complex.ofReal_ne_zero.mpr hα.ne')).symm
  refine ⟨en, ?_⟩
  rw [en]
  exact (conditionalConsumer A U a b α ε hα hu hb hE hm).2.2.1

end AmplifiedOutput
