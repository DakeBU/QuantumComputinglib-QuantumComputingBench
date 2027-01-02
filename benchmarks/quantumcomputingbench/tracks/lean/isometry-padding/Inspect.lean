import Lean
import Reference

open Lean Elab Command

/-- Read direct value references and transitive axioms from the imported proof file. -/
elab "inspectRoots" : command => do
  let env ← getEnv
  let mut rows := #[]
  for (n, ci) in env.constants do
    if !n.toString.startsWith "qcb_step_" then continue
    let some idx := env.getModuleIdxFor? n | throwError "missing owner {n}"
    unless env.header.moduleNames[idx.toNat]! == `Reference do
      throwError "unexpected owner {n}"
    let some value := ci.value? (allowOpaque := true) | throwError "missing proof {n}"
    let names := fun a : Array Name => (a.map Name.toString).qsort (· < ·)
    let axs ← collectAxioms n
    rows := rows.push <| Json.mkObj [
      ("name", toJson n.toString),
      ("value", toJson (names value.getUsedConstants)),
      ("axioms", toJson (names axs))]
  logInfo s!"OBLIGATIONS|{(Json.arr rows).compress}"

inspectRoots
