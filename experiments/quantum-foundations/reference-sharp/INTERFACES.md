# Formal packet

Definitions used here come from [Kraus sums](../measurement-instrument/MixedInstrument.lean),
[channels](../channels/ChannelLayout.lean), [tests](../trace-distance/TestLayout.lean),
[joint indexing](../channel-testing/TestChannelLayout.lean) and [outcomes](../one-use/OneUseLayout.lean).

```lean
namespace ChannelTesting
open Matrix FiniteChannel StateTesting QITMarginal QITInstrument
open scoped ComplexOrder

variable {d f r : Nat}

abbrev ErrorIndex (d : Nat) := (Fin d × Fin d) × Bool

noncomputable def displacement (i j : Fin d) (b : Bool) : Mat d :=
  if b then Matrix.single i i 1 - Matrix.single j j 1
  else if i = j then 0 else Matrix.single i j 1

noncomputable def scaleError (d : Nat) : ℂ :=
  ((Real.sqrt (3 * ((d : ℝ) - 1)))⁻¹ : ℝ)

noncomputable def errors (d : Nat) : Family d d (Fintype.card (ErrorIndex d)) :=
  fun a =>
    let x := (Fintype.equivFin (ErrorIndex d)).symm a
    scaleError d • displacement x.1.1 x.1.2 x.2

noncomputable def disturbance (d : Nat) : Process d d where
  toFun X := branch (fun _ : Unit => errors d) X ()
  map_add' X Y := by simp only [branch, Matrix.mul_add, Matrix.add_mul, Finset.sum_add_distrib]
  map_smul' c X := by simp only [branch, Matrix.mul_smul, Matrix.smul_mul,
    Finset.smul_sum, RingHom.id_apply]

theorem disturbance_channel (hd : 2 ≤ d) :
    CP (disturbance d) ∧ TP (disturbance d)

theorem disturbance_marginal (hd : 2 ≤ d) (ρ : Mat d) :
    ρ.trace = 1 ∧ Vanishes (fun _ : Fin 1 => (1 : Mat d)) (errors d) ρ ↔
      ρ = (d : ℂ)⁻¹ • (1 : Mat d)

theorem disturbance_threshold (hd : 2 ≤ d) (r : Nat) :
    Feasible LinearMap.id (disturbance d) r ↔ d ≤ r

theorem perfect_value {Φ Ψ : Process d f} (hc : CP Φ) (ht : TP Φ) (hk : CP Ψ) (hu : TP Ψ)
    {p : ℝ} (hp : 0 ≤ p) (hq : p ≤ 1) (hd : 0 < d) (hr : 0 < r) :
    IsGreatest (outcomes Φ Ψ p r) 1 ↔ p = 0 ∨ p = 1 ∨ Feasible Φ Ψ r

theorem sharp_reference (hd : 2 ≤ d) {p : ℝ} (hp : 0 ≤ p) (hq : p ≤ 1) (hr : 0 < r) :
    ∃ a : ℝ, IsGreatest (outcomes LinearMap.id (disturbance d) p r) a ∧
      (a = 1 ↔ p = 0 ∨ p = 1 ∨ d ≤ r) ∧ (a < 1 ↔ 0 < p ∧ p < 1 ∧ r < d)

end ChannelTesting
```
