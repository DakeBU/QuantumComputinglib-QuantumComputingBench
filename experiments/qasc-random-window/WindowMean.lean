import WindowLayout

namespace SignalWindow
open CoherentSignal
open QuantumBlockEncoding ConcreteSemantics BlockEncodingClassics QASCChapter9
open scoped BigOperators Real

variable {n s d : Nat}

theorem average_cap (U : FiniteMatrix n n ℂ) (x : StateVector n ℂ)
    (S : Finset (Fin n)) (hu : U ∈ _root_.Matrix.unitaryGroup (Fin n) ℂ)
    (hx : weight Finset.univ x = 1) {M : ℕ} (hm : 0 < M) :
    chance U x S M ≤ 1 := by
  have pos : (0 : ℝ) < M := by exact_mod_cast hm
  refine (div_le_iff₀ pos).mpr ?_
  calc
    _ ≤ ∑ _ ∈ Finset.range M, (1 : ℝ) := Finset.sum_le_sum fun k _ =>
      (bounds _ S (amplified_weight U x S hu hx k).1).2
    _ = _ := by simp

theorem certain (U : FiniteMatrix n n ℂ) (x : StateVector n ℂ)
    (S : Finset (Fin n)) (hu : U ∈ _root_.Matrix.unitaryGroup (Fin n) ℂ)
    (hx : weight Finset.univ x = 1) {M : ℕ} (hm : 0 < M)
    (h : weight S (applyVec U x) = 1) : chance U x S M = 1 := by
  have e (k : ℕ) : weight S (run U x S k) = 1 := by
    have a : angle 1 = π / 2 := by simp [angle]
    rw [(amplified_weight U x S hu hx k).2, h, a,
      show (2 * (k : ℝ) + 1) * (π / 2) = π / 2 + k * π by ring,
      Real.sin_add_nat_mul_pi, Real.sin_pi_div_two, mul_one, ← pow_mul,
      Nat.mul_comm, pow_mul]
    simp
  simp only [chance, mean, e, Finset.sum_const, Finset.card_range, nsmul_eq_mul, mul_one]
  exact div_self (Nat.cast_ne_zero.mpr hm.ne')

end SignalWindow
