import EstimatorLayout

namespace AmplifiedOutput

/-- The two possible last bits shift the centered count by `-p` and `1 - p`. -/
theorem count_moments (n : ℕ) (p a : ℝ) :
    countMean p n (fun _ => 1) = 1 ∧
    countMean p n (fun k => ((k : ℝ) - n * p + a) ^ 2) =
      (n : ℝ) * p * (1 - p) + a ^ 2 := by
  induction n generalizing a with
  | zero => simp [countMean]
  | succ n ih =>
    have shift (i : ℕ) :
        countMean p n (fun k => (((k + i : ℕ) : ℝ) - (n + 1 : ℕ) * p + a) ^ 2) =
          (n : ℝ) * p * (1 - p) + (a + i - p) ^ 2 := by
      rw [← (ih (a + i - p)).2]
      congr 1
      funext k
      push_cast
      ring
    constructor
    · rw [countMean, (ih a).1]
      ring
    · have stay := shift 0
      simp only [Nat.add_zero] at stay
      rw [countMean, stay, shift 1]
      push_cast
      ring

private theorem scaled_mean_le {p : ℝ} (hp : p ∈ Set.Icc (0 : ℝ) 1)
    (n : ℕ) (c : ℝ) (f g : ℕ → ℝ) (h : ∀ k, c * f k ≤ g k) :
    c * countMean p n f ≤ countMean p n g := by
  induction n generalizing f g with
  | zero => exact h 0
  | succ n ih =>
    rw [countMean, countMean, mul_add, mul_left_comm c (1 - p), mul_left_comm c p]
    exact add_le_add (mul_le_mul_of_nonneg_left (ih f g h) (sub_nonneg.mpr hp.2))
      (mul_le_mul_of_nonneg_left (ih _ _ (fun k => h (k + 1))) hp.1)

/-- On the inclusive tail event, the count deviates from its own mean by at least `n * η`. -/
theorem biased_tail {n : ℕ} (hn : 0 < n) {p target bias η : ℝ}
    (hp : p ∈ Set.Icc (0 : ℝ) 1) (hb : |p - target| ≤ bias) (hη : 0 < η) :
    0 ≤ tailRisk n p target (bias + η) ∧
    tailRisk n p target (bias + η) ≤ 1 / (4 * n * η ^ 2) := by
  have hn' : 0 < (n : ℝ) := by exact_mod_cast hn
  let bad (k : ℕ) : ℝ := if bias + η ≤ |(k : ℝ) / n - target| then 1 else 0
  constructor
  · change 0 ≤ countMean p n bad
    simpa only [zero_mul] using
      scaled_mean_le hp n 0 bad bad (by intro k; unfold bad; split <;> simp)
  have hs : (η * n) ^ 2 * countMean p n bad ≤ (n : ℝ) * p * (1 - p) := by
    have hm := (count_moments n p 0).2
    simp only [add_zero, zero_pow (by decide : 2 ≠ 0)] at hm
    rw [← hm]
    apply scaled_mean_le hp
    intro k
    unfold bad
    split
    · rename_i hk
      have hd : η ≤ |(k : ℝ) / n - p| := by
        linarith only [hk, hb, abs_sub_le ((k : ℝ) / n) p target]
      have hc : η * n ≤ |(k : ℝ) - n * p| := calc
        _ ≤ |(k : ℝ) / n - p| * n := mul_le_mul_of_nonneg_right hd hn'.le
        _ = |((k : ℝ) / n - p) * n| := by rw [abs_mul, abs_of_pos hn']
        _ = _ := by rw [sub_mul, div_mul_cancel₀ _ hn'.ne', mul_comm p]
      simpa only [mul_one, sq_abs] using pow_le_pow_left₀ (mul_pos hη hn').le hc 2
    · rw [mul_zero]
      exact sq_nonneg _
  have hv : p * (1 - p) ≤ 1 / 4 := by nlinarith only [sq_nonneg (p - 1 / 2)]
  change countMean p n bad ≤ _
  apply (le_div_iff₀ (by positivity)).mpr
  apply (mul_le_mul_iff_right₀ hn').mp
  linarith only [hs, mul_le_mul_of_nonneg_left hv hn'.le]

end AmplifiedOutput
