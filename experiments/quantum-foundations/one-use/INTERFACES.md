# Formal packet

Use [matrices and channels](../channels/ChannelLayout.lean),
[state testing](../trace-distance/TestLayout.lean) and
[joint indexing](../channel-testing/TestChannelLayout.lean).
The real upper bounds and greatest elements have their usual order meanings.

```lean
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

theorem pure_ceiling {Φ Ψ : Process d f} (hc : CP Φ) (ht : TP Φ) (hk : CP Ψ) (hu : TP Ψ)
    {p : ℝ} (hp : 0 ≤ p) (hq : p ≤ 1) (b : ℝ) :
    b ∈ upperBounds (outcomes Φ Ψ p r) ↔
      ∀ v : Fin d × Fin r → ℂ, star v ⬝ᵥ v = 1 → pureScore Φ Ψ p v ≤ b

theorem one_use_optimum {Φ Ψ : Process d f} (hc : CP Φ) (ht : TP Φ) (hk : CP Ψ) (hu : TP Ψ)
    {p : ℝ} (hp : 0 ≤ p) (hq : p ≤ 1) (hd : 0 < d) (hr : 0 < r) :
    ∃ (v : Fin d × Fin r → ℂ) (E : Mat (f * r)), star v ⬝ᵥ v = 1 ∧
      IsTest E ∧ E * E = E ∧
      success p (readout Φ (vecMulVec v (star v))) (readout Ψ (vecMulVec v (star v))) E =
        pureScore Φ Ψ p v ∧ IsGreatest (outcomes Φ Ψ p r) (pureScore Φ Ψ p v)

theorem ensemble_equality {Φ Ψ : Process d f} {p b : ℝ}
    (hb : b ∈ upperBounds (outcomes Φ Ψ p r)) {E : Mat (f * r)} (he : IsTest E)
    {ι : Type} [Fintype ι] (w : ι → ℝ) (v : ι → Fin d × Fin r → ℂ)
    (hw : ∀ i, 0 ≤ w i) (tw : ∑ i, w i = 1) (hv : ∀ i, star (v i) ⬝ᵥ v i = 1) :
    let P := fun i => vecMulVec (v i) (star (v i))
    let X := ∑ i, w i • P i
    success p (readout Φ X) (readout Ψ X) E = b ↔
      ∀ i, 0 < w i → success p (readout Φ (P i)) (readout Ψ (P i)) E = b

end ChannelTesting
```
