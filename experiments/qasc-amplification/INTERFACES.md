# Formal statements

Use the [column action](../../QuantumBlockEncoding/ConcreteSemantics.lean) and [clean sector](../qasc-ch9/ExactConsumer.lean).

```lean
namespace CoherentSignal
open QuantumBlockEncoding ConcreteSemantics BlockEncodingClassics QASCChapter9
open scoped BigOperators Real

variable {n s d : Nat}

noncomputable def weight (S : Finset (Fin n)) (v : StateVector n ℂ) : ℝ :=
  ∑ i ∈ S, Complex.normSq (v i)

noncomputable def flip (S : Finset (Fin n)) (v : StateVector n ℂ) : StateVector n ℂ :=
  fun i => if i ∈ S then -v i else v i

noncomputable def mirror (x v : StateVector n ℂ) : StateVector n ℂ :=
  (2 * dotProduct (star x) v) • x - v

noncomputable def run (U : FiniteMatrix n n ℂ) (x : StateVector n ℂ)
    (S : Finset (Fin n)) : ℕ → StateVector n ℂ
  | 0 => applyVec U x
  | k + 1 => applyVec U (mirror x (applyVec U.conjTranspose (flip S (run U x S k))))

noncomputable def angle (p : ℝ) : ℝ := Real.arcsin (Real.sqrt p)

noncomputable def rounds (p : ℝ) : ℕ := ⌈π / (4 * angle p)⌉₊ - 1

theorem reflection (U : FiniteMatrix n n ℂ) (x z : StateVector n ℂ)
    (hu : U ∈ _root_.Matrix.unitaryGroup (Fin n) ℂ) :
    applyVec U (mirror x (applyVec U.conjTranspose z)) = mirror (applyVec U x) z

theorem signed_amplitudes (U : FiniteMatrix n n ℂ) (x : StateVector n ℂ)
    (S : Finset (Fin n)) (hu : U ∈ _root_.Matrix.unitaryGroup (Fin n) ℂ)
    (hx : weight Finset.univ x = 1) (k : ℕ) :
    let v := applyVec U x
    let θ := angle (weight S v)
    ∀ i, if i ∈ S then
      (Real.sin θ : ℂ) * run U x S k i = (Real.sin ((2 * (k : ℝ) + 1) * θ) : ℂ) * v i
    else
      (Real.cos θ : ℂ) * run U x S k i = (Real.cos ((2 * (k : ℝ) + 1) * θ) : ℂ) * v i

theorem amplified_weight (U : FiniteMatrix n n ℂ) (x : StateVector n ℂ)
    (S : Finset (Fin n)) (hu : U ∈ _root_.Matrix.unitaryGroup (Fin n) ℂ)
    (hx : weight Finset.univ x = 1) (k : ℕ) :
    let θ := angle (weight S (applyVec U x))
    weight Finset.univ (run U x S k) = 1 ∧
      weight S (run U x S k) = Real.sin ((2 * (k : ℝ) + 1) * θ) ^ 2

theorem known_weight (U : FiniteMatrix n n ℂ) (x : StateVector n ℂ)
    (S : Finset (Fin n)) (hu : U ∈ _root_.Matrix.unitaryGroup (Fin n) ℂ)
    (hx : weight Finset.univ x = 1)
    (hp : 0 < weight S (applyVec U x)) :
    let p := weight S (applyVec U x)
    let k := rounds p
    1 - p ≤ weight S (run U x S k) ∧
      2 * (k : ℝ) + 1 ≤ π / (2 * Real.sqrt p) + 1

theorem clean_sector (U : FiniteMatrix (s * d) (s * d) ℂ)
    (a : Fin s) (b : StateVector d ℂ)
    (hu : U ∈ _root_.Matrix.unitaryGroup (Fin (s * d)) ℂ)
    (hb : (∑ i, Complex.normSq (b i)) = 1) (k : ℕ) :
    let S := Finset.univ.image (productIndex (system := d) a)
    let p := ∑ i, Complex.normSq (cleanOutput U a b i)
    weight S (run U (cleanInput a b) S k) =
      Real.sin ((2 * (k : ℝ) + 1) * angle p) ^ 2

end CoherentSignal
```
