import SwapBlock

/-! Normalization from a unitary column and positivity from the partial trace. -/

namespace ParallelBlock
open Matrix QuantumBlockEncoding.BlockEncodingClassics QITInstrument
open QuantumBlockEncoding.Robin.ComplexLCU QITMarginal
open scoped Kronecker ComplexOrder

theorem column_norm {d r : Nat} (P : Prep d r) (z : Fin d × Fin r)
    (hp : P ∈ Matrix.unitaryGroup _ ℂ) :
    star (prepared P z) ⬝ᵥ prepared P z = 1 := by
  have h := congrArg (fun M : Prep d r => M z z) (Matrix.mem_unitaryGroup_iff'.mp hp)
  simpa only [Matrix.star_eq_conjTranspose, Matrix.mul_apply, conjTranspose_apply,
    one_apply_eq, prepared, dotProduct, Pi.star_apply] using h

theorem density_encoding {d r : Nat} (P : Prep d r) (z : Fin d × Fin r)
    (hp : P ∈ Matrix.unitaryGroup _ ℂ) (ρ : Sq d)
    (hr : traceRight (vecMulVec (prepared P z) (star (prepared P z))) = ρ) :
    sandwich P P ∈ Matrix.unitaryGroup _ ℂ ∧
    signalKraus (sandwich P P) (slot z) (slot z) = ρ ∧ ρ.PosSemidef ∧ ρ.trace = 1 := by
  subst ρ
  refine ⟨sandwich_unitary P P hp hp, sandwich_block P P z z,
    positive_traceRight _ (posSemidef_vecMulVec_self_star _), ?_⟩
  rw [trace_traceRight, trace_vecMulVec, dotProduct_comm]
  exact column_norm P z hp

end ParallelBlock
