# Finite Werner average

```lean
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

theorem exchange_laws (d : Nat) :
    exchange d * exchange d = 1 ∧ (exchange d).trace = (d : ℂ)

theorem product_readout (A B : Mat d) :
    (jointInput A B).trace = A.trace * B.trace ∧
    (exchange d * jointInput A B).trace = (A * B).trace

theorem reconstruct (hd : 1 < d) (Y : Mat (d * d)) :
    Y ∈ pairSpan d ↔ Y = werner d Y.trace (exchange d * Y).trace

theorem pair_invariants (U : G →* Mat d) (hu : ∀ g, (U g)ᴴ * U g = 1)
    (X : Mat (d * d)) :
    (pairAverage U X).trace = X.trace ∧
    (exchange d * pairAverage U X).trace = (exchange d * X).trace

theorem werner_test (hd : 1 < d) (U : G →* Mat d) (hu : ∀ g, (U g)ᴴ * U g = 1) :
    fourthMoment U = 2 ↔
      ∀ X : Mat (d * d), pairAverage U X = werner d X.trace (exchange d * X).trace

theorem product_average (hd : 1 < d) (U : G →* Mat d) (hu : ∀ g, (U g)ᴴ * U g = 1)
    (hm : fourthMoment U = 2) (A B : Mat d) :
    pairAverage U (jointInput A B) = werner d (A.trace * B.trace) (A * B).trace

end FiniteTwirl
```
