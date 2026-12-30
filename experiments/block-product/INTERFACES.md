# Interface packet

Lean 4.33.0 with Mathlib. Matrix products use ordinary column action,
the norm is the Euclidean operator norm and unitaryGroup is the usual
unitary group. For i in Fin m and j in Fin n, productIndex i j has
value i*n+j. The equivalence finProdFinEquiv uses the same order.
For U on Fin (s*d) and a, b in Fin s, signalKraus U a b is the d by d
matrix with (i,j) entry U (productIndex b i) (productIndex a j).
In particular the first argument after U specifies the input sector.

```lean
import SignalOperators
import ApproximateConsumer
import Mathlib.LinearAlgebra.Matrix.Kronecker

namespace SignalProduct

open QuantumBlockEncoding.BlockEncodingClassics QITInstrument
open scoped Matrix.Norms.L2Operator

def pack (l r d : Nat) : ((Fin l × Fin r) × Fin d) ≃ Fin (l*r*d) :=
  (Equiv.prodCongr finProdFinEquiv (Equiv.refl _)).trans finProdFinEquiv

noncomputable def liftLeft {l d : Nat} (r : Nat)
    (U : Matrix (Fin (l*d)) (Fin (l*d)) ℂ) : Matrix (Fin (l*r*d)) (Fin (l*r*d)) ℂ :=
  Matrix.of fun i j =>
    let x := (pack l r d).symm i
    let y := (pack l r d).symm j
    if x.1.2 = y.1.2 then U (productIndex x.1.1 x.2) (productIndex y.1.1 y.2) else 0

noncomputable def liftRight {r d : Nat} (l : Nat)
    (V : Matrix (Fin (r*d)) (Fin (r*d)) ℂ) : Matrix (Fin (l*r*d)) (Fin (l*r*d)) ℂ :=
  Matrix.of fun i j =>
    let x := (pack l r d).symm i
    let y := (pack l r d).symm j
    if x.1.1 = y.1.1 then V (productIndex x.1.2 x.2) (productIndex y.1.2 y.2) else 0

noncomputable def separate {l r d : Nat}
    (U : Matrix (Fin (l*d)) (Fin (l*d)) ℂ) (V : Matrix (Fin (r*d)) (Fin (r*d)) ℂ) :=
  liftLeft r U * liftRight l V

theorem separate_unitary {l r d : Nat}
    (U : Matrix (Fin (l*d)) (Fin (l*d)) ℂ) (V : Matrix (Fin (r*d)) (Fin (r*d)) ℂ)
    (hu : U ∈ Matrix.unitaryGroup _ ℂ) (hv : V ∈ Matrix.unitaryGroup _ ℂ) :
    separate U V ∈ Matrix.unitaryGroup _ ℂ

theorem separate_block {l r d : Nat}
    (U : Matrix (Fin (l*d)) (Fin (l*d)) ℂ) (V : Matrix (Fin (r*d)) (Fin (r*d)) ℂ)
    (a : Fin l) (b : Fin r) :
    signalKraus (separate U V) (productIndex a b) (productIndex a b) =
      signalKraus U a a * signalKraus V b b

theorem separate_error {l r d : Nat}
    (U : Matrix (Fin (l*d)) (Fin (l*d)) ℂ) (V : Matrix (Fin (r*d)) (Fin (r*d)) ℂ)
    (a : Fin l) (b : Fin r) (A B : Matrix (Fin d) (Fin d) ℂ)
    (α β δ ε : ℝ) (hα : 0 < α) (hβ : 0 < β)
    (hu : U ∈ Matrix.unitaryGroup _ ℂ) (hv : V ∈ Matrix.unitaryGroup _ ℂ)
    (hA : ‖A - (α : ℂ) • signalKraus U a a‖ ≤ δ)
    (hB : ‖B - (β : ℂ) • signalKraus V b b‖ ≤ ε) :
    ‖A * B - ((α * β : ℝ) : ℂ) • signalKraus (separate U V)
      (productIndex a b) (productIndex a b)‖ ≤ α * ε + β * δ + δ * ε

theorem shared_error {s d : Nat} (a : Fin s)
    (U V : Matrix (Fin (s*d)) (Fin (s*d)) ℂ) (A B : Matrix (Fin d) (Fin d) ℂ)
    (hu : U ∈ Matrix.unitaryGroup _ ℂ) (hv : V ∈ Matrix.unitaryGroup _ ℂ)
    (ha : A ∈ Matrix.unitaryGroup _ ℂ) (hb : B ∈ Matrix.unitaryGroup _ ℂ)
    (δ ε : ℝ) (hA : ‖A - signalKraus U a a‖ ≤ δ) (hB : ‖B - signalKraus V a a‖ ≤ ε) :
    ‖A * B - signalKraus (U * V) a a‖ ≤ δ + ε + 2 * Real.sqrt (δ * ε)

end SignalProduct
```
