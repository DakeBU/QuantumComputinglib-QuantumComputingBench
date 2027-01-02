# Repeated estimator interfaces

```lean
import CappedEstimate
import Mathlib.Data.List.Sort

namespace AmplifiedOutput
open FiniteChannel StateTesting SignalWindow
open QuantumBlockEncoding ConcreteSemantics BlockEncodingClassics QASCChapter9
open scoped BigOperators Matrix.Norms.L2Operator ComplexOrder

variable {d f s : Nat}

noncomputable def outlier (n : ℕ) (target radius : ℝ) (k : ℕ) : Bool :=
  decide (radius ≤ |(k : ℝ) / n - target|)

noncomputable def middle (s : ℕ) (xs : List ℕ) : ℕ :=
  (xs.mergeSort (· ≤ ·))[s]?.getD 0

noncomputable def grouped (n : ℕ) (p : ℝ) : ℕ → (List ℕ → ℝ) → ℝ
  | 0, g => g []
  | t + 1, g => countMean p n (fun k => grouped n p t (fun xs => g (k :: xs)))

noncomputable def medianRisk (s n : ℕ) (p target radius : ℝ) : ℝ :=
  grouped n p (2 * s + 1) (fun xs =>
    if outlier n target radius (middle s xs) then 1 else 0)

theorem median_bad {n s : ℕ} (hn : 0 < n) (target radius : ℝ)
    (xs : List ℕ) (h : xs.length = 2 * s + 1)
    (bad : outlier n target radius (middle s xs) = true) :
    s + 1 ≤ xs.countP (outlier n target radius)

theorem exponential_count (n : ℕ) (p target radius : ℝ) (t : ℕ) :
    grouped n p t (fun xs => (3 : ℝ) ^ xs.countP (outlier n target radius)) =
      (1 + 2 * tailRisk n p target radius) ^ t

theorem median_tail {n : ℕ} (hn : 0 < n) {p target radius : ℝ}
    (hp : p ∈ Set.Icc (0 : ℝ) 1) (small : tailRisk n p target radius ≤ 1 / 4)
    (s : ℕ) :
    0 ≤ medianRisk s n p target radius ∧
      medianRisk s n p target radius ≤ (3 / 4 : ℝ) ^ s / 2

theorem reliable_estimator (A : FiniteMatrix d d ℂ)
    (U : FiniteMatrix (s * d) (s * d) ℂ) (a : Fin s) (b : StateVector d ℂ)
    (α ε : ℝ) (hα : 0 < α) (hu : U ∈ _root_.Matrix.unitaryGroup (Fin (s * d)) ℂ)
    (hb : (∑ i, Complex.normSq (b i)) = 1)
    (hE : ‖A - (α : ℂ) • _root_.Matrix.of (signalSystemBlockProjection s d d U a)‖ ≤ ε)
    (r : ℝ) (hr : ε < r) (hx : r ≤ ‖WithLp.toLp 2 (applyVec A b)‖)
    {Φ : Process d f} (hc : CP Φ) (ht : TP Φ) {E : Mat f} (he : IsTest E)
    (N n j : ℕ) (hn : 0 < n) (η : ℝ) (hη : 0 < η)
    (enough : 1 ≤ (n : ℝ) * η ^ 2) :
    let M := ⌈α / (r - ε)⌉₊
    let hit := fun k => ∑ i, Complex.normSq (branch U a b k i)
    let outcome := fun k => gain E (Φ (rayDensity (WithLp.toLp 2 (branch U a b k))))
    let p := gain E (Φ (rayDensity (WithLp.toLp 2 (applyVec A b))))
    let θ := reported M hit outcome N
    let β := ε / r + (3 / 4 : ℝ) ^ N
    0 ≤ medianRisk j n θ p (β + η) ∧
      medianRisk j n θ p (β + η) ≤ (3 / 4 : ℝ) ^ j / 2 ∧
      (2 * (j : ℝ) + 1) * n * calls M hit N ≤ 4 * (2 * (j : ℝ) + 1) * n * M

end AmplifiedOutput
```
