import Contract

/-! A resource audit of this exact primitive list, before simplification.
This is not a lower bound for state preparation from a cumulative weight. -/
set_option autoImplicit false
namespace QuantumBlockEncoding.LatticeCDF
open LatticeRotationTree RealAmplitudePreparation

private theorem tree_counts (θ : (b : ℕ) → PrimitiveBasis b → ExactAngle) (g : ℕ) :
    (rotationTree g θ).ryCount = 2^g - 1 ∧
    (rotationTree g θ).cxCount = 2 * (2^g - 1 - g) := by
  induction g with
  | zero => exact ⟨rfl, rfl⟩
  | succ g ih =>
    have hg : g < 2^g := Nat.lt_two_pow_self
    simp only [rotationTree, PrimitiveCircuit.ryCount_append, PrimitiveCircuit.cxCount_append,
      liftCircuit_ryCount, liftCircuit_cxCount, compileUniformlyControlledRy_ryCount,
      compileUniformlyControlledRy_cxCount, ih.1, ih.2, pow_succ]
    omega

/-- The freely placed reference emitter retains its full RY/CX list. -/
theorem reference_gate_counts (g : ℕ) (F : ℕ → ℚ) :
    (circuit g F).ryCount = 2^g - 1 ∧
    (circuit g F).cxCount = 2 * (2^g - 1 - g) := by
  simpa only [circuit, PrimitiveWireRename.ryCount, PrimitiveWireRename.cxCount] using
    tree_counts (angles g F) g

example (F : ℕ → ℚ) : (circuit 0 F).ryCount = 0 ∧ (circuit 0 F).cxCount = 0 :=
  reference_gate_counts 0 F

example (F : ℕ → ℚ) : (circuit 3 F).ryCount = 7 ∧ (circuit 3 F).cxCount = 8 :=
  reference_gate_counts 3 F

#print axioms reference_gate_counts
end QuantumBlockEncoding.LatticeCDF
