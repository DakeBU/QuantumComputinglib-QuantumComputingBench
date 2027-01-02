import SignalLayoutAA
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Bounds

namespace CoherentSignal

open scoped Real

/-- The ceiling choice keeps the final angle within one initial angle of π/2. -/
theorem choice_bound {p : ℝ} (hp : 0 < p) (h : p ≤ 1) :
    1 - p ≤ Real.sin ((2 * (rounds p : ℝ) + 1) * angle p) ^ 2 ∧
      2 * (rounds p : ℝ) + 1 ≤ π / (2 * Real.sqrt p) + 1 := by
  let θ := angle p
  let k := rounds p
  have hs : 0 < Real.sqrt p := Real.sqrt_pos.mpr hp
  have hθ : 0 < θ := Real.arcsin_pos.mpr hs
  have hsin : Real.sin θ = Real.sqrt p :=
    Real.sin_arcsin (by linarith only [hs]) (Real.sqrt_le_one.mpr h)
  have hd : 0 < 4 * θ := by positivity
  have hceil : k + 1 = ⌈π / (4 * θ)⌉₊ :=
    Nat.sub_add_cancel (Nat.ceil_pos.mpr (div_pos Real.pi_pos hd))
  have hleft : (k : ℝ) * (4 * θ) < π := by
    rw [← lt_div_iff₀ hd, ← Nat.lt_ceil, ← hceil]
    exact Nat.lt_succ_self k
  have hright : π ≤ ((k : ℝ) + 1) * (4 * θ) := by
    rw [← div_le_iff₀ hd, ← Nat.cast_add_one, hceil]
    exact Nat.le_ceil _
  constructor
  · have herr : |(2 * (k : ℝ) + 1) * θ - π / 2| ≤ θ := by
      rw [abs_le]
      constructor <;> linarith only [hleft, hright]
    have hπ : θ ≤ π :=
      (Real.arcsin_le_pi_div_two _).trans (div_le_self Real.pi_pos.le one_le_two)
    have hcos := Real.cos_le_cos_of_nonneg_of_le_pi (abs_nonneg _) hπ herr
    rw [Real.cos_abs, Real.cos_sub_pi_div_two] at hcos
    calc
      1 - p = Real.cos θ ^ 2 := by rw [Real.cos_sq', hsin, Real.sq_sqrt hp.le]
      _ ≤ _ := pow_le_pow_left₀ (Real.cos_arcsin_nonneg _) hcos 2
  · have hsθ : Real.sqrt p ≤ θ := hsin.symm.le.trans (Real.sin_le hθ.le)
    apply add_le_add_left
    rw [le_div_iff₀ (by positivity : 0 < 2 * Real.sqrt p)]
    calc
      2 * (rounds p : ℝ) * (2 * Real.sqrt p) = (k : ℝ) * (4 * Real.sqrt p) := by
        unfold k
        ring
      _ ≤ (k : ℝ) * (4 * θ) :=
        mul_le_mul_of_nonneg_left (mul_le_mul_of_nonneg_left hsθ (by norm_num)) (by positivity)
      _ ≤ π := hleft.le

end CoherentSignal
