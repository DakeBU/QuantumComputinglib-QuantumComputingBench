import Lean
import QuantumBlockEncoding.AdjacentGivens

set_option maxHeartbeats 400000 in
theorem qcbCandidate_24438033dfc591ba : ∀ {N : ℕ} (i j : Fin N), i ≠ j → ∀ theta : ℝ, (QuantumBlockEncoding.AdjacentGivens.planeMatrix i j theta).det = 1 := by exact QuantumBlockEncoding.AdjacentGivens.planeMatrix_det

open Lean Elab Command in
elab "qcbEmitReport" : command => do
  let axioms ← liftCoreM (Lean.collectAxioms `qcbCandidate_24438033dfc591ba)
  let names := axioms.toList.map Lean.Name.toString
  let sorrySeen := names.any (fun n => n == "sorryAx")
  let flag := if sorrySeen then "true" else "false"
  let joined := String.intercalate "," names
  logInfo s!"QCB_AXIOM_REPORT|freshReference20261201_2|{flag}|{joined}"

qcbEmitReport

set_option pp.all true
set_option pp.universes true
set_option pp.width 160
open Lean Elab Command in
elab "freshReferenceAudit" : command => do
  let roots := [``qcbCandidate_24438033dfc591ba,
    ``QuantumBlockEncoding.AdjacentGivens.planeMatrix_det]
  for root in roots do
    let ci ← getConstInfo root
    let fmt ← liftTermElabM do Meta.ppExpr ci.type
    let axioms ← liftCoreM (Lean.collectAxioms root)
    let env ← getEnv
    let owner := match env.getModuleIdxFor? root with
      | some idx => env.header.moduleNames[idx.toNat]!.toString
      | none => "CURRENT_HARNESS"
    let record := Json.mkObj [
      ("name", toJson root.toString), ("type", toJson (fmt.pretty 160)),
      ("owner_module", toJson owner),
      ("axioms", toJson (axioms.toList.map Lean.Name.toString))]
    logInfo s!"FRESH_REFERENCE_AUDIT|{record.compress}"
freshReferenceAudit
