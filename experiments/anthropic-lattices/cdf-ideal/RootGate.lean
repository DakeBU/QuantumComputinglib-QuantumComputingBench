import IdealColumn

/-! Independent consumer. The root is REQUIRED, not an optional file.
This is the sealed zero-input column of the placed circuit at the public index. -/
set_option autoImplicit false
open QuantumBlockEncoding QuantumBlockEncoding.LatticeCDF

example : ∀ (g : ℕ) (F : ℕ → ℚ), Monotone F → F 0 < F (2^g) →
  ∀ x : PrimitiveBasis g, let j := (primitiveBasisLEEquiv g x).val
    evalPrimitiveCircuit (circuit g F) x (fun _ => 0) =
      ((Real.sqrt (((F (j+1) - F j) / (F (2^g) - F 0) : ℚ) : ℝ)) : ℂ) :=
  @QuantumBlockEncoding.LatticeCDF.ideal_firstColumn

#print axioms QuantumBlockEncoding.LatticeCDF.ideal_firstColumn
