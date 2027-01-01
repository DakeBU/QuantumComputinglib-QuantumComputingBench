# Formal packet

Read with the existing [operators and Kraus conventions](../channels/ChannelLayout.lean),
[branch sum](../measurement-instrument/MixedInstrument.lean),
[test definitions](../trace-distance/TestLayout.lean),
[joint index convention](../channel-testing/TestChannelLayout.lean)
and only the definitions of `qubitErrors` and `qubitNoise` at the
[top of the previous example](../channel-testing/QubitSeparation.lean).

```lean
namespace ChannelTesting
open Matrix FiniteChannel StateTesting
open scoped ComplexOrder

noncomputable def signZ : Mat 2 := !![1, 0; 0, -1]

noncomputable def bareValue (p : ℝ) : ℝ :=
  max (1 - p) (1 - (1 - p) * (8/25))

def scores (p : ℝ) (r : Nat) : Set ℝ :=
  {s | ∃ (X : Joint 2 r) (E : Mat (2 * r)), X.PosSemidef ∧ X.trace = 1 ∧ IsTest E ∧
    success p (readout LinearMap.id X) (readout qubitNoise X) E = s}

theorem bare_equality {ρ E : Mat 2} (hρ : ρ.PosSemidef) (tρ : ρ.trace = 1)
    (he : IsTest E) {p : ℝ} (hp : 0 ≤ p) (hq : p ≤ 1) :
    success p ρ (qubitNoise ρ) E = bareValue p ↔
      if p < 8/33 then E = 0
      else if p = 8/33 then E * (1 - ρ) = 0 ∧ E * (signZ * ρ * signZᴴ) = 0
      else if p < 1 then E = ρ ∧ ρ * ρ = ρ ∧ ρ * (signZ * ρ * signZᴴ) = 0
      else E * ρ = ρ

theorem one_use_value {p : ℝ} (hp : 0 ≤ p) (hq : p ≤ 1) {r : Nat} (hr : 0 < r) :
    IsGreatest (scores p r) (if r = 1 then bareValue p else 1)

theorem peak_advantage {p : ℝ} (hp : 0 ≤ p) (hq : p ≤ 1)
    {u v : ℝ} (hu : IsGreatest (scores p 1) u) (hv : IsGreatest (scores p 2) v) :
    v - u ≤ 8/33 ∧ (v - u = 8/33 ↔ p = 8/33)

theorem balanced_values :
    IsGreatest (scores (1/2) 1) (21/25) ∧ IsGreatest (scores (1/2) 2) 1

end ChannelTesting
```
