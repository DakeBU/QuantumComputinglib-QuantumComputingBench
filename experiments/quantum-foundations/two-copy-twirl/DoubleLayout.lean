import CharacterTest
import Mathlib.LinearAlgebra.Trace
import Mathlib.LinearAlgebra.Matrix.Basis
import Mathlib.LinearAlgebra.Matrix.Kronecker

namespace FiniteTwirl
open Matrix FiniteChannel
open scoped ComplexOrder Kronecker

variable {G : Type} [Group G] [Fintype G] {d : Nat}

noncomputable def fourthMoment (U : G →* Mat d) : ℝ :=
  (∑ g : G, ‖(U g).trace‖ ^ 4) / Fintype.card G

noncomputable def tensorSquare {d : Nat} (A : Mat d) : Mat (d * d) :=
  (A ⊗ₖ A).submatrix finProdFinEquiv.symm finProdFinEquiv.symm

noncomputable def exchange (d : Nat) : Mat (d * d) :=
  Matrix.of fun p q =>
    if (finProdFinEquiv (m := d) (n := d)).symm p =
      ((finProdFinEquiv (m := d) (n := d)).symm q).swap then 1 else 0

def pairSpan (d : Nat) : Submodule ℂ (Mat (d * d)) :=
  Submodule.span ℂ {(1 : Mat (d * d)), exchange d}

end FiniteTwirl
