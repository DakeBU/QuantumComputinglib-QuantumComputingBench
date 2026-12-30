import Mathlib.Analysis.Matrix.PosDef
import Mathlib.LinearAlgebra.Matrix.Kronecker
import Mathlib.Analysis.InnerProductSpace.PiL2

namespace QITMarginal
open scoped ComplexOrder Kronecker

noncomputable def traceRight {D R : Type*} [Fintype R]
    (X : Matrix (D × R) (D × R) ℂ) : Matrix D D ℂ :=
  Matrix.of fun i j => ∑ k, X (i, k) (j, k)

end QITMarginal
