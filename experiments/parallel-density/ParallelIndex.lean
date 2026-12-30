import ParallelLayout

namespace ParallelBlock
open Matrix QuantumBlockEncoding.BlockEncodingClassics QITInstrument
open QuantumBlockEncoding.Robin.ComplexLCU QITMarginal
open scoped Kronecker ComplexOrder

theorem pair_index {s d : Nat} (a : Fin s) (i : Fin d) :
    finProdFinEquiv (a, i) = productIndex a i := by
  apply Fin.ext
  change i.val + d * a.val = a.val * d + i.val
  ac_rfl

end ParallelBlock
