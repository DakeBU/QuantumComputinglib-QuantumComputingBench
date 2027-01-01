# Formal input packet

Use the literal channels, matrices and tests below. The output index
pairs a system coordinate with a reference coordinate in that order.

```lean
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

theorem pure_iff {Φ Ψ : Process d f} {K : Family d f m} {L : Family d f n}
    (hk : Represents Φ K) (hl : Represents Ψ L) (ht : TP Φ) (hu : TP Ψ)
    {ψ : Fin d × Fin r → ℂ} (hψ : star ψ ⬝ᵥ ψ = 1) :
    Perfect Φ Ψ (vecMulVec ψ (star ψ)) ↔
      Vanishes K L (traceRight (vecMulVec ψ (star ψ)))

theorem dimension_iff {Φ Ψ : Process d f} {K : Family d f m} {L : Family d f n}
    (hk : Represents Φ K) (hl : Represents Ψ L) (ht : TP Φ) (hu : TP Ψ) (r : Nat) :
    Feasible Φ Ψ r ↔
      ∃ ρ : Mat d, ρ.PosSemidef ∧ ρ.trace = 1 ∧ ρ.rank ≤ r ∧ Vanishes K L ρ

theorem reference_bound {Φ Ψ : Process d f} (hp : CP Φ) (hq : CP Ψ)
    (ht : TP Φ) (hu : TP Ψ) :
    (∃ r, Feasible Φ Ψ r) ↔ Feasible Φ Ψ d

end ChannelTesting
```

For the ambient notation see [channel operations](../channels/ChannelLayout.lean),
[the Kraus sum](../measurement-instrument/MixedInstrument.lean),
[partial trace](../purification/MarginalBase.lean) and
[testing primitives](../trace-distance/TestLayout.lean).
