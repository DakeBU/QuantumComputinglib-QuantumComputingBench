# Formal statements

Use the [unitary action](../qasc-amplification/INTERFACES.md), [mean](../qasc-random-window/INTERFACES.md) and [block action](../qasc-ch9/ExactConsumer.lean).

```lean
namespace AmplifiedOutput
open CoherentSignal SignalWindow
open QuantumBlockEncoding ConcreteSemantics BlockEncodingClassics QASCChapter9
open scoped BigOperators Matrix.Norms.L2Operator

variable {n s d : Nat}

noncomputable def calls (M : ℕ) (hit : ℕ → ℝ) : ℕ → ℝ
  | 0 => 0
  | N + 1 => mean M (fun k => 2 * (k : ℝ) + 1 + (1 - hit k) * calls M hit N)

noncomputable def branch (U : FiniteMatrix (s * d) (s * d) ℂ)
    (a : Fin s) (b : StateVector d ℂ) (k : ℕ) : StateVector d ℂ :=
  let S := Finset.univ.image (productIndex (system := d) a)
  fun i => run U (cleanInput a b) S k (productIndex a i)

noncomputable def fidelity (x y : EuclideanSpace ℂ (Fin d)) : ℝ :=
  ‖inner ℂ x y‖ ^ 2 / (‖x‖ ^ 2 * ‖y‖ ^ 2)

theorem stopped_cost {M : ℕ} (hm : 0 < M) (hit : ℕ → ℝ)
    (lo : 1 / 4 ≤ mean M hit) (hi : mean M hit ≤ 1) (N : ℕ) :
    calls M hit N = (M : ℝ) * (1 - (1 - mean M hit) ^ N) / mean M hit ∧
    calls M hit N ≤ 4 * (M : ℝ)

theorem success_ray (U : FiniteMatrix (s * d) (s * d) ℂ) (a : Fin s) (b : StateVector d ℂ)
    (hu : U ∈ _root_.Matrix.unitaryGroup (Fin (s * d)) ℂ)
    (hb : (∑ i, Complex.normSq (b i)) = 1) (k : ℕ)
    (hk : branch U a b k ≠ 0) :
    ∃ c : ℝ, c ≠ 0 ∧ branch U a b k = (c : ℂ) • cleanOutput U a b

theorem output_quality (A : FiniteMatrix d d ℂ)
    (U : FiniteMatrix (s * d) (s * d) ℂ) (a : Fin s) (b : StateVector d ℂ)
    (α ε : ℝ) (hα : 0 < α) (hu : U ∈ _root_.Matrix.unitaryGroup (Fin (s * d)) ℂ)
    (hb : (∑ i, Complex.normSq (b i)) = 1)
    (hE : ‖A - (α : ℂ) • _root_.Matrix.of (signalSystemBlockProjection s d d U a)‖ ≤ ε)
    (hm : ε < ‖WithLp.toLp 2 (applyVec A b)‖) (k : ℕ) (hk : branch U a b k ≠ 0) :
    let x := WithLp.toLp 2 (applyVec A b)
    let y := (α : ℂ) • WithLp.toLp 2 (cleanOutput U a b)
    let z := WithLp.toLp 2 (branch U a b k)
    fidelity x z = fidelity x y ∧ 1 - fidelity x z ≤ ε ^ 2 / ‖x‖ ^ 2

theorem certified_trial (A : FiniteMatrix d d ℂ)
    (U : FiniteMatrix (s * d) (s * d) ℂ) (a : Fin s) (b : StateVector d ℂ)
    (α ε : ℝ) (hα : 0 < α) (hu : U ∈ _root_.Matrix.unitaryGroup (Fin (s * d)) ℂ)
    (hb : (∑ i, Complex.normSq (b i)) = 1)
    (hE : ‖A - (α : ℂ) • _root_.Matrix.of (signalSystemBlockProjection s d d U a)‖ ≤ ε)
    (r : ℝ) (hr : ε < r) (hx : r ≤ ‖WithLp.toLp 2 (applyVec A b)‖) (N : ℕ) :
    let M := ⌈α / (r - ε)⌉₊
    let hit := fun k => ∑ i, Complex.normSq (branch U a b k i)
    0 < M ∧ 1 / 4 ≤ mean M hit ∧ mean M hit ≤ 1 ∧
      (1 - mean M hit) ^ N ≤ (3 / 4 : ℝ) ^ N ∧
      calls M hit N = (M : ℝ) * (1 - (1 - mean M hit) ^ N) / mean M hit ∧
      calls M hit N ≤ 4 * (M : ℝ)

end AmplifiedOutput
```
