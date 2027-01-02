import SignalLayoutAA

namespace CoherentSignal
open QuantumBlockEncoding ConcreteSemantics BlockEncodingClassics QASCChapter9
open scoped BigOperators Real

variable {n s d : Nat}

noncomputable def coeff (p : ℝ) : ℕ → ℝ × ℝ
  | 0 => (1, 1)
  | k + 1 =>
    let a := (coeff p k).1
    let b := (coeff p k).2
    ((1 - 2 * p) * a + 2 * (1 - p) * b, (1 - 2 * p) * b - 2 * p * a)

noncomputable def scaled (S : Finset (Fin n)) (v : StateVector n ℂ) (c : ℝ × ℝ) :
    StateVector n ℂ :=
  fun i => if i ∈ S then (c.1 : ℂ) * v i else (c.2 : ℂ) * v i

end CoherentSignal
