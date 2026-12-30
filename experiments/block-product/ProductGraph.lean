import Lean
import ProductChecks

/-! Observe explicit constant references in compiled types and proof values.
Follow local proof helpers but stop at the imported foundations. -/

open Lean

private def owner (env : Environment) (n : Name) : Name := Id.run do
  let some idx := env.getModuleIdxFor? n | return .anonymous
  return env.header.moduleNames[idx.toNat]!

open Lean Elab Command in
elab "productEvidence" : command => do
  let env ← getEnv
  let roots := #[`SignalProduct.separate_unitary, `SignalProduct.separate_linear,
    `SignalProduct.sharp_product, `SignalProduct.coherent_return, `SignalProduct.shared_uniform,
    `SignalProduct.separate_output_error]
  let localModules := #[`SignalLayout, `NormTransport, `DistinctSignals, `DistinctError,
    `Leakage, `SharedError, `SharedChain, `ProductAction, `ProductWitness]
  let mut todo := roots
  let mut seen : NameSet := {}
  let mut rows := #[]
  while !todo.isEmpty do
    let n := todo.back!
    todo := todo.pop
    if seen.contains n then continue
    seen := seen.insert n
    if rows.size ≥ 80 then throwError "unexpected local dependency expansion"
    let some ci := env.find? n | throwError "missing constant {n}"
    let some value := ci.value? (allowOpaque := true) | throwError "missing value for {n}"
    let refs := value.getUsedConstants
    for dep in refs do
      if localModules.contains (owner env dep) then
        let some info := env.find? dep | throwError "missing dependency {dep}"
        if (info.value? (allowOpaque := true)).isSome then todo := todo.push dep
    let sorted := fun a : Array Name => (a.map Name.toString).qsort (· < ·)
    let axs ← collectAxioms n
    rows := rows.push <| Json.mkObj [
      ("name", toJson n.toString), ("module", toJson (owner env n).toString),
      ("type", toJson (sorted ci.type.getUsedConstants)),
      ("value", toJson (sorted refs)), ("axioms", toJson (sorted axs))]
  logInfo s!"PRODUCT_GRAPH|{(Json.arr rows).compress}"

productEvidence
