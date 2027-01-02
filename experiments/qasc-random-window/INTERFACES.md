# Formal statements

Use the [coherent action](../qasc-amplification/INTERFACES.md) and all of its finite column conventions.

```lean
namespace SignalWindow
open CoherentSignal
open QuantumBlockEncoding ConcreteSemantics BlockEncodingClassics QASCChapter9
open scoped BigOperators Real

variable {n s d : Nat}

noncomputable def mean (M : ℕ) (f : ℕ → ℝ) : ℝ :=
  (∑ k ∈ Finset.range M, f k) / (M : ℝ)

noncomputable def budget (L : ℝ) : ℕ := ⌈1 / Real.sqrt L⌉₊

noncomputable def chance (U : FiniteMatrix n n ℂ) (x : StateVector n ℂ)
    (S : Finset (Fin n)) (M : ℕ) : ℝ :=
  mean M (fun k => weight S (run U x S k))

theorem window_identity (U : FiniteMatrix n n ℂ) (x : StateVector n ℂ)
    (S : Finset (Fin n)) (hu : U ∈ _root_.Matrix.unitaryGroup (Fin n) ℂ)
    (hx : weight Finset.univ x = 1) {M : ℕ} (hm : 0 < M) :
    let θ := angle (weight S (applyVec U x))
    4 * (M : ℝ) * Real.sin (2 * θ) * (chance U x S M - 1 / 2) =
      -Real.sin (4 * (M : ℝ) * θ)

theorem window_cost {M : ℕ} (hm : 0 < M) :
    mean M (fun k => 2 * (k : ℝ) + 1) = (M : ℝ) ∧
      ∀ k : ℕ, k < M → 2 * k + 1 ≤ 2 * M - 1

theorem guaranteed (U : FiniteMatrix n n ℂ) (x : StateVector n ℂ)
    (S : Finset (Fin n)) (hu : U ∈ _root_.Matrix.unitaryGroup (Fin n) ℂ)
    (hx : weight Finset.univ x = 1)
    {L : ℝ} (hl : 0 < L) (hp : L ≤ weight S (applyVec U x)) :
    let M := budget L
    0 < M ∧ 1 / 4 ≤ chance U x S M ∧ chance U x S M ≤ 1 ∧
      (M : ℝ) < 1 / Real.sqrt L + 1

theorem repeated (U : FiniteMatrix n n ℂ) (x : StateVector n ℂ)
    (S : Finset (Fin n)) (hu : U ∈ _root_.Matrix.unitaryGroup (Fin n) ℂ)
    (hx : weight Finset.univ x = 1)
    {L : ℝ} (hl : 0 < L) (hp : L ≤ weight S (applyVec U x)) (t : ℕ) :
    (1 - chance U x S (budget L)) ^ t ≤ (3 / 4 : ℝ) ^ t

theorem clean_guarantee (U : FiniteMatrix (s * d) (s * d) ℂ)
    (a : Fin s) (b : StateVector d ℂ)
    (hu : U ∈ _root_.Matrix.unitaryGroup (Fin (s * d)) ℂ)
    (hb : (∑ i, Complex.normSq (b i)) = 1)
    {L : ℝ} (hl : 0 < L) (hp : L ≤ ∑ i, Complex.normSq (cleanOutput U a b i)) :
    let S := Finset.univ.image (productIndex (system := d) a)
    1 / 4 ≤ chance U (cleanInput a b) S (budget L)

end SignalWindow
```
