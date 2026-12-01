import Lean
import QuantumBlockEncoding.TensorTrainCanonical

set_option maxHeartbeats 400000 in
theorem qcbCandidate_9bb1f0c76a451d2e : ∀ {l r : ℕ} (A : QuantumBlockEncoding.TensorTrainCanonical.Core l r), A * A.transpose = 1 → (QuantumBlockEncoding.TensorTrainCanonical.complexCore A).conjTranspose * QuantumBlockEncoding.TensorTrainCanonical.complexCore A = 1 := by exact QuantumBlockEncoding.TensorTrainCanonical.complexCore_isometry

open Lean Elab Command in
elab "qcbEmitReport" : command => do
  let axioms ← liftCoreM (Lean.collectAxioms `qcbCandidate_9bb1f0c76a451d2e)
  let names := axioms.toList.map Lean.Name.toString
  let sorrySeen := names.any (fun n => n == "sorryAx")
  let flag := if sorrySeen then "true" else "false"
  let joined := String.intercalate "," names
  logInfo s!"QCB_AXIOM_REPORT|freshReference20261201_5|{flag}|{joined}"

qcbEmitReport

set_option pp.all true
set_option pp.universes true
open Lean Elab Command in
elab "freshReferenceAudit" : command => do
  let roots := [``qcbCandidate_9bb1f0c76a451d2e,
    ``QuantumBlockEncoding.TensorTrainCanonical.complexCore_isometry]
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
