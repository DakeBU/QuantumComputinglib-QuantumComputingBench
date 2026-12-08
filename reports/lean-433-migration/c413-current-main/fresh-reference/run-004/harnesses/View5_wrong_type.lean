import Lean
import QuantumBlockEncoding.TensorTrainCanonical

set_option maxHeartbeats 400000 in
theorem qcbCandidate_9bb1f0c76a451d2e : ∀ {l r : ℕ} (A : QuantumBlockEncoding.TensorTrainCanonical.Core l r), A * A.transpose = 1 → (QuantumBlockEncoding.TensorTrainCanonical.complexCore A).conjTranspose * QuantumBlockEncoding.TensorTrainCanonical.complexCore A = 1 := by exact True.intro

open Lean Elab Command in
elab "qcbEmitReport" : command => do
  let axioms ← liftCoreM (Lean.collectAxioms `qcbCandidate_9bb1f0c76a451d2e)
  let names := axioms.toList.map Lean.Name.toString
  let sorrySeen := names.any (fun n => n == "sorryAx")
  let flag := if sorrySeen then "true" else "false"
  let joined := String.intercalate "," names
  logInfo s!"QCB_AXIOM_REPORT|freshReference20261201_5|{flag}|{joined}"

qcbEmitReport
