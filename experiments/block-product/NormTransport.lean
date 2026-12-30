import SignalLayout

/-! Operator norm estimates used by both product constructions. -/

namespace SignalProduct
open Matrix QITInstrument
open scoped Matrix.Norms.L2Operator
open QuantumBlockEncoding.QASCChapter9

variable {d s : Nat}

theorem selected_contraction (U : Matrix (Fin (s*d)) (Fin (s*d)) ℂ)
    (a : Fin s) (hu : U ∈ Matrix.unitaryGroup _ ℂ) :
    ‖signalKraus U a a‖ ≤ 1 :=
  cleanBlock_contraction U a hu

theorem unitary_bound (A : Matrix (Fin d) (Fin d) ℂ)
    (ha : A ∈ Matrix.unitaryGroup _ ℂ) : ‖A‖ ≤ 1 := by
  cases d with
  | zero =>
    rw [Subsingleton.elim A 0, norm_zero]
    exact zero_le_one
  | succ n =>
    exact (CStarRing.norm_of_mem_unitary ha).le

/-- Two alternative estimates. Either target may supply the norm promise. -/
theorem two_estimates (A B X Y : Matrix (Fin d) (Fin d) ℂ) (δ ε : ℝ)
    (ha : ‖A - X‖ ≤ δ) (hb : ‖B - Y‖ ≤ ε) :
    ‖A * B - X * Y‖ ≤ ‖X‖ * ε + ‖B‖ * δ ∧
    ‖A * B - X * Y‖ ≤ ‖A‖ * ε + ‖Y‖ * δ := by
  constructor
  · calc
      _ = ‖X * (B - Y) + (A - X) * B‖ := by rw [mul_sub, sub_mul]; congr 1; abel
      _ ≤ _ := (norm_add_le _ _).trans <| add_le_add
        ((norm_mul_le _ _).trans (mul_le_mul_of_nonneg_left hb (norm_nonneg _)))
        ((norm_mul_le _ _).trans ((mul_le_mul_of_nonneg_right ha (norm_nonneg _)).trans_eq
          (mul_comm _ _)))
  · calc
      _ = ‖A * (B - Y) + (A - X) * Y‖ := by rw [mul_sub, sub_mul]; congr 1; abel
      _ ≤ _ := (norm_add_le _ _).trans <| add_le_add
        ((norm_mul_le _ _).trans (mul_le_mul_of_nonneg_left hb (norm_nonneg _)))
        ((norm_mul_le _ _).trans ((mul_le_mul_of_nonneg_right ha (norm_nonneg _)).trans_eq
          (mul_comm _ _)))

end SignalProduct
