# Two-copy statements

```lean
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

theorem dimension_average (U : G →* Mat d) (hu : ∀ g, (U g)ᴴ * U g = 1) :
    characterMass U / Fintype.card G =
      (Module.finrank ℂ (LinearMap.range (average U)) : ℝ)

theorem gap_or_uniform (hd : 0 < d) (U : G →* Mat d) (hu : ∀ g, (U g)ᴴ * U g = 1) :
    uniform (average U) ∨ 2 ≤ characterMass U / Fintype.card G

theorem pair_representation (U : G →* Mat d) (hu : ∀ g, (U g)ᴴ * U g = 1) :
    ∃ V : G →* Mat (d * d), (∀ g, V g = tensorSquare (U g)) ∧
      (∀ g, (V g)ᴴ * V g = 1) ∧ characterMass V / Fintype.card G = fourthMoment U

theorem exchange_commutes (A : Mat d) :
    tensorSquare A * exchange d = exchange d * tensorSquare A

theorem pair_dimension (hd : 1 < d) :
    Module.finrank ℂ (pairSpan d) = 2

theorem fourth_moment_test (hd : 1 < d) (U : G →* Mat d) (hu : ∀ g, (U g)ᴴ * U g = 1) :
    2 ≤ fourthMoment U ∧
    (fourthMoment U = 2 ↔
      ∀ X : Mat (d * d), (∀ g, tensorSquare (U g) * X = X * tensorSquare (U g)) ↔
        X ∈ pairSpan d) ∧
    (fourthMoment U ≠ 2 → 3 ≤ fourthMoment U)

end FiniteTwirl
```
