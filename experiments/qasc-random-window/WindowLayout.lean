import CleanAmplification

namespace SignalWindow
open CoherentSignal
open QuantumBlockEncoding ConcreteSemantics BlockEncodingClassics QASCChapter9
open scoped BigOperators Real

variable {n s d : Nat}

noncomputable def mean (M : ℕ) (f : ℕ → ℝ) : ℝ :=
  (∑ k ∈ Finset.range M, f k) / (M : ℝ)

noncomputable def budget (L : ℝ) : ℕ := ⌈1 / Real.sqrt L⌉₊

noncomputable def chance (U : FiniteMatrix n n ℂ) (x : StateVector n ℂ)
    (S : Finset (Fin n)) (M : ℕ) : ℝ :=
  mean M (fun k => weight S (run U x S k))

end SignalWindow
