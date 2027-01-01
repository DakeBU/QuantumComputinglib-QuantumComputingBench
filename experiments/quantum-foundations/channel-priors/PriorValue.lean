import BarePrior
import ReferenceBridge

namespace ChannelTesting
open Matrix FiniteChannel StateTesting
open scoped ComplexOrder

theorem bare_maximum {p : ℝ} (hp : 0 ≤ p) (hq : p ≤ 1) :
    IsGreatest (scores p 1) (bareValue p) := by
  rw [single_scores]
  constructor
  · obtain ⟨ρ, hρ, tρ, sq, z⟩ := balanced_probe
    by_cases lo : p < 8/33
    · have h0 : IsTest (0 : Mat 2) := ⟨PosSemidef.zero, by rw [sub_zero]; exact PosSemidef.one⟩
      refine ⟨ρ, 0, hρ, tρ, h0, (bare_equality hρ tρ h0 hp hq).mpr ?_⟩
      rw [if_pos lo]
    · have he : IsTest ρ := ⟨hρ, complement_positive hρ tρ⟩
      refine ⟨ρ, ρ, hρ, tρ, he, (bare_equality hρ tρ he hp hq).mpr ?_⟩
      rw [if_neg lo]
      split
      · exact ⟨by rw [Matrix.mul_sub, mul_one, sq, sub_self], z⟩
      · split
        · exact ⟨rfl, sq, z⟩
        · exact sq
  · rintro _ ⟨ρ, E, hρ, tρ, he, rfl⟩
    exact bare_bound hρ tρ he hq

theorem one_use_value {p : ℝ} (hp : 0 ≤ p) (hq : p ≤ 1) {r : Nat} (hr : 0 < r) :
    IsGreatest (scores p r) (if r = 1 then bareValue p else 1) := by
  split
  · next h =>
    subst r
    exact bare_maximum hp hq
  · exact assisted_scores hp hq (by omega)

theorem peak_advantage {p : ℝ} (hp : 0 ≤ p) (hq : p ≤ 1)
    {u v : ℝ} (hu : IsGreatest (scores p 1) u) (hv : IsGreatest (scores p 2) v) :
    v - u ≤ 8/33 ∧ (v - u = 8/33 ↔ p = 8/33) := by
  have a : u = bareValue p := hu.unique (one_use_value hp hq (r := 1) (by decide))
  have b : v = 1 := hv.unique (one_use_value hp hq (r := 2) (by decide))
  rw [a, b, bareValue]
  rcases le_total p (8/33) with lo | hi
  · rw [max_eq_left (by linarith)]
    exact ⟨by linarith, by constructor <;> intro h <;> linarith⟩
  · rw [max_eq_right (by linarith)]
    exact ⟨by linarith, by constructor <;> intro h <;> linarith⟩

theorem balanced_values :
    IsGreatest (scores (1/2) 1) (21/25) ∧ IsGreatest (scores (1/2) 2) 1 := by
  have bound := @one_use_value (1/2) (by norm_num) (by norm_num)
  constructor
  · have h := bound (r := 1) (by decide)
    norm_num [bareValue, max_def] at h
    exact h
  · exact bound (r := 2) (by decide)

end ChannelTesting
