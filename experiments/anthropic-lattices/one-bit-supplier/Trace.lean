import Statement
import Lean.Data.Json

/-! Emit the actual placed primitive lists, not a second circuit generator.
Reject every unsupported gate or angle, including opaque real constants. -/

open Lean QuantumBlockEncoding QuantumBlockEncoding.OneBitSupplier
set_option autoImplicit false

private def coefficient : ExactAngle → Option ℚ
  | .piRational a => some a
  | .add a b => do return (← coefficient a) + (← coefficient b)
  | .neg a => do return -(← coefficient a)
  | .scale q a => do return q * (← coefficient a)
  | _ => none

private def encodeGate {n : ℕ} : PrimitiveGate n → Option Json
  | .ry t a => do
    let q ← coefficient a
    return .arr #[.str "ry", toJson t.val, toJson q.num, toJson q.den]
  | .cx c t _ => some (.arr #[.str "cx", toJson c.val, toJson t.val])
  | _ => none

def main : IO Unit := do
  let mut cases : Array Json := #[]
  for n in [:9] do
    let some gates := (circuit n).mapM encodeGate
      | throw (IO.userError "expected rational multiples of pi and CX only")
    cases := cases.push (Json.mkObj [("width", toJson n), ("gates", toJson gates)])
  IO.println (Json.mkObj [("schema", .str "onebit-trace-v1"), ("circuits", .arr cases)]).compress
