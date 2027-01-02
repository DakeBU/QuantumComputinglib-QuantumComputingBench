import GroupLayout

namespace AmplifiedOutput

private theorem affine (n : ℕ) (p a b : ℝ) (f : ℕ → ℝ) :
    countMean p n (fun k => a + b * f k) = a + b * countMean p n f := by
  induction n generalizing f with
  | zero => rfl
  | succ t ih =>
    rw [countMean, countMean, ih, ih (fun k => f (k + 1))]
    ring

private theorem scale (n : ℕ) (p c : ℝ) (t : ℕ) (g : List ℕ → ℝ) :
    grouped n p t (fun xs => c * g xs) = c * grouped n p t g := by
  induction t generalizing g with
  | zero => rfl
  | succ t ih =>
    rw [grouped, grouped]
    have eq (k : ℕ) := ih (fun xs => g (k :: xs))
    simp only [eq]
    simpa only [zero_add] using affine n p 0 c (fun k => grouped n p t (fun xs => g (k :: xs)))

theorem exponential_count (n : ℕ) (p target radius : ℝ) (t : ℕ) :
    grouped n p t (fun xs => (3 : ℝ) ^ xs.countP (outlier n target radius)) =
      (1 + 2 * tailRisk n p target radius) ^ t := by
  let B := outlier n target radius
  let F (xs : List ℕ) := (3 : ℝ) ^ xs.countP B
  let b (k : ℕ) : ℝ := if radius ≤ |(k : ℝ) / n - target| then 1 else 0
  have step (k : ℕ) (xs : List ℕ) : F (k :: xs) = (1 + 2 * b k) * F xs := by
    unfold F b B outlier
    rw [List.countP_cons]
    by_cases h : radius ≤ |(k : ℝ) / n - target| <;> simp [h, pow_succ]
    ring
  change grouped n p t F = (1 + 2 * countMean p n b) ^ t
  induction t with
  | zero => simp [grouped, F]
  | succ t ih =>
    rw [grouped]
    simp only [step, scale, ih]
    let w := (1 + 2 * countMean p n b) ^ t
    have h (k : ℕ) : (1 + 2 * b k) * w = w + 2 * w * b k := by ring
    change countMean p n (fun k => (1 + 2 * b k) * w) = _
    simp only [h]
    rw [affine, pow_succ]
    unfold w
    ring

end AmplifiedOutput
