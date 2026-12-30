import Completion
import ParallelTensor

/-! Two physical checks that are invisible on real, identical basis sectors. -/

namespace ParallelBlock
open Matrix QuantumBlockEncoding.BlockEncodingClassics QITInstrument
open QuantumBlockEncoding.Robin.ComplexLCU QITMarginal
open scoped Kronecker ComplexOrder

/-- A global phase on the preparation cancels only with the correct inverse. -/
theorem wrong_adjoint :
    let P : Prep 2 1 := Complex.I • (1 : Prep 2 1)
    let z : Fin 2 × Fin 1 := (1,0)
    P ∈ Matrix.unitaryGroup _ ℂ ∧
      signalKraus (sandwich P P) (slot z) (slot z) 1 1 = 1 ∧
      signalKraus (sandwich P Pᴴ) (slot z) (slot z) 1 1 = -1 := by
  intro P z
  constructor
  · apply Matrix.mem_unitaryGroup_iff'.mpr
    simp [P, smul_smul, Complex.I_mul_I]
  · rw [sandwich_block, sandwich_block]
    simp [traceRight, vecMulVec_apply, prepared, P, z, Matrix.one_apply, Complex.I_mul_I]

/-- Swapping the selected sectors transposes a real, nonsymmetric matrix unit.
The environment is unchanged. Tracing over the first wire would instead
annihilate both cross terms. -/
theorem different_sectors :
    let P : Prep 2 2 := 1
    let z : Fin 2 × Fin 2 := (1,0)
    let w : Fin 2 × Fin 2 := (0,0)
    signalKraus (sandwich P P) (slot z) (slot w) 1 0 = 1 ∧
      signalKraus (sandwich P P) (slot w) (slot z) 1 0 = 0 := by
  intro P z w
  rw [sandwich_block, sandwich_block]
  simp [traceRight, vecMulVec_apply, prepared, P, z, w, Matrix.one_apply, Fin.sum_univ_two]

end ParallelBlock
