# Formal context

Lean 4.33.0. Reconstruct the mathematics of the two interfaces, including
quantifiers, conventions, degenerate cases and the limits of the conclusions.

```lean
import QuantumBlockEncoding.ConcreteSemantics
import Mathlib.Analysis.Complex.Basic
import Mathlib.LinearAlgebra.Matrix.PosDef
import Mathlib.LinearAlgebra.Matrix.Trace

open scoped ComplexOrder
open QuantumBlockEncoding.ConcreteSemantics

namespace QITFirstSlice

theorem pureState_density {d : Nat}
    (ψ : QuantumBlockEncoding.ConcreteSemantics.StateVector d ℂ)
    (hnorm : star ψ ⬝ᵥ ψ = 1) :
    (Matrix.vecMulVec ψ (star ψ)).PosSemidef ∧
      (Matrix.vecMulVec ψ (star ψ)).trace = 1

theorem pureState_projector {d : Nat}
    (ψ : QuantumBlockEncoding.ConcreteSemantics.StateVector d ℂ)
    (hnorm : star ψ ⬝ᵥ ψ = 1) :
    Matrix.vecMulVec ψ (star ψ) * Matrix.vecMulVec ψ (star ψ) =
      Matrix.vecMulVec ψ (star ψ)

end QITFirstSlice
```

In the opened project namespace, the carrier is defined by

```lean
abbrev StateVector (dimension : Nat) (α : Type u) :=
  Fin dimension -> α
```

The star operation on functions acts pointwise, and on complex numbers it
is conjugation. The dot product is bilinear without an implicit star.
`Matrix.vecMulVec x y` has entries `x i * y j`. The matrix product is the
usual row by column product. The trace sums the diagonal. For complex
matrices `PosSemidef` requires Hermiticity and nonnegative quadratic
forms, with the order from `ComplexOrder` (nonnegative real axis).
