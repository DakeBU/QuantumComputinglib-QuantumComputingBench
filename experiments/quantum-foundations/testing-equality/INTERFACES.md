# Statement packet

All integer dimensions are natural numbers and may be zero.
`Mat d` is the complex square matrix type indexed by `Fin d`.
`Process d f` is a complex-linear map from `Mat d` to `Mat f`.
`TP` means preservation of the ordinary trace on every input.
`CP` means positivity after tensoring with the identity on each finite
reference space. Products in the statements are matrix products.
Definitions below are reproduced from the existing testing layer.

```lean
namespace StateTesting
open Matrix FiniteChannel
open scoped MatrixOrder ComplexOrder

variable {d f : Nat}

def IsTest (E : Mat d) : Prop := E.PosSemidef ∧ (1 - E).PosSemidef

noncomputable def mass (H : Mat d) : ℝ := (CFC.abs H).trace.re

noncomputable def gap (ρ σ : Mat d) : ℝ := mass (ρ - σ) / 2

noncomputable def gain (E H : Mat d) : ℝ := (E * H).trace.re

noncomputable def success (p : ℝ) (ρ σ E : Mat d) : ℝ :=
  p * gain E ρ + (1 - p) * gain (1 - E) σ

theorem gain_zero_iff {A B : Mat d} (ha : A.PosSemidef) (hb : B.PosSemidef) :
    gain A B = 0 ↔ A * B = 0

theorem saturate_iff {E P N : Mat d} (he : IsTest E) (hp : P.PosSemidef)
    (hn : N.PosSemidef) :
    gain E (P - N) = P.trace.re ↔ E * P = P ∧ E * N = 0

theorem mass_add_iff {P N : Mat d} (hp : P.PosSemidef) (hn : N.PosSemidef) :
    mass (P - N) = P.trace.re + N.trace.re ↔ P * N = 0

theorem perfect_iff {ρ σ : Mat d} (hρ : ρ.PosSemidef) (hσ : σ.PosSemidef)
    (tρ : ρ.trace = 1) (tσ : σ.trace = 1) {p : ℝ} (hp : 0 ≤ p) (hq : p ≤ 1) :
    (∃ E, IsTest E ∧ success p ρ σ E = 1) ↔ p = 0 ∨ p = 1 ∨ ρ * σ = 0

theorem positive_equality {Φ : Process d f}
    (hp : ∀ X, X.PosSemidef → (Φ X).PosSemidef) (ht : TP Φ)
    {P N : Mat d} (hP : P.PosSemidef) (hN : N.PosSemidef) (orth : P * N = 0) :
    mass (Φ (P - N)) = mass (P - N) ↔ Φ P * Φ N = 0

theorem channel_equality {Φ : Process d f} (hc : CP Φ) (ht : TP Φ)
    {ρ σ : Mat d} (hρ : ρ.IsHermitian) (hσ : σ.IsHermitian) :
    ∃ P N : Mat d, P.PosSemidef ∧ N.PosSemidef ∧ P * N = 0 ∧ ρ - σ = P - N ∧
      (gap (Φ ρ) (Φ σ) = gap ρ σ ↔ Φ P * Φ N = 0)

end StateTesting
```
