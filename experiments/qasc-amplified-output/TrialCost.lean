import OutputLayout

namespace AmplifiedOutput
open CoherentSignal SignalWindow
open QuantumBlockEncoding ConcreteSemantics BlockEncodingClassics QASCChapter9
open scoped BigOperators Matrix.Norms.L2Operator

variable {n s d : Nat}

private theorem step {M : ℕ} (hm : 0 < M) (hit : ℕ → ℝ) (N : ℕ) :
    calls M hit (N + 1) = (M : ℝ) + (1 - mean M hit) * calls M hit N := by
  have h := (window_cost hm).1
  have nz : (M : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr hm.ne'
  rw [calls, mean]
  rw [Finset.sum_add_distrib]
  simp only [← Finset.sum_mul, Finset.sum_sub_distrib,
    Finset.sum_const, Finset.card_range, nsmul_eq_mul, mul_one]
  rw [add_div]
  rw [mean] at h
  rw [h, mean]
  field_simp

theorem stopped_cost {M : ℕ} (hm : 0 < M) (hit : ℕ → ℝ)
    (lo : 1 / 4 ≤ mean M hit) (hi : mean M hit ≤ 1) (N : ℕ) :
    calls M hit N = (M : ℝ) * (1 - (1 - mean M hit) ^ N) / mean M hit ∧
    calls M hit N ≤ 4 * (M : ℝ) := by
  let p := mean M hit
  have pos : 0 < p := lt_of_lt_of_le (by norm_num) lo
  have formula : calls M hit N = (M : ℝ) * (1 - (1 - p) ^ N) / p := by
    induction N with
    | zero => simp [calls]
    | succ j ih =>
      rw [step hm, ih, pow_succ]
      change (M : ℝ) + (1 - p) * _ = _
      field_simp
      ring
  refine ⟨formula, ?_⟩
  rw [formula, div_le_iff₀ pos]
  have q : 0 ≤ (1 - p) ^ N := pow_nonneg (sub_nonneg.mpr hi) _
  have bnd : 1 - (1 - p) ^ N ≤ 4 * p := by linarith only [lo, q, show p = mean M hit from rfl]
  calc
    _ ≤ (M : ℝ) * (4 * p) := mul_le_mul_of_nonneg_left bnd (Nat.cast_nonneg _)
    _ = _ := by ring

end AmplifiedOutput
