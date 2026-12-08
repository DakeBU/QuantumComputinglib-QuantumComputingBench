import QuantumBlockEncoding.LatticeRotationTree

set_option autoImplicit false
set_option pp.universes true

open QuantumBlockEncoding
open QuantumBlockEncoding.LatticeRotationTree

#check @rotationTree
#check @firstColumn_error_sq_le
#check @tableAngles
#check @rotationTree_tableAngles
#check @normalized_target_error_sq_le
#print axioms firstColumn_error_sq_le
#print axioms rotationTree_tableAngles
#print axioms normalized_target_error_sq_le

example (θ φ : (b : ℕ) → PrimitiveBasis b → ExactAngle) :
    (∑ x : PrimitiveBasis 0, ‖evalPrimitiveCircuit (rotationTree 0 θ) x (fun _ => 0) -
      evalPrimitiveCircuit (rotationTree 0 φ) x (fun _ => 0)‖ ^ 2) ≤ 0 := by
  have h := firstColumn_error_sq_le (n := 0) (θ := θ) (φ := φ) (δ := 0)
    (fun b hb => (Nat.not_lt_zero b hb).elim)
  simpa using h

example {n : ℕ} (f : PrimitiveBasis n → ℝ)
    (nonneg : ∀ x, 0 ≤ f x) (positive : 0 < RealAmplitudePreparation.normSq f) :
    (∑ x : PrimitiveBasis n, ‖(f x / Real.sqrt (RealAmplitudePreparation.normSq f) : ℂ) -
      evalPrimitiveCircuit (rotationTree n (tableAngles n f)) x (fun _ => 0)‖ ^ 2) ≤ 0 := by
  have h := normalized_target_error_sq_le f nonneg positive (φ := tableAngles n f) (δ := 0)
    (fun _ _ _ => by simp)
  simpa using h
