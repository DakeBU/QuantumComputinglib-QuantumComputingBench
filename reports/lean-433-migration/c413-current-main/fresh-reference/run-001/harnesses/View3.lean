import Lean
import QuantumBlockEncoding.RealAmplitudePreparation

set_option maxHeartbeats 400000 in
theorem qcbCandidate_44aa20f427eba72f : ∀ {n : ℕ} (f : QuantumBlockEncoding.PrimitiveBasis (n + 1) → ℝ), QuantumBlockEncoding.RealAmplitudePreparation.normSq (QuantumBlockEncoding.RealAmplitudePreparation.marginal f) = QuantumBlockEncoding.RealAmplitudePreparation.normSq f := by exact QuantumBlockEncoding.RealAmplitudePreparation.normSq_marginal

open Lean Elab Command in
elab "qcbEmitReport" : command => do
  let axioms ← liftCoreM (Lean.collectAxioms `qcbCandidate_44aa20f427eba72f)
  let names := axioms.toList.map Lean.Name.toString
  let sorrySeen := names.any (fun n => n == "sorryAx")
  let flag := if sorrySeen then "true" else "false"
  let joined := String.intercalate "," names
  logInfo s!"QCB_AXIOM_REPORT|freshReference20261201_3|{flag}|{joined}"

qcbEmitReport

set_option pp.all true
set_option pp.universes true
set_option pp.width 160
open Lean Elab Command in
elab "freshReferenceAudit" : command => do
  let roots := [``qcbCandidate_44aa20f427eba72f,
    ``QuantumBlockEncoding.RealAmplitudePreparation.normSq_marginal]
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
