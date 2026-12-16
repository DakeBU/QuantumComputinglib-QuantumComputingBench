import QuantumBlockEncoding.LatticeCDF

/-! Consumers of the compiled production owner, not of the experimental modules. -/
set_option autoImplicit false
open QuantumBlockEncoding QuantumBlockEncoding.LatticeCDF

example : ∀ (g : ℕ) (F : ℕ → ℚ), Monotone F → F 0 < F (2^g) →
  ∀ x : PrimitiveBasis g, let j := (primitiveBasisLEEquiv g x).val
    evalPrimitiveCircuit (circuit g F) x (fun _ => 0) =
      ((Real.sqrt (((F (j+1) - F j) / (F (2^g) - F 0) : ℚ) : ℝ)) : ℂ) :=
  @QuantumBlockEncoding.LatticeCDF.ideal_firstColumn

example : ∀ (g : ℕ) (F : ℕ → ℚ),
    (circuit g F).ryCount = 2^g - 1 ∧ (circuit g F).cxCount = 2 * (2^g - 1 - g) :=
  @QuantumBlockEncoding.LatticeCDF.reference_gate_counts

example (F : ℕ → ℚ) : (circuit 0 F).ryCount = 0 ∧ (circuit 0 F).cxCount = 0 :=
  reference_gate_counts 0 F

example (F : ℕ → ℚ) : (circuit 3 F).ryCount = 7 ∧ (circuit 3 F).cxCount = 8 :=
  reference_gate_counts 3 F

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

#print axioms QuantumBlockEncoding.LatticeCDF.ideal_firstColumn
#print axioms QuantumBlockEncoding.LatticeCDF.reference_gate_counts
