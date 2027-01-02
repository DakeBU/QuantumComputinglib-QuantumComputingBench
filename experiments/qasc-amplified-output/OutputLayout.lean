import RandomWindow
import ApproximateConsumer

namespace AmplifiedOutput
open CoherentSignal SignalWindow
open QuantumBlockEncoding ConcreteSemantics BlockEncodingClassics QASCChapter9
open scoped BigOperators Matrix.Norms.L2Operator

variable {n s d : Nat}

noncomputable def calls (M : ℕ) (hit : ℕ → ℝ) : ℕ → ℝ
  | 0 => 0
  | N + 1 => mean M (fun k => 2 * (k : ℝ) + 1 + (1 - hit k) * calls M hit N)

noncomputable def branch (U : FiniteMatrix (s * d) (s * d) ℂ)
    (a : Fin s) (b : StateVector d ℂ) (k : ℕ) : StateVector d ℂ :=
  let S := Finset.univ.image (productIndex (system := d) a)
  fun i => run U (cleanInput a b) S k (productIndex a i)

noncomputable def fidelity (x y : EuclideanSpace ℂ (Fin d)) : ℝ :=
  ‖inner ℂ x y‖ ^ 2 / (‖x‖ ^ 2 * ‖y‖ ^ 2)

end AmplifiedOutput
