import DisturbanceChannel
import ErrorKernel
import CertainOutcome

namespace ChannelTesting
open Matrix FiniteChannel StateTesting QITMarginal QITInstrument
open scoped ComplexOrder

variable {d f r : Nat}

theorem disturbance_marginal (hd : 2 ≤ d) (ρ : Mat d) :
    ρ.trace = 1 ∧ Vanishes (fun _ : Fin 1 => (1 : Mat d)) (errors d) ρ ↔
      ρ = (d : ℂ)⁻¹ • (1 : Mat d) := by
  exact error_kernel (by omega) (scale_nonzero hd) ρ

private theorem id_family :
    Represents (LinearMap.id : Process d d) (fun _ : Fin 1 => (1 : Mat d)) := by
  intro X
  simp [branch]

theorem disturbance_threshold (hd : 2 ≤ d) (r : Nat) :
    Feasible LinearMap.id (disturbance d) r ↔ d ≤ r := by
  have nz : (d : ℂ) ≠ 0 := Nat.cast_ne_zero.mpr (by omega)
  let τ := (d : ℂ)⁻¹ • (1 : Mat d)
  have rank : τ.rank = d := by
    rw [show τ = (d : ℂ)⁻¹ • (1 : Mat d) from rfl,
      rank_smul_of_mem_nonZeroDivisors _ (mem_nonZeroDivisors_of_ne_zero (inv_ne_zero nz)),
      rank_one, Fintype.card_fin]
  have hv : Represents (disturbance d) (errors d) := fun _ => rfl
  rw [dimension_iff id_family hv (fun _ => rfl) (disturbance_channel hd).2 r]
  constructor
  · rintro ⟨ρ, _, t, h, z⟩
    have eq : ρ = τ := (disturbance_marginal hd ρ).mp ⟨t, z⟩
    rwa [eq, rank] at h
  · intro h
    have hτ : τ.PosSemidef :=
      PosSemidef.one.smul (by simp)
    obtain ⟨t, z⟩ := (disturbance_marginal hd τ).mpr rfl
    exact ⟨τ, hτ, t, rank.le.trans h, z⟩

theorem sharp_reference (hd : 2 ≤ d) {p : ℝ} (hp : 0 ≤ p) (hq : p ≤ 1) (hr : 0 < r) :
    ∃ a : ℝ, IsGreatest (outcomes LinearMap.id (disturbance d) p r) a ∧
      (a = 1 ↔ p = 0 ∨ p = 1 ∨ d ≤ r) ∧ (a < 1 ↔ 0 < p ∧ p < 1 ∧ r < d) := by
  have hc : CP (LinearMap.id : Process d d) := represents_cp id_family
  have ht : TP (LinearMap.id : Process d d) := fun _ => rfl
  obtain ⟨hk, hu⟩ := disturbance_channel hd
  have pos : 0 < d := by omega
  obtain ⟨v, _, _, _, _, _, best⟩ := one_use_optimum hc ht hk hu hp hq pos hr
  let a := pureScore LinearMap.id (disturbance d) p v
  have le : a ≤ 1 := score_le_one hc ht hk hu hp hq best.1
  have hit : a = 1 ↔ p = 0 ∨ p = 1 ∨ d ≤ r := by
    rw [← disturbance_threshold hd, ← perfect_value hc ht hk hu hp hq pos hr]
    exact ⟨fun eq => eq ▸ (show IsGreatest (outcomes _ _ _ _) a from best), best.unique⟩
  refine ⟨a, best, hit, ?_⟩
  rw [le.lt_iff_ne, Ne, hit, not_or, not_or, not_le, hp.lt_iff_ne, hq.lt_iff_ne,
    ne_comm (a := (0 : ℝ))]

end ChannelTesting
