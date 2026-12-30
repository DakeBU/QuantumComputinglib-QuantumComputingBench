import SignalOperators
import ApproximateConsumer
import Mathlib.LinearAlgebra.Matrix.Kronecker

namespace SignalProduct

open QuantumBlockEncoding.BlockEncodingClassics QITInstrument
open scoped Matrix.Norms.L2Operator

def pack (l r d : Nat) : ((Fin l × Fin r) × Fin d) ≃ Fin (l*r*d) :=
  (Equiv.prodCongr finProdFinEquiv (Equiv.refl _)).trans finProdFinEquiv

noncomputable def liftLeft {l d : Nat} (r : Nat)
    (U : Matrix (Fin (l*d)) (Fin (l*d)) ℂ) : Matrix (Fin (l*r*d)) (Fin (l*r*d)) ℂ :=
  Matrix.of fun i j =>
    let x := (pack l r d).symm i
    let y := (pack l r d).symm j
    if x.1.2 = y.1.2 then U (productIndex x.1.1 x.2) (productIndex y.1.1 y.2) else 0

noncomputable def liftRight {r d : Nat} (l : Nat)
    (V : Matrix (Fin (r*d)) (Fin (r*d)) ℂ) : Matrix (Fin (l*r*d)) (Fin (l*r*d)) ℂ :=
  Matrix.of fun i j =>
    let x := (pack l r d).symm i
    let y := (pack l r d).symm j
    if x.1.1 = y.1.1 then V (productIndex x.1.2 x.2) (productIndex y.1.2 y.2) else 0

noncomputable def separate {l r d : Nat}
    (U : Matrix (Fin (l*d)) (Fin (l*d)) ℂ) (V : Matrix (Fin (r*d)) (Fin (r*d)) ℂ) :=
  liftLeft r U * liftRight l V

end SignalProduct
