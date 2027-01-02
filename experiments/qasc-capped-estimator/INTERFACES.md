# Capped estimator interfaces

```lean
import MeasuredOutput
import BlockTrial

namespace AmplifiedOutput
open FiniteChannel StateTesting SignalWindow
open QuantumBlockEncoding ConcreteSemantics BlockEncodingClassics QASCChapter9
open scoped BigOperators Matrix.Norms.L2Operator ComplexOrder

variable {d f s : Nat}

noncomputable def reported (M : ℕ) (hit outcome : ℕ → ℝ) : ℕ → ℝ
  | 0 => 0
  | N + 1 => mean M (fun k => hit k * outcome k + (1 - hit k) * reported M hit outcome N)

noncomputable def countMean (p : ℝ) : ℕ → (ℕ → ℝ) → ℝ
  | 0, g => g 0
  | n + 1, g => (1 - p) * countMean p n g + p * countMean p n (fun k => g (k + 1))

noncomputable def tailRisk (n : ℕ) (p target radius : ℝ) : ℝ :=
  countMean p n (fun k => if radius ≤ |(k : ℝ) / n - target| then 1 else 0)

theorem count_moments (n : ℕ) (p a : ℝ) :
    countMean p n (fun _ => 1) = 1 ∧
    countMean p n (fun k => ((k : ℝ) - n * p + a) ^ 2) =
      (n : ℝ) * p * (1 - p) + a ^ 2

theorem biased_tail {n : ℕ} (hn : 0 < n) {p target bias η : ℝ}
    (hp : p ∈ Set.Icc (0 : ℝ) 1) (hb : |p - target| ≤ bias) (hη : 0 < η) :
    0 ≤ tailRisk n p target (bias + η) ∧
    tailRisk n p target (bias + η) ≤ 1 / (4 * n * η ^ 2)

theorem first_report {M : ℕ} (hm : 0 < M) (hit outcome : ℕ → ℝ) (q : ℝ)
    (same : ∀ k, hit k * outcome k = hit k * q) (N : ℕ) :
    reported M hit outcome N = (1 - (1 - mean M hit) ^ N) * q

theorem ray_outcome (U : FiniteMatrix (s * d) (s * d) ℂ) (a : Fin s)
    (b : StateVector d ℂ) (hu : U ∈ _root_.Matrix.unitaryGroup (Fin (s * d)) ℂ)
    (hb : (∑ i, Complex.normSq (b i)) = 1) (Φ : Process d f) (E : Mat f) (k : ℕ) :
    let hit := ∑ i, Complex.normSq (branch U a b k i)
    let z := WithLp.toLp 2 (branch U a b k)
    let y := WithLp.toLp 2 (cleanOutput U a b)
    hit * gain E (Φ (rayDensity z)) = hit * gain E (Φ (rayDensity y))

theorem capped_estimator (A : FiniteMatrix d d ℂ)
    (U : FiniteMatrix (s * d) (s * d) ℂ) (a : Fin s) (b : StateVector d ℂ)
    (α ε : ℝ) (hα : 0 < α) (hu : U ∈ _root_.Matrix.unitaryGroup (Fin (s * d)) ℂ)
    (hb : (∑ i, Complex.normSq (b i)) = 1)
    (hE : ‖A - (α : ℂ) • _root_.Matrix.of (signalSystemBlockProjection s d d U a)‖ ≤ ε)
    (r : ℝ) (hr : ε < r) (hx : r ≤ ‖WithLp.toLp 2 (applyVec A b)‖)
    {Φ : Process d f} (hc : CP Φ) (ht : TP Φ) {E : Mat f} (he : IsTest E)
    (N n : ℕ) (hn : 0 < n) (η : ℝ) (hη : 0 < η) :
    let M := ⌈α / (r - ε)⌉₊
    let hit := fun k => ∑ i, Complex.normSq (branch U a b k i)
    let outcome := fun k => gain E (Φ (rayDensity (WithLp.toLp 2 (branch U a b k))))
    let q := gain E (Φ (rayDensity (WithLp.toLp 2 (cleanOutput U a b))))
    let p := gain E (Φ (rayDensity (WithLp.toLp 2 (applyVec A b))))
    let θ := reported M hit outcome N
    let β := ε / r + (3 / 4 : ℝ) ^ N
    θ = (1 - (1 - mean M hit) ^ N) * q ∧ θ ∈ Set.Icc (0 : ℝ) 1 ∧
      |θ - p| ≤ β ∧ 0 ≤ tailRisk n θ p (β + η) ∧
      tailRisk n θ p (β + η) ≤ 1 / (4 * n * η ^ 2) ∧
      (n : ℝ) * calls M hit N ≤ 4 * n * M

end AmplifiedOutput
```
