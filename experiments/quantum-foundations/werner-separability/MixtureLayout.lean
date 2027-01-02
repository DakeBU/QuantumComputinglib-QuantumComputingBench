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

end FiniteTwirl
