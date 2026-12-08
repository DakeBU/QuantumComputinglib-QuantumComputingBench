import QuantumBlockEncoding.BlockEncoding
import QuantumBlockEncoding.PrimitiveSemantics
import QuantumBlockEncoding.RealAmplitudePreparation
import QuantumBlockEncoding.AdjacentGivens
import QuantumBlockEncoding.TensorTrainCanonical

set_option pp.all true
set_option pp.universes true
open Lean Elab Command in
elab "freshReferenceAudit" : command => do
  let roots := [``QuantumBlockEncoding.standardRyMatrix,
    ``QuantumBlockEncoding.PrimitiveBasis,
    ``QuantumBlockEncoding.flipBit,
    ``QuantumBlockEncoding.RealAmplitudePreparation.pairNorm,
    ``QuantumBlockEncoding.RealAmplitudePreparation.marginal,
    ``QuantumBlockEncoding.RealAmplitudePreparation.normSq,
    ``QuantumBlockEncoding.RealAmplitudePreparation.prepareCircuit_firstColumn,
    ``QuantumBlockEncoding.AdjacentGivens.rotateRows,
    ``QuantumBlockEncoding.AdjacentGivens.planeMatrix,
    ``QuantumBlockEncoding.TensorTrainCanonical.Core,
    ``QuantumBlockEncoding.TensorTrainCanonical.complexCore]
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
