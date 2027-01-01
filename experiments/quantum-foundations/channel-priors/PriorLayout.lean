import QubitSeparation

namespace ChannelTesting
open Matrix FiniteChannel StateTesting
open scoped ComplexOrder

noncomputable def signZ : Mat 2 := !![1, 0; 0, -1]

noncomputable def bareValue (p : ℝ) : ℝ :=
  max (1 - p) (1 - (1 - p) * (8/25))

def scores (p : ℝ) (r : Nat) : Set ℝ :=
  {s | ∃ (X : Joint 2 r) (E : Mat (2 * r)), X.PosSemidef ∧ X.trace = 1 ∧ IsTest E ∧
    success p (readout LinearMap.id X) (readout qubitNoise X) E = s}

end ChannelTesting
