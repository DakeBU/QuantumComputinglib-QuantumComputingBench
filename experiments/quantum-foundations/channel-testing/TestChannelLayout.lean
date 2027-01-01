import NoLoss

namespace ChannelTesting
open Matrix FiniteChannel QITMarginal StateTesting
open scoped ComplexOrder Kronecker

variable {d f r m n : Nat}

abbrev Joint (d r : Nat) := Matrix (Fin d × Fin r) (Fin d × Fin r) ℂ

noncomputable def readout (Φ : Process d f) (X : Joint d r) : Mat (f * r) :=
  (amplify Φ X).submatrix finProdFinEquiv.symm finProdFinEquiv.symm

def Perfect (Φ Ψ : Process d f) (X : Joint d r) : Prop :=
  ∃ E, IsTest E ∧ success (1/2) (readout Φ X) (readout Ψ X) E = 1

def Feasible (Φ Ψ : Process d f) (r : Nat) : Prop :=
  ∃ X : Joint d r, X.PosSemidef ∧ X.trace = 1 ∧ Perfect Φ Ψ X

def Vanishes (K : Family d f m) (L : Family d f n) (ρ : Mat d) : Prop :=
  ∀ i j, (ρ * ((K i)ᴴ * L j)).trace = 0

end ChannelTesting
