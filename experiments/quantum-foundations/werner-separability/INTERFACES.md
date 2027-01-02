# Product mixtures and the exchange witness

```lean
import InvariantStates
import TestBounds

namespace FiniteTwirl
open Matrix FiniteChannel
open scoped ComplexOrder Kronecker

variable {G : Type} [Group G] [Fintype G] {d : Nat}

def ProductMixture (X : Mat (d * d)) : Prop :=
  ∃ (n : ℕ) (w : Fin n → ℝ) (A B : Fin n → Mat d),
    (∀ i, 0 ≤ w i) ∧ (∑ i, w i) = 1 ∧
    (∀ i, (A i).PosSemidef ∧ (A i).trace = 1 ∧ (B i).PosSemidef ∧ (B i).trace = 1) ∧
    X = ∑ i, (w i : ℂ) • jointInput (A i) (B i)

theorem mixture_witness {X : Mat (d * d)} (h : ProductMixture X) :
    0 ≤ (exchange d * X).trace.re

theorem product_orbit (U : G →* Mat d) (hu : ∀ g, (U g)ᴴ * U g = 1)
    {A B : Mat d} (ha : A.PosSemidef) (ta : A.trace = 1)
    (hb : B.PosSemidef) (tb : B.trace = 1) :
    ProductMixture (pairAverage U (jointInput A B))

theorem realize_overlap (hd : 1 < d) {s : ℝ} (hs : s ∈ Set.Icc (0 : ℝ) 1) :
    ∃ A B : Mat d, A.PosSemidef ∧ A.trace = 1 ∧ B.PosSemidef ∧
      B.trace = 1 ∧ (A * B).trace = (s : ℂ)

theorem werner_separable_iff (hd : 1 < d) (U : G →* Mat d) (hu : ∀ g, (U g)ᴴ * U g = 1)
    (hm : fourthMoment U = 2) {s : ℝ} (hs : s ∈ Set.Icc (-1 : ℝ) 1) :
    ProductMixture (werner d 1 (s : ℂ)) ↔ 0 ≤ s

theorem invariant_separable_iff (hd : 1 < d) (U : G →* Mat d) (hu : ∀ g, (U g)ᴴ * U g = 1)
    (hm : fourthMoment U = 2) {X : Mat (d * d)} (hp : X.PosSemidef) (ht : X.trace = 1)
    (hinv : ∀ g, tensorSquare (U g) * X = X * tensorSquare (U g)) :
    ProductMixture X ↔ 0 ≤ (exchange d * X).trace.re

end FiniteTwirl
```
