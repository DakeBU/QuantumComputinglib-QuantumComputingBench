# Fixed interfaces

Read `productIndex a i` and `finProdFinEquiv (a,i)` as the index
`a*d + i` for second dimension `d`. A permutation matrix sends a
basis column to the basis column at its image. For signal block
`signalKraus U a b` the input sector is `a`, the output sector is
`b`. The partial trace `traceRight` sums entries at equal second
coordinates. The ambient inner product conjugates the first argument.

```lean
import SignalOperators
import Marginal
import QuantumBlockEncoding.Robin.ComplexLCU

namespace ParallelBlock

open Matrix QuantumBlockEncoding.BlockEncodingClassics QITInstrument
open QuantumBlockEncoding.Robin.ComplexLCU QITMarginal
open scoped Kronecker ComplexOrder

abbrev Sq (n : Nat) := Matrix (Fin n) (Fin n) ℂ

def wires (l d r e : Nat) :
    (Fin (l*d) × Fin (r*e)) ≃ Fin ((l*r)*(d*e)) :=
  (Equiv.prodCongr finProdFinEquiv.symm finProdFinEquiv.symm).trans
    ((Equiv.prodProdProdComm _ _ _ _).trans
      ((Equiv.prodCongr finProdFinEquiv finProdFinEquiv).trans finProdFinEquiv))

noncomputable def parallel {l d r e : Nat} (U : Sq (l*d)) (V : Sq (r*e)) :
    Sq ((l*r)*(d*e)) :=
  reindexAlgEquiv ℂ ℂ (wires l d r e) (U ⊗ₖ V)

noncomputable def flat {d e : Nat} (A : Sq d) (B : Sq e) : Sq (d*e) :=
  reindexAlgEquiv ℂ ℂ finProdFinEquiv (A ⊗ₖ B)

abbrev Prep (d r : Nat) := Matrix (Fin d × Fin r) (Fin d × Fin r) ℂ

def slot {d r : Nat} (z : Fin d × Fin r) : Fin (d*r) := finProdFinEquiv z

def address (d r : Nat) : ((Fin d × Fin r) × Fin d) ≃ Fin (d*r*d) :=
  (Equiv.prodCongr finProdFinEquiv (Equiv.refl _)).trans finProdFinEquiv

def exchange (d r : Nat) : Equiv.Perm ((Fin d × Fin r) × Fin d) where
  toFun p := ((p.2, p.1.2), p.1.1)
  invFun p := ((p.2, p.1.2), p.1.1)
  left_inv _ := rfl
  right_inv _ := rfl

noncomputable def sandwich {d r : Nat} (P Q : Prep d r) : Sq (d*r*d) :=
  reindexAlgEquiv ℂ ℂ (address d r)
    ((Pᴴ ⊗ₖ (1 : Sq d)) * (equivPermutationMatrix (exchange d r) * (Q ⊗ₖ (1 : Sq d))))

def prepared {d r : Nat} (P : Prep d r) (z : Fin d × Fin r) :
    Fin d × Fin r → ℂ := fun x => P x z

theorem parallel_scaled {l d r e : Nat} (U : Sq (l*d)) (V : Sq (r*e))
    (a : Fin l) (b : Fin r) (α β : ℝ) :
    ((α * β : ℝ) : ℂ) • signalKraus (parallel U V) (productIndex a b) (productIndex a b) =
      flat ((α : ℂ) • signalKraus U a a) ((β : ℂ) • signalKraus V b b)

theorem sandwich_block {d r : Nat} (P Q : Prep d r) (z w : Fin d × Fin r) :
    signalKraus (sandwich P Q) (slot z) (slot w) =
      traceRight (vecMulVec (prepared Q z) (star (prepared P w)))

theorem density_encoding {d r : Nat} (P : Prep d r) (z : Fin d × Fin r)
    (hp : P ∈ Matrix.unitaryGroup _ ℂ) (ρ : Sq d)
    (hr : traceRight (vecMulVec (prepared P z) (star (prepared P z))) = ρ) :
    sandwich P P ∈ Matrix.unitaryGroup _ ℂ ∧
    signalKraus (sandwich P P) (slot z) (slot z) = ρ ∧ ρ.PosSemidef ∧ ρ.trace = 1

end ParallelBlock
```
