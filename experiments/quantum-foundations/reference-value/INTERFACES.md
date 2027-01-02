# Formal packet

Use [maps](../channels/ChannelLayout.lean), [marginal](../purification/MarginalBase.lean),
[tests](../trace-distance/TestLayout.lean), [output indexing](../channel-testing/TestChannelLayout.lean)
and [score definitions](../one-use/OneUseLayout.lean).

```lean
namespace ChannelTesting
open Matrix FiniteChannel StateTesting QITMarginal
open scoped ComplexOrder

variable {d f r s : Nat}

theorem same_value {Φ Ψ : Process d f} (hc : CP Φ) (ht : TP Φ) (hk : CP Ψ) (hu : TP Ψ)
    {p : ℝ} (hp : 0 ≤ p) (hq : p ≤ 1)
    (v : Fin d × Fin r → ℂ) (w : Fin d × Fin s → ℂ)
    (hsame : traceRight (vecMulVec v (star v)) = traceRight (vecMulVec w (star w))) :
    pureScore Φ Ψ p v = pureScore Φ Ψ p w

theorem rank_ceiling {Φ Ψ : Process d f} (hc : CP Φ) (ht : TP Φ) (hk : CP Ψ) (hu : TP Ψ)
    {p : ℝ} (hp : 0 ≤ p) (hq : p ≤ 1) (b : ℝ) :
    b ∈ upperBounds (outcomes Φ Ψ p r) ↔
      ∀ v : Fin d × Fin d → ℂ, star v ⬝ᵥ v = 1 →
        (traceRight (vecMulVec v (star v))).rank ≤ r → pureScore Φ Ψ p v ≤ b

theorem budget_values {Φ Ψ : Process d f} (hc : CP Φ) (ht : TP Φ) (hk : CP Ψ) (hu : TP Ψ)
    {p : ℝ} (hp : 0 ≤ p) (hq : p ≤ 1) (hd : 0 < d) (hr : 0 < r) (hrs : r ≤ s) :
    ∃ a b : ℝ, IsGreatest (outcomes Φ Ψ p r) a ∧ IsGreatest (outcomes Φ Ψ p s) b ∧
      a ≤ b ∧ (d ≤ r → a = b)

theorem saturation_witness {Φ Ψ : Process d f} (hc : CP Φ) (ht : TP Φ) (hk : CP Ψ) (hu : TP Ψ)
    {p : ℝ} (hp : 0 ≤ p) (hq : p ≤ 1) (hd : 0 < d) (hr : 0 < r)
    {b : ℝ} (hb : IsGreatest (outcomes Φ Ψ p d) b) :
    IsGreatest (outcomes Φ Ψ p r) b ↔
      ∃ v : Fin d × Fin d → ℂ, star v ⬝ᵥ v = 1 ∧
        (traceRight (vecMulVec v (star v))).rank ≤ r ∧ pureScore Φ Ψ p v = b

end ChannelTesting
```
