# Formal context v1

Lean 4.33.0. Reconstruct the following propositions from their signatures.

```lean
import FirstSlice
import Mathlib.Analysis.Matrix.PosDef
import Mathlib.LinearAlgebra.Matrix.Rank
import Mathlib.Analysis.Convex.Extreme

namespace QITFirstSlice
open scoped ComplexOrder
open QuantumBlockEncoding.ConcreteSemantics

variable {d : Nat} (ρ : FiniteMatrix d d ℂ)

theorem extreme_iff_vector :
    ρ ∈ ({A : FiniteMatrix d d ℂ | A.PosSemidef ∧ A.trace = 1} : Set _).extremePoints ℝ ↔
      ∃ ψ : StateVector d ℂ, star ψ ⬝ᵥ ψ = 1 ∧ ρ = Matrix.vecMulVec ψ (star ψ)

theorem rank_one_iff_vector (hp : ρ.PosSemidef) (ht : ρ.trace = 1) :
    ρ.rank = 1 ↔
      ∃ ψ : StateVector d ℂ, star ψ ⬝ᵥ ψ = 1 ∧ ρ = Matrix.vecMulVec ψ (star ψ)

theorem extreme_iff_rank_one (hp : ρ.PosSemidef) (ht : ρ.trace = 1) :
    ρ ∈ ({A : FiniteMatrix d d ℂ | A.PosSemidef ∧ A.trace = 1} : Set _).extremePoints ℝ ↔
      ρ.rank = 1

end QITFirstSlice
```

The aliases `FiniteMatrix m n α` and `StateVector n α` reduce to
`Matrix (Fin m) (Fin n) α` and `Fin n → α`. The matrix acts on columns.
Rank is the natural number dimension of the range of that complex linear
map. The trace sums diagonal entries. PosSemidef means Hermitian with
nonnegative quadratic form in the complex real-axis order. The vector
star is pointwise conjugation. The dot product is bilinear. The outer
product `Matrix.vecMulVec x y` has entries `x i * y j`.
Membership in `S.extremePoints ℝ` is membership in S together with
the condition that for all X,Y in S, if the point belongs to their
open real segment then X equals the point. The segment uses strictly
positive real coefficients adding to one.
