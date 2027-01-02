import OutputLayout

namespace AmplifiedOutput
open CoherentSignal SignalWindow
open QuantumBlockEncoding ConcreteSemantics BlockEncodingClassics QASCChapter9
open scoped BigOperators Matrix.Norms.L2Operator

variable {n s d : Nat}

theorem selected (U : FiniteMatrix (s * d) (s * d) ℂ)
    (a : Fin s) (b : StateVector d ℂ) (k : ℕ) :
    let S := Finset.univ.image (productIndex (system := d) a)
    (∑ i, Complex.normSq (branch U a b k i)) = weight S (run U (cleanInput a b) S k) := by
  intro S
  have inj : Function.Injective (productIndex (system := d) a) := by
    intro i j h
    apply Fin.ext
    exact Nat.add_left_cancel (congrArg Fin.val h)
  unfold S weight
  rw [Finset.sum_image inj.injOn]
  rfl

theorem success_ray (U : FiniteMatrix (s * d) (s * d) ℂ) (a : Fin s) (b : StateVector d ℂ)
    (hu : U ∈ _root_.Matrix.unitaryGroup (Fin (s * d)) ℂ)
    (hb : (∑ i, Complex.normSq (b i)) = 1) (k : ℕ)
    (hk : branch U a b k ≠ 0) :
    ∃ c : ℝ, c ≠ 0 ∧ branch U a b k = (c : ℂ) • cleanOutput U a b := by
  let x := cleanInput a b
  let S := Finset.univ.image (productIndex (system := d) a)
  have hx : weight Finset.univ x = 1 := (cleanInput_weight a b).trans hb
  let c := (coeff (weight S (applyVec U x)) k).1
  have eq : branch U a b k = (c : ℂ) • cleanOutput U a b := by
    funext i
    have hi : productIndex a i ∈ S := Finset.mem_image.mpr ⟨i, Finset.mem_univ i, rfl⟩
    change run U x S k (productIndex a i) = (c : ℂ) * applyVec U x (productIndex a i)
    rw [trajectory U x S hu hx, scaled, if_pos hi]
  refine ⟨c, ?_, eq⟩
  intro hc
  apply hk
  rw [eq, hc, Complex.ofReal_zero, zero_smul]

end AmplifiedOutput
