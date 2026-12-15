# Interface Q17

The block below is the statement input (UTF-8 LF). A #check is a target proposition, not a proof. Universally close the natural variable g.

```lean
set_option autoImplicit false
namespace QuantumBlockEncoding.Q17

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
    evalPrimitiveCircuit (B0.circuit g (cdf g)) x (fun _ => 0))

#check ((circuit g).ryCount = g + (g-1) ∧
  (circuit g).cxCount = 2 * (g-1) ∧ (circuit g).gateCount = g + 3 * (g-1) ∧
  (circuit g).resource.depth ≤ g + 3 * (g-1) ∧ (circuit g).resource.oracleCalls = 0)

end Targets
end QuantumBlockEncoding.Q17
```

Imported conventions, with module labels replaced by local aliases:
- PrimitiveBasis n = Fin n → Fin 2. primitiveBasisLEEquiv encodes x by the sum of x(i) 2^i. PrimitiveCircuit n is a chronological list acting on exactly n qubits. evalPrimitiveCircuit returns its complex matrix (output row, input column), identity for the empty list.
- piRational q denotes πq. The standard RY(t) matrix has first column (cos(t/2), sin(t/2)) and second column (−sin(t/2), cos(t/2)); CX flips target for control one.
- liftGate retains old wire numbers and extends the wire set by one. PrimitiveWireRename.circuit e maps each gate's wire labels by permutation e; Fin.revPerm maps i to n−1−i, with no extra gates.
- compileUniformlyControlledRy reads controls in the supplied order and targets the specified other wire. For one control with table t(0)=a,t(1)=b its chronological expansion is RY((a+b)/2), CX, RY((a−b)/2), CX.
- B0.circuit g F on the same wires: start at the MSB, refine numeric dyadic windows with right fraction R/P of F-increments (0 when parent is zero), choose standard RY(2 arcsin √(R/P)), controlled by all earlier wires. It uses the same chronological-to-public reversal.
- gateCount = list length; ryCount and cxCount select opcodes. Resource depth is the largest layer computed by scheduling each gate after the maximum previous depth on its touched wires. The primitive list has no oracle instruction. Natural subtraction truncates at 0.
