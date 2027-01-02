import CappedEstimate
import Mathlib.Data.List.Sort

namespace AmplifiedOutput
open FiniteChannel StateTesting SignalWindow
open QuantumBlockEncoding ConcreteSemantics BlockEncodingClassics QASCChapter9
open scoped BigOperators Matrix.Norms.L2Operator ComplexOrder

variable {d f s : Nat}

noncomputable def outlier (n : ℕ) (target radius : ℝ) (k : ℕ) : Bool :=
  decide (radius ≤ |(k : ℝ) / n - target|)

noncomputable def middle (s : ℕ) (xs : List ℕ) : ℕ :=
  (xs.mergeSort (· ≤ ·))[s]?.getD 0

noncomputable def grouped (n : ℕ) (p : ℝ) : ℕ → (List ℕ → ℝ) → ℝ
  | 0, g => g []
  | t + 1, g => countMean p n (fun k => grouped n p t (fun xs => g (k :: xs)))

noncomputable def medianRisk (s n : ℕ) (p target radius : ℝ) : ℝ :=
  grouped n p (2 * s + 1) (fun xs =>
    if outlier n target radius (middle s xs) then 1 else 0)

end AmplifiedOutput
