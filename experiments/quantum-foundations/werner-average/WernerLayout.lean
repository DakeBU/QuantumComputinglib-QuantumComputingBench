import MomentTest

namespace FiniteTwirl
open Matrix FiniteChannel
open scoped ComplexOrder Kronecker

variable {G : Type} [Group G] [Fintype G] {d : Nat}

noncomputable def jointInput (A B : Mat d) : Mat (d * d) :=
  (A ⊗ₖ B).submatrix finProdFinEquiv.symm finProdFinEquiv.symm

noncomputable def pairAverage (U : G →* Mat d) (X : Mat (d * d)) : Mat (d * d) :=
  (Fintype.card G : ℂ)⁻¹ •
    ∑ g, tensorSquare (U g) * X * (tensorSquare (U g))ᴴ

noncomputable def werner (d : Nat) (t s : ℂ) : Mat (d * d) :=
  (((d : ℂ) * t - s) / (d * ((d : ℂ) ^ 2 - 1))) • (1 : Mat (d * d)) +
  (((d : ℂ) * s - t) / (d * ((d : ℂ) ^ 2 - 1))) • exchange d

end FiniteTwirl
