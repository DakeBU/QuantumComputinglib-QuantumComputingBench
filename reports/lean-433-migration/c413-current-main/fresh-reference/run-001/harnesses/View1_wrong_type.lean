import Lean
import QuantumBlockEncoding.PrimitiveSemantics

set_option maxHeartbeats 400000 in
theorem qcbCandidate_12a1c98f82b1ca4c : ∀ bit : Fin 2, QuantumBlockEncoding.flipBit (QuantumBlockEncoding.flipBit bit) = bit := by exact True.intro

open Lean Elab Command in
elab "qcbEmitReport" : command => do
  let axioms ← liftCoreM (Lean.collectAxioms `qcbCandidate_12a1c98f82b1ca4c)
  let names := axioms.toList.map Lean.Name.toString
  let sorrySeen := names.any (fun n => n == "sorryAx")
  let flag := if sorrySeen then "true" else "false"
  let joined := String.intercalate "," names
  logInfo s!"QCB_AXIOM_REPORT|freshReference20261201_1|{flag}|{joined}"

qcbEmitReport
