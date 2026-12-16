import Contract

/-! Independent finite checks of the *sealed* angles, not of a stand-in
probability recurrence. In particular F(0) is not zero and a parent is empty.
No inference about the unbounded first column or resource cost is made. -/
set_option autoImplicit false
namespace QuantumBlockEncoding.LatticeCDF.Tests

private def traceCDF : ℕ → ℚ
  | 0 | 1 | 2 => 5
  | 3 => 6
  | _ + 4 => 9

example : Monotone traceCDF := by
  apply monotone_nat_of_le_succ
  intro n
  rcases n with _ | (_ | (_ | (_ | n))) <;> norm_num [traceCDF]

example : traceCDF 0 < traceCDF (2^2) := by decide

-- (left child, right child, parent): validates window boundaries and offset.
example : (intervalMass traceCDF 1 0, intervalMass traceCDF 1 1,
      intervalMass traceCDF 2 0) = (0, 4, 4) := by norm_num [intervalMass, traceCDF]

example : (angles 2 traceCDF 0 (fun _ => 0)).eval = 2 * Real.arcsin 1 := by
  norm_num [angles, intervalMass, traceCDF, ExactAngle.eval]

example : (angles 2 traceCDF 1 (fun _ => 0)).eval = 0 := by
  norm_num [angles, intervalMass, traceCDF, ExactAngle.eval,
    TensorTrainWord.reverseBasis, primitiveBasisLEEquiv_succ_value, zeroBasisIndex]

example : (angles 2 traceCDF 1 (fun _ => 1)).eval =
    2 * Real.arcsin (Real.sqrt ((3:ℝ)/4)) := by
  norm_num [angles, intervalMass, traceCDF, ExactAngle.eval,
    TensorTrainWord.reverseBasis, primitiveBasisLEEquiv_succ_value]

-- Degenerate CDF cannot accidentally satisfy the root's positive-total binder.
example (a : ℚ) (g : ℕ) : ¬ ((fun _ : ℕ => a) 0 < (fun _ => a) (2^g : ℕ)) := lt_irrefl _
end QuantumBlockEncoding.LatticeCDF.Tests
