import CleanProbability
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Inverse

namespace CoherentSignal
open QuantumBlockEncoding ConcreteSemantics BlockEncodingClassics QASCChapter9
open scoped BigOperators Real

variable {n s d : Nat}

noncomputable def weight (S : Finset (Fin n)) (v : StateVector n ℂ) : ℝ :=
  ∑ i ∈ S, Complex.normSq (v i)

noncomputable def flip (S : Finset (Fin n)) (v : StateVector n ℂ) : StateVector n ℂ :=
  fun i => if i ∈ S then -v i else v i

noncomputable def mirror (x v : StateVector n ℂ) : StateVector n ℂ :=
  (2 * dotProduct (star x) v) • x - v

noncomputable def run (U : FiniteMatrix n n ℂ) (x : StateVector n ℂ)
    (S : Finset (Fin n)) : ℕ → StateVector n ℂ
  | 0 => applyVec U x
  | k + 1 => applyVec U (mirror x (applyVec U.conjTranspose (flip S (run U x S k))))

noncomputable def angle (p : ℝ) : ℝ := Real.arcsin (Real.sqrt p)

noncomputable def rounds (p : ℝ) : ℕ := ⌈π / (4 * angle p)⌉₊ - 1

end CoherentSignal
