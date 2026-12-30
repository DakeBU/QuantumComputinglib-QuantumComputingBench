import DistinctError

/-! Apply the product to an arbitrary input. No success or normalization premise. -/

namespace SignalProduct
open QuantumBlockEncoding.QASCChapter9 QuantumBlockEncoding.ConcreteSemantics
open QuantumBlockEncoding.BlockEncodingClassics QITInstrument
open scoped Matrix.Norms.L2Operator

theorem separate_output {l r d : Nat}
    (U : Matrix (Fin (l*d)) (Fin (l*d)) ℂ) (V : Matrix (Fin (r*d)) (Fin (r*d)) ℂ)
    (a : Fin l) (b : Fin r) (x : Fin d → ℂ) :
    cleanOutput (separate U V) (productIndex a b) x =
      cleanOutput U a (cleanOutput V b x) := by
  rw [← signal_action, ← signal_action U, ← signal_action V, separate_block,
    Matrix.mulVec_mulVec]

theorem separate_output_error {l r d : Nat}
    (U : Matrix (Fin (l*d)) (Fin (l*d)) ℂ) (V : Matrix (Fin (r*d)) (Fin (r*d)) ℂ)
    (a : Fin l) (b : Fin r) (A B : Matrix (Fin d) (Fin d) ℂ)
    (α β δ ε : ℝ) (hα : 0 < α) (hβ : 0 < β)
    (hu : U ∈ Matrix.unitaryGroup _ ℂ) (hv : V ∈ Matrix.unitaryGroup _ ℂ)
    (hA : ‖A - (α : ℂ) • signalKraus U a a‖ ≤ δ)
    (hB : ‖B - (β : ℂ) • signalKraus V b b‖ ≤ ε) (x : Fin d → ℂ) :
    ‖WithLp.toLp 2 (applyVec (A * B) x) - ((α * β : ℝ) : ℂ) •
      WithLp.toLp 2 (cleanOutput U a (cleanOutput V b x))‖ ≤
      (α * ε + β * δ + δ * ε) * ‖WithLp.toLp 2 x‖ := by
  rw [← separate_output]
  exact cleanOutput_error (A * B) (separate U V) (productIndex a b) x _ _
    (separate_error U V a b A B α β δ ε hα hβ hu hv hA hB)

end SignalProduct
