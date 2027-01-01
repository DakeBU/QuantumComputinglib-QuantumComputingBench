# Concrete channel test

This packet extends the independent qubit example from the plan review.
The explicit threshold keeps the channel witnesses in the conclusion.
The last test checks whether a successful pure probe can be replaced by
an arbitrary joint state with the same marginal. Both probes use exactly
the same reference dimension. The mixed probe must fail despite agreeing
on the system marginal and hence on every scalar overlap.

```lean
namespace ChannelTesting
open Matrix FiniteChannel QITInstrument QITMarginal
open scoped ComplexOrder Kronecker

noncomputable def qubitErrors : Family 2 2 3 :=
  ![!![3 / 5, 0; 0, -(3 / 5)], !![0, 4 / 5; 0, 0], !![0, 0; 4 / 5, 0]]

noncomputable def qubitNoise : Process 2 2 where
  toFun X := branch (fun _ : Unit => qubitErrors) X ()
  map_add' X Y := by simp only [branch, Matrix.mul_add, Matrix.add_mul, Finset.sum_add_distrib]
  map_smul' c X := by
    simp only [branch, Matrix.mul_smul, Matrix.smul_mul, Finset.smul_sum, RingHom.id_apply]

theorem qubit_threshold :
    CP (LinearMap.id : Process 2 2) ∧ TP (LinearMap.id : Process 2 2) ∧
    CP qubitNoise ∧ TP qubitNoise ∧
      ∀ r, Feasible LinearMap.id qubitNoise r ↔ 2 ≤ r

theorem qubit_separation :
    ∃ Φ Ψ : Process 2 2, CP Φ ∧ TP Φ ∧ CP Ψ ∧ TP Ψ ∧
      Feasible Φ Ψ 2 ∧ ¬ Feasible Φ Ψ 1

theorem same_marginal :
    ∃ (X : Joint 2 2) (ψ : Fin 2 × Fin 2 → ℂ),
      X.PosSemidef ∧ X.trace = 1 ∧ star ψ ⬝ᵥ ψ = 1 ∧
      traceRight X = traceRight (vecMulVec ψ (star ψ)) ∧
      Perfect LinearMap.id qubitNoise (vecMulVec ψ (star ψ)) ∧
      ¬ Perfect LinearMap.id qubitNoise X

end ChannelTesting
```
