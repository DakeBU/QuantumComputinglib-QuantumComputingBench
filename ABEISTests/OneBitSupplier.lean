import QuantumBlockEncoding.OneBitSupplier

/-! Consume the four sealed interfaces and check non-product and empty-prefix examples. -/

set_option autoImplicit false
open QuantumBlockEncoding QuantumBlockEncoding.OneBitSupplier

example (g : ℕ) : (∀ r : ℕ, (window g r).1 ≤ (window g r).2 ∧
  (window g r).2 ≤ 2^g ∧ (window g r).2 = (window g (r+1)).1) := window_ok g

example (g : ℕ) : (Monotone (cdf g) ∧ cdf g 0 = 0 ∧ cdf g (2^g) = 1) := cdf_ok g

example (g : ℕ) : (∀ x : PrimitiveBasis g, let j := (primitiveBasisLEEquiv g x).val
  evalPrimitiveCircuit (circuit g) x (fun _ => 0) =
    ((Real.sqrt ((cdf g (j+1) - cdf g j : ℚ) : ℝ)) : ℂ) ∧
  evalPrimitiveCircuit (circuit g) x (fun _ => 0) =
    evalPrimitiveCircuit (LatticeCDF.circuit g (cdf g)) x (fun _ => 0)) := column g

example (g : ℕ) : ((circuit g).ryCount = g + (g-1) ∧
  (circuit g).cxCount = 2 * (g-1) ∧ (circuit g).gateCount = g + 3 * (g-1) ∧
  (circuit g).resource.depth ≤ g + 3 * (g-1) ∧ (circuit g).resource.oracleCalls = 0) := resources g

example : cdf 2 0 = 0 ∧ cdf 2 1 = 1/4 ∧ cdf 2 2 = 1/2 ∧
    cdf 2 3 = 1 ∧ cdf 2 4 = 1 := by decide +kernel

example : cdf 4 12 = cdf 4 13 ∧ cdf 4 13 = cdf 4 14 := by decide +kernel

#print axioms QuantumBlockEncoding.OneBitSupplier.column
#print axioms QuantumBlockEncoding.OneBitSupplier.resources
#print axioms QuantumBlockEncoding.OneBitSupplier.window_ok
#print axioms QuantumBlockEncoding.OneBitSupplier.cdf_ok
