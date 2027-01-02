import SignalWeight
import AngleBudget

namespace CoherentSignal
open QuantumBlockEncoding ConcreteSemantics BlockEncodingClassics QASCChapter9
open scoped BigOperators Real

variable {n s d : Nat}

theorem known_weight (U : FiniteMatrix n n ℂ) (x : StateVector n ℂ)
    (S : Finset (Fin n)) (hu : U ∈ _root_.Matrix.unitaryGroup (Fin n) ℂ)
    (hx : weight Finset.univ x = 1)
    (hp : 0 < weight S (applyVec U x)) :
    let p := weight S (applyVec U x)
    let k := rounds p
    1 - p ≤ weight S (run U x S k) ∧
      2 * (k : ℝ) + 1 ≤ π / (2 * Real.sqrt p) + 1 := by
  intro p k
  have hq := (bounds (applyVec U x) S (total U x hu hx)).2
  have h := choice_bound hp hq
  exact ⟨h.1.trans_eq (amplified_weight U x S hu hx k).2.symm, h.2⟩

theorem clean_sector (U : FiniteMatrix (s * d) (s * d) ℂ)
    (a : Fin s) (b : StateVector d ℂ)
    (hu : U ∈ _root_.Matrix.unitaryGroup (Fin (s * d)) ℂ)
    (hb : (∑ i, Complex.normSq (b i)) = 1) (k : ℕ) :
    let S := Finset.univ.image (productIndex (system := d) a)
    let p := ∑ i, Complex.normSq (cleanOutput U a b i)
    weight S (run U (cleanInput a b) S k) =
      Real.sin ((2 * (k : ℝ) + 1) * angle p) ^ 2 := by
  intro S p
  have hx : weight Finset.univ (cleanInput a b) = 1 := (cleanInput_weight a b).trans hb
  have inj : Function.Injective (productIndex (system := d) a) := by
    intro i j h
    apply Fin.ext
    exact Nat.add_left_cancel (congrArg Fin.val h)
  have heq : weight S (applyVec U (cleanInput a b)) = p := by
    unfold S weight
    rw [Finset.sum_image inj.injOn]
    rfl
  rw [(amplified_weight U _ S hu hx k).2, heq]

end CoherentSignal
