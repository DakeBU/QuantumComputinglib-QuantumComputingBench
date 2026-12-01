import ReferenceChecks

set_option pp.all true
set_option pp.universes true
set_option pp.width 160
open Lean Elab Command in
elab "freshReferenceAudit" : command => do
  let roots := [``QuantumComputingBench.ReferenceChecks.addressBoundary,
    ``QuantumComputingBench.ReferenceChecks.addressWidth,
    ``QuantumComputingBench.ReferenceChecks.disjointDemandNotMax,
    ``QuantumComputingBench.ReferenceChecks.flipInvolution,
    ``QuantumComputingBench.ReferenceChecks.halfAngle,
    ``QuantumComputingBench.ReferenceChecks.oracleAbstractGate,
    ``QuantumComputingBench.ReferenceChecks.oracleResourceTuple,
    ``QuantumComputingBench.ReferenceChecks.planeDet,
    ``QuantumComputingBench.ReferenceChecks.resourceWitness,
    ``QuantumComputingBench.ReferenceChecks.ryZero,
    ``QuantumComputingBench.ReferenceChecks.sparseHasZero,
    ``QuantumComputingBench.ReferenceChecks.sparseNonnegative,
    ``QuantumComputingBench.ReferenceChecks.sparseNotStrictlyPositive,
    ``QuantumComputingBench.ReferenceChecks.sparsePositiveMass,
    ``QuantumComputingBench.ReferenceChecks.sparsePrepared,
    ``QuantumComputingBench.ReferenceChecks.zeroSplit]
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
