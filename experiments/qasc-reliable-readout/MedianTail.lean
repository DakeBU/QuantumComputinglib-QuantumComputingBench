import MedianRank
import GroupMoment

namespace AmplifiedOutput

private theorem count_order {p : ℝ} (hp : p ∈ Set.Icc (0 : ℝ) 1) (n : ℕ)
    (c : ℝ) (u v : ℕ → ℝ) (h : ∀ k, c * u k ≤ v k) :
    c * countMean p n u ≤ countMean p n v := by
  induction n generalizing u v with
  | zero => exact h 0
  | succ n ih =>
    rw [countMean, countMean, mul_add, mul_left_comm c (1 - p), mul_left_comm c p]
    exact add_le_add (mul_le_mul_of_nonneg_left (ih u v h) (sub_nonneg.mpr hp.2))
      (mul_le_mul_of_nonneg_left (ih _ _ (fun k => h (k + 1))) hp.1)

private theorem group_order {p : ℝ} (hp : p ∈ Set.Icc (0 : ℝ) 1) (n t : ℕ)
    (c : ℝ) (u v : List ℕ → ℝ) (h : ∀ xs : List ℕ, xs.length = t → c * u xs ≤ v xs) :
    c * grouped n p t u ≤ grouped n p t v := by
  induction t generalizing u v with
  | zero => exact h [] rfl
  | succ t ih =>
    rw [grouped, grouped]
    apply count_order hp
    intro k
    exact ih (fun xs => u (k :: xs)) (fun xs => v (k :: xs))
      (fun xs hx => h (k :: xs) (by simp [hx]))

theorem median_tail {n : ℕ} (hn : 0 < n) {p target radius : ℝ}
    (hp : p ∈ Set.Icc (0 : ℝ) 1) (small : tailRisk n p target radius ≤ 1 / 4)
    (s : ℕ) :
    0 ≤ medianRisk s n p target radius ∧
      medianRisk s n p target radius ≤ (3 / 4 : ℝ) ^ s / 2 := by
  let B := outlier n target radius
  let fail (xs : List ℕ) : ℝ := if B (middle s xs) then 1 else 0
  let w (xs : List ℕ) := (3 : ℝ) ^ xs.countP B
  let t := 2 * s + 1
  let rate := tailRisk n p target radius
  change 0 ≤ grouped n p t fail ∧ grouped n p t fail ≤ _
  constructor
  · simpa only [zero_mul] using group_order hp n t 0 fail fail
      (by intro xs _; unfold fail; split <;> simp)
  have positive : 0 ≤ rate := by
    let f (k : ℕ) : ℝ := if radius ≤ |(k : ℝ) / n - target| then 1 else 0
    change 0 ≤ countMean p n f
    simpa only [zero_mul] using count_order hp n 0 f f
      (by intro k; unfold f; split <;> simp)
  have step (xs : List ℕ) (len : xs.length = t) : (3 : ℝ) ^ (s + 1) * fail xs ≤ w xs := by
    unfold fail w
    split
    · rename_i bad
      rw [mul_one]
      exact pow_le_pow_right₀ (by norm_num) (median_bad hn target radius xs len bad)
    · rw [mul_zero]
      positivity
  apply (mul_le_mul_iff_right₀ (by positivity : 0 < (3 : ℝ) ^ (s + 1))).mp
  calc
    _ ≤ grouped n p t w := group_order hp n t _ fail w step
    _ = (1 + 2 * rate) ^ t := exponential_count n p target radius t
    _ ≤ (3 / 2 : ℝ) ^ t := pow_le_pow_left₀ (by positivity) (by unfold rate; linarith) t
    _ = _ := by
      unfold t
      rw [pow_succ, pow_mul, show (3 / 2 : ℝ) ^ 2 = 3 * (3 / 4) by norm_num, mul_pow, pow_succ]
      ring

end AmplifiedOutput
