import TestChannelLayout

namespace ChannelTesting
open Matrix FiniteChannel StateTesting QITMarginal
open scoped ComplexOrder

variable {d f r s : Nat}

def outcomes (Φ Ψ : Process d f) (p : ℝ) (r : Nat) : Set ℝ :=
  {u | ∃ (X : Joint d r) (E : Mat (f * r)), X.PosSemidef ∧ X.trace = 1 ∧ IsTest E ∧
    success p (readout Φ X) (readout Ψ X) E = u}

noncomputable def pureScore (Φ Ψ : Process d f) (p : ℝ) (v : Fin d × Fin r → ℂ) : ℝ :=
  let X := vecMulVec v (star v)
  (1 + mass (p • readout Φ X - (1 - p) • readout Ψ X)) / 2

end ChannelTesting
