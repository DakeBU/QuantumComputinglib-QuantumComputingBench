import WindowLayout

namespace SignalWindow
open CoherentSignal
open QuantumBlockEncoding ConcreteSemantics BlockEncodingClassics QASCChapter9
open scoped BigOperators Real

variable {n s d : Nat}

private theorem harmonic (θ : ℝ) (M : ℕ) :
    4 * Real.sin (2 * θ) *
      ((∑ k ∈ Finset.range M, Real.sin ((2 * (k : ℝ) + 1) * θ) ^ 2) - (M : ℝ) / 2) =
      -Real.sin (4 * (M : ℝ) * θ) := by
  induction M with
  | zero => simp
  | succ m ih =>
    rw [Finset.sum_range_succ, Nat.cast_succ]
    let z := (2 * (m : ℝ) + 1) * θ
    rw [show 4 * ((m : ℝ) + 1) * θ = 2 * z + 2 * θ by dsimp [z]; ring,
        Real.sin_add, Real.cos_two_mul_eq_one_sub z]
    rw [show 4 * (m : ℝ) * θ = 2 * z - 2 * θ by dsimp [z]; ring,
        Real.sin_sub, Real.cos_two_mul_eq_one_sub z] at ih
    dsimp [z] at ih ⊢
    linarith only [ih]

theorem window_identity (U : FiniteMatrix n n ℂ) (x : StateVector n ℂ)
    (S : Finset (Fin n)) (hu : U ∈ _root_.Matrix.unitaryGroup (Fin n) ℂ)
    (hx : weight Finset.univ x = 1) {M : ℕ} (hm : 0 < M) :
    let θ := angle (weight S (applyVec U x))
    4 * (M : ℝ) * Real.sin (2 * θ) * (chance U x S M - 1 / 2) =
      -Real.sin (4 * (M : ℝ) * θ) := by
  intro θ
  have h : (M : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr hm.ne'
  simp only [chance, mean, (amplified_weight U x S hu hx _).2]
  rw [← harmonic θ M]
  dsimp [θ]
  field_simp

private theorem sum_odd (M : ℕ) :
    (∑ k ∈ Finset.range M, (2 * (k : ℝ) + 1)) = (M : ℝ) ^ 2 := by
  induction M with
  | zero => simp
  | succ m ih => rw [Finset.sum_range_succ, ih, Nat.cast_succ]; ring

theorem window_cost {M : ℕ} (hm : 0 < M) :
    mean M (fun k => 2 * (k : ℝ) + 1) = (M : ℝ) ∧
      ∀ k : ℕ, k < M → 2 * k + 1 ≤ 2 * M - 1 := by
  constructor
  · rw [mean, sum_odd, sq, mul_div_cancel_right₀ _ (Nat.cast_ne_zero.mpr hm.ne')]
  · intro k hk
    omega

end SignalWindow
