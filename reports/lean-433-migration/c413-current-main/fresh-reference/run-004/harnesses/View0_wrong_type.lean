import Lean
import QuantumBlockEncoding.PrimitiveSemantics

set_option maxHeartbeats 400000 in
theorem qcbCandidate_6d8d3b8d74302264 : QuantumBlockEncoding.standardRyMatrix 0 = 1 := by exact True.intro

open Lean Elab Command in
elab "qcbEmitReport" : command => do
  let axioms ← liftCoreM (Lean.collectAxioms `qcbCandidate_6d8d3b8d74302264)
  let names := axioms.toList.map Lean.Name.toString
  let sorrySeen := names.any (fun n => n == "sorryAx")
  let flag := if sorrySeen then "true" else "false"
  let joined := String.intercalate "," names
  logInfo s!"QCB_AXIOM_REPORT|freshReference20261201_0|{flag}|{joined}"

qcbEmitReport
