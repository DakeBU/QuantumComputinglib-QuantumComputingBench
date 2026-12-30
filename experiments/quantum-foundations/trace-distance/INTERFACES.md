# Statement packet

The aliases from the imported modules are expanded here for reading.
`Mat d` means a complex square matrix on `Fin d`. A `Process d f` is a
complex-linear map from `Mat d` to `Mat f`. `TP` preserves the ordinary
trace on all matrices and `CP` requires positivity under extension by
the identity on every finite reference space. `CFC.abs X` is the
positive square root of the product of the adjoint of X with X.

```lean
import ChannelLift
import Mathlib.Analysis.Matrix.Order
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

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

theorem variational {H : Mat d} (hH : H.IsHermitian) :
    (∀ E, IsTest E → gain E H ≤ (mass H + H.trace.re) / 2) ∧
    ∃ E, IsTest E ∧ E * E = E ∧ gain E H = (mass H + H.trace.re) / 2

theorem binary_optimum {ρ σ : Mat d} (hρ : ρ.PosSemidef) (hσ : σ.PosSemidef)
    (tρ : ρ.trace = 1) (tσ : σ.trace = 1) {p : ℝ} (hp : 0 ≤ p) (hq : p ≤ 1) :
    let b := (1 + mass (p • ρ - (1 - p) • σ)) / 2
    (∀ E, IsTest E → success p ρ σ E ≤ b) ∧
    ∃ E, IsTest E ∧ E * E = E ∧ success p ρ σ E = b

theorem gap_test {ρ σ : Mat d} (hρ : ρ.IsHermitian) (hσ : σ.IsHermitian)
    (t : ρ.trace = σ.trace) :
    (∀ E, IsTest E → gain E ρ - gain E σ ≤ gap ρ σ) ∧
    ∃ E, IsTest E ∧ E * E = E ∧ gain E ρ - gain E σ = gap ρ σ

theorem positive_contraction {Φ : Process d f}
    (hp : ∀ X, X.PosSemidef → (Φ X).PosSemidef) (ht : TP Φ)
    {H : Mat d} (hH : H.IsHermitian) : mass (Φ H) ≤ mass H

theorem channel_contraction {Φ : Process d f} (hc : CP Φ) (ht : TP Φ)
    {ρ σ : Mat d} (hρ : ρ.IsHermitian) (hσ : σ.IsHermitian) :
    gap (Φ ρ) (Φ σ) ≤ gap ρ σ

end StateTesting
```
