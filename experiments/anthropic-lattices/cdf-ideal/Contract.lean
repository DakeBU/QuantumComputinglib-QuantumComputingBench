/- Copyright (c) 2026 Anthropic, PBC. Released under Apache 2.0.
SPDX-License-Identifier: Apache-2.0
Adaptation: dyadic interval weights and ideal angles from QL.bisection in
the pinned lattice intake; local primitive circuit and public wire placement.
See research-wiki/external-lean-libraries/anthropic-lattices/{LICENSE,NOTICE}. -/
import QuantumBlockEncoding.LatticeRotationTree
import QuantumBlockEncoding.TensorTrainWord
import QuantumBlockEncoding.PrimitiveWireRename

/-! Experimental statement context. A well-typed proposition is NOT a proof. -/
set_option autoImplicit false
namespace QuantumBlockEncoding.LatticeCDF

def intervalMass (F : ℕ → ℚ) (d r : ℕ) : ℚ :=
  F ((r + 1) * 2^d) - F (r * 2^d)

noncomputable def angles (g : ℕ) (F : ℕ → ℚ) (b : ℕ) (x : PrimitiveBasis b) : ExactAngle :=
  let d := g - (b + 1)
  let r := (primitiveBasisLEEquiv b (TensorTrainWord.reverseBasis b x)).val
  let p := intervalMass F d (2*r+1) / intervalMass F (d+1) r
  .real (2 * Real.arcsin (Real.sqrt (p : ℝ)))

noncomputable def circuit (g : ℕ) (F : ℕ → ℚ) : PrimitiveCircuit g :=
  PrimitiveWireRename.circuit Fin.revPerm (LatticeRotationTree.rotationTree g (angles g F))

-- SEALED STATEMENT BEGIN (elaboration check only)
#check ∀ (g : ℕ) (F : ℕ → ℚ), Monotone F → F 0 < F (2^g) →
  ∀ x : PrimitiveBasis g, let j := (primitiveBasisLEEquiv g x).val
    evalPrimitiveCircuit (circuit g F) x (fun _ => 0) =
      ((Real.sqrt (((F (j+1) - F j) / (F (2^g) - F 0) : ℚ) : ℝ)) : ℂ)
-- SEALED STATEMENT END
end QuantumBlockEncoding.LatticeCDF
