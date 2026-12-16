import QuantumBlockEncoding.TensorTrainWord
import QuantumBlockEncoding.PrimitiveWireRename

/-! Integration diagnostic for the MSB-interval / LSB-wire convention.
No new production API, oracle, paper root, or physical routing bound. -/
set_option autoImplicit false

namespace CDFPrefixDiagnostic
open QuantumBlockEncoding QuantumBlockEncoding.TensorTrainWord

/-- Appending a chronological wire is a binary interval-child step after layout reversal. -/
theorem child_address (n : ℕ) (x : PrimitiveBasis n) (t : Fin 2) :
    (primitiveBasisLEEquiv (n+1) (reverseBasis (n+1) (Fin.snoc x t))).val =
    2 * (primitiveBasisLEEquiv n (reverseBasis n x)).val + t.val := by
  change (primitiveBasisLEEquiv (n+1) (Fin.snoc x t ∘ Fin.rev)).val = _
  rw [Fin.snoc_comp_rev, primitiveBasisLEEquiv_succ_value]
  simp [reverseBasis, Nat.add_comm]

/-- Point mass on flat index 1 in dimension 4: high-bit-zero and wire-zero-equals-zero
select different events, already on the first split. -/
theorem point_mass_one :
    (if (1 : ℕ) / 2 = 0 then (1 : ℚ) else 0) = 1 ∧
    (if ((primitiveBasisLEEquiv 2).symm ⟨1, by decide⟩) 0 = 0 then (1 : ℚ) else 0) = 0 := by
  decide

/-- Place instructions on reversed public wire labels. Both matrix indices move. -/
example (n : ℕ) (c : PrimitiveCircuit n) (out inp : PrimitiveBasis n) :
    evalPrimitiveCircuit (PrimitiveWireRename.circuit Fin.revPerm c) out inp =
    evalPrimitiveCircuit c (reverseBasis n out) (reverseBasis n inp) := by
  rw [PrimitiveWireRename.eval_circuit, PrimitiveWireRename.matrix_apply]
  rfl

example (n : ℕ) (c : PrimitiveCircuit n) :
    (PrimitiveWireRename.circuit Fin.revPerm c).gateCount = c.gateCount ∧
    (PrimitiveWireRename.circuit Fin.revPerm c).ryCount = c.ryCount ∧
    (PrimitiveWireRename.circuit Fin.revPerm c).cxCount = c.cxCount :=
  ⟨PrimitiveWireRename.gateCount _ _, PrimitiveWireRename.ryCount _ _, PrimitiveWireRename.cxCount _ _⟩

#print axioms child_address
#print axioms point_mass_one
#print axioms PrimitiveWireRename.eval_circuit
#print axioms PrimitiveWireRename.gateCount
#print axioms PrimitiveWireRename.ryCount
#print axioms PrimitiveWireRename.cxCount
end CDFPrefixDiagnostic
