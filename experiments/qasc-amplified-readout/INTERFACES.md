# Amplified readout interfaces

```lean
import OutputQuality
import GapMetric

namespace AmplifiedOutput
open FiniteChannel StateTesting

variable {d f : Nat}

noncomputable def rayDensity (x : EuclideanSpace ℂ (Fin d)) : Mat d :=
  ((‖x‖ ^ 2)⁻¹ : ℝ) • Matrix.vecMulVec x.ofLp (star x.ofLp)

theorem ray_state {x : EuclideanSpace ℂ (Fin d)} (hx : x ≠ 0) :
    (rayDensity x).PosSemidef ∧ (rayDensity x).trace = 1 ∧
      rayDensity x * rayDensity x = rayDensity x

theorem ray_overlap {x z : EuclideanSpace ℂ (Fin d)} (hx : x ≠ 0) (hz : z ≠ 0) :
    (rayDensity x * rayDensity z).trace = (fidelity x z : ℂ) ∧
      rayDensity x * rayDensity z * rayDensity x = fidelity x z • rayDensity x

theorem pure_gap {x z : EuclideanSpace ℂ (Fin d)} (hx : x ≠ 0) (hz : z ≠ 0) :
    gap (rayDensity x) (rayDensity z) ^ 2 = 1 - fidelity x z

theorem readout_distance {x z : EuclideanSpace ℂ (Fin d)} (hx : x ≠ 0) (hz : z ≠ 0)
    {Φ : Process d f} (hc : CP Φ) (ht : TP Φ) {E : Mat f} (he : IsTest E) :
    |gain E (Φ (rayDensity x)) - gain E (Φ (rayDensity z))| ^ 2 ≤ 1 - fidelity x z

open CoherentSignal SignalWindow
open QuantumBlockEncoding ConcreteSemantics BlockEncodingClassics QASCChapter9
open scoped BigOperators Matrix.Norms.L2Operator

theorem amplified_readout {s : Nat} (A : FiniteMatrix d d ℂ)
    (U : FiniteMatrix (s * d) (s * d) ℂ) (a : Fin s) (b : StateVector d ℂ)
    (α ε : ℝ) (hα : 0 < α) (hu : U ∈ _root_.Matrix.unitaryGroup (Fin (s * d)) ℂ)
    (hb : (∑ i, Complex.normSq (b i)) = 1)
    (hE : ‖A - (α : ℂ) • _root_.Matrix.of (signalSystemBlockProjection s d d U a)‖ ≤ ε)
    (hm : ε < ‖WithLp.toLp 2 (applyVec A b)‖) (k : ℕ) (hk : branch U a b k ≠ 0)
    {Φ : Process d f} (hc : CP Φ) (ht : TP Φ) {E : Mat f} (he : IsTest E) :
    let x := WithLp.toLp 2 (applyVec A b)
    let z := WithLp.toLp 2 (branch U a b k)
    |gain E (Φ (rayDensity x)) - gain E (Φ (rayDensity z))| ≤ ε / ‖x‖

end AmplifiedOutput
```
