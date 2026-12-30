# Formal context v1

Lean 4.33.0. Use the following signatures and definition to reconstruct the
mathematics, hypotheses and limits.

```lean
import Mathlib.Analysis.Matrix.PosDef
import Mathlib.LinearAlgebra.Matrix.Kronecker
import Mathlib.Analysis.InnerProductSpace.PiL2

namespace QITMarginal
open scoped ComplexOrder Kronecker

noncomputable def traceRight {D R : Type*} [Fintype R]
    (X : Matrix (D × R) (D × R) ℂ) : Matrix D D ℂ :=
  Matrix.of fun i j => ∑ k, X (i, k) (j, k)

theorem characterize {D R : Type*} [Fintype D] [DecidableEq D]
    [Fintype R] [DecidableEq R] (X : Matrix (D × R) (D × R) ℂ) (Y : Matrix D D ℂ) :
    Y = traceRight X ↔ ∀ M : Matrix D D ℂ,
      (X * (M ⊗ₖ (1 : Matrix R R ℂ))).trace = (Y * M).trace

theorem purification_iff {d r : Nat} (ρ : Matrix (Fin d) (Fin d) ℂ)
    (hp : ρ.PosSemidef) (ht : ρ.trace = 1) :
    (∃ ψ : Fin d × Fin r → ℂ, star ψ ⬝ᵥ ψ = 1 ∧
      traceRight (Matrix.vecMulVec ψ (star ψ)) = ρ) ↔ ρ.rank ≤ r

theorem purification_isometry {d r s : Nat} (ψ : Fin d × Fin r → ℂ)
    (φ : Fin d × Fin s → ℂ) (hrs : r ≤ s)
    (he : traceRight (Matrix.vecMulVec ψ (star ψ)) =
      traceRight (Matrix.vecMulVec φ (star φ))) :
    ∃ V : EuclideanSpace ℂ (Fin r) →ₗᵢ[ℂ] EuclideanSpace ℂ (Fin s),
      ∀ i, V (WithLp.toLp 2 (fun k => ψ (i, k))) = WithLp.toLp 2 (fun k => φ (i, k))

end QITMarginal
```

All matrices act on columns. The Kronecker product uses the displayed
pair order. Trace sums the diagonal. Rank is the natural number dimension
of the complex linear range. PosSemidef requires Hermiticity and
nonnegative quadratic forms in the complex real-axis order. Star on
functions is pointwise complex conjugation. The dot product is bilinear
and `Matrix.vecMulVec x y` has entries `x i * y j`. The notation
`WithLp.toLp 2` equips a finite coordinate function with the Euclidean
space structure. The arrow `→ₗᵢ[ℂ]` denotes a complex-linear isometry,
with no surjectivity field.
