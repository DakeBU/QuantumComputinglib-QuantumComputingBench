import MeasuredOutput
import BlockTrial

namespace AmplifiedOutput
open FiniteChannel StateTesting SignalWindow
open QuantumBlockEncoding ConcreteSemantics BlockEncodingClassics QASCChapter9
open scoped BigOperators Matrix.Norms.L2Operator ComplexOrder

variable {d f s : Nat}

noncomputable def reported (M : ℕ) (hit outcome : ℕ → ℝ) : ℕ → ℝ
  | 0 => 0
  | N + 1 => mean M (fun k => hit k * outcome k + (1 - hit k) * reported M hit outcome N)

noncomputable def countMean (p : ℝ) : ℕ → (ℕ → ℝ) → ℝ
  | 0, g => g 0
  | n + 1, g => (1 - p) * countMean p n g + p * countMean p n (fun k => g (k + 1))

noncomputable def tailRisk (n : ℕ) (p target radius : ℝ) : ℝ :=
  countMean p n (fun k => if radius ≤ |(k : ℝ) / n - target| then 1 else 0)

end AmplifiedOutput
