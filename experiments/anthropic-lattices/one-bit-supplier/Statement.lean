import QuantumBlockEncoding.LatticeCDF
import QuantumBlockEncoding.PrimitiveDepthBound

set_option autoImplicit false
namespace QuantumBlockEncoding.OneBitSupplier

def window : ℕ → ℕ → ℕ × ℕ
  | 0, r => if r = 0 then (0, 1) else (1, 1)
  | b + 1, j =>
    let r := j / 2
    let w := window b r
    let mid := if r % 2 = 0 then w.1 + w.2 else 2 * w.2
    if j % 2 = 0 then (2 * w.1, mid) else (mid, 2 * w.2)

def cdf (g r : ℕ) : ℚ := (window g r).1 / (2 : ℚ)^g

def stage : (b : ℕ) → PrimitiveCircuit (b+1)
  | 0 => [.ry 0 (.piRational (1/2))]
  | n + 1 =>
    compileUniformlyControlledRy 1 (fun _ => (Fin.last n).castSucc)
      (Fin.last (n+1)) (fun _ => Fin.castSucc_ne_last _)
      (fun y => if y 0 = 0 then .piRational (1/2) else .piRational 0)

def chronological : (g : ℕ) → PrimitiveCircuit g
  | 0 => []
  | b + 1 => (chronological b).map RealAmplitudePreparation.liftGate ++ stage b

def circuit (g : ℕ) : PrimitiveCircuit g :=
  PrimitiveWireRename.circuit Fin.revPerm (chronological g)

section Targets

variable (g : ℕ)

#check (∀ r : ℕ, (window g r).1 ≤ (window g r).2 ∧
  (window g r).2 ≤ 2^g ∧ (window g r).2 = (window g (r+1)).1)

#check (Monotone (cdf g) ∧ cdf g 0 = 0 ∧ cdf g (2^g) = 1)

#check (∀ x : PrimitiveBasis g, let j := (primitiveBasisLEEquiv g x).val
  evalPrimitiveCircuit (circuit g) x (fun _ => 0) =
    ((Real.sqrt ((cdf g (j+1) - cdf g j : ℚ) : ℝ)) : ℂ) ∧
  evalPrimitiveCircuit (circuit g) x (fun _ => 0) =
    evalPrimitiveCircuit (LatticeCDF.circuit g (cdf g)) x (fun _ => 0))

#check ((circuit g).ryCount = g + (g-1) ∧
  (circuit g).cxCount = 2 * (g-1) ∧ (circuit g).gateCount = g + 3 * (g-1) ∧
  (circuit g).resource.depth ≤ g + 3 * (g-1) ∧ (circuit g).resource.oracleCalls = 0)

end Targets
end QuantumBlockEncoding.OneBitSupplier
