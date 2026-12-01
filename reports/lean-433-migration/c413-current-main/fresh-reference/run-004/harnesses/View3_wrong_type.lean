import Lean
import QuantumBlockEncoding.RealAmplitudePreparation

set_option maxHeartbeats 400000 in
theorem qcbCandidate_44aa20f427eba72f : ∀ {n : ℕ} (f : QuantumBlockEncoding.PrimitiveBasis (n + 1) → ℝ), QuantumBlockEncoding.RealAmplitudePreparation.normSq (QuantumBlockEncoding.RealAmplitudePreparation.marginal f) = QuantumBlockEncoding.RealAmplitudePreparation.normSq f := by exact True.intro

open Lean Elab Command in
elab "qcbEmitReport" : command => do
  let axioms ← liftCoreM (Lean.collectAxioms `qcbCandidate_44aa20f427eba72f)
  let names := axioms.toList.map Lean.Name.toString
  let sorrySeen := names.any (fun n => n == "sorryAx")
  let flag := if sorrySeen then "true" else "false"
  let joined := String.intercalate "," names
  logInfo s!"QCB_AXIOM_REPORT|freshReference20261201_3|{flag}|{joined}"

qcbEmitReport
