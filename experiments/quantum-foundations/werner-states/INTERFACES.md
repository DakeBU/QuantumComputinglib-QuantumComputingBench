# Swap and density interfaces

```lean
import WernerTest

namespace FiniteTwirl
open Matrix FiniteChannel
open scoped ComplexOrder

variable {G : Type} [Group G] [Fintype G] {d : Nat}

theorem exchange_adjoint (d : Nat) : (exchange d)ᴴ = exchange d

theorem swap_expectation {X : Mat (d * d)} (hp : X.PosSemidef) (ht : X.trace = 1) :
    ∃ s : ℝ, s ∈ Set.Icc (-1 : ℝ) 1 ∧ (exchange d * X).trace = (s : ℂ)

theorem werner_readout (hd : 1 < d) (t s : ℂ) :
    (werner d t s).trace = t ∧ (exchange d * werner d t s).trace = s

theorem werner_positive (hd : 1 < d) (s : ℂ) :
    (werner d 1 s).PosSemidef ↔
      ∃ r : ℝ, r ∈ Set.Icc (-1 : ℝ) 1 ∧ s = (r : ℂ)

theorem invariant_states (hd : 1 < d) (U : G →* Mat d) (hu : ∀ g, (U g)ᴴ * U g = 1)
    (hm : fourthMoment U = 2) (X : Mat (d * d)) :
    X.PosSemidef ∧ X.trace = 1 ∧
        (∀ g, tensorSquare (U g) * X = X * tensorSquare (U g)) ↔
      ∃! r : ℝ, r ∈ Set.Icc (-1 : ℝ) 1 ∧ X = werner d 1 (r : ℂ)

end FiniteTwirl
```
