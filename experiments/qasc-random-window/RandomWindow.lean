import WindowSums
import WindowMean
import WindowBound

namespace SignalWindow
open CoherentSignal
open QuantumBlockEncoding ConcreteSemantics BlockEncodingClassics QASCChapter9
open scoped BigOperators Real

variable {n s d : Nat}

theorem guaranteed (U : FiniteMatrix n n ℂ) (x : StateVector n ℂ)
    (S : Finset (Fin n)) (hu : U ∈ _root_.Matrix.unitaryGroup (Fin n) ℂ)
    (hx : weight Finset.univ x = 1)
    {L : ℝ} (hl : 0 < L) (hp : L ≤ weight S (applyVec U x)) :
    let M := budget L
    0 < M ∧ 1 / 4 ≤ chance U x S M ∧ chance U x S M ≤ 1 ∧
      (M : ℝ) < 1 / Real.sqrt L + 1 := by
  intro M
  have hs := Real.sqrt_pos.mpr hl
  have hm : 0 < M := Nat.ceil_pos.mpr (by positivity : 0 < 1 / Real.sqrt L)
  have upper : (M : ℝ) < 1 / Real.sqrt L + 1 := Nat.ceil_lt_add_one (by positivity)
  refine ⟨hm, ?_, average_cap U x S hu hx hm, upper⟩
  rcases (bounds _ S (total U x hu hx)).2.eq_or_lt with h | h
  · rw [certain U x S hu hx hm h]
    norm_num
  obtain ⟨pos, side⟩ := side_bound hl hp h
  have obs := window_identity U x S hu hx hm
  let θ := angle (weight S (applyVec U x))
  have scale : 0 < 4 * (M : ℝ) * Real.sin (2 * θ) := by
    have : 0 < Real.sin (2 * θ) := pos
    positivity
  apply le_of_mul_le_mul_left _ scale
  dsimp [M, θ] at obs ⊢
  linarith only [obs, side]

theorem repeated (U : FiniteMatrix n n ℂ) (x : StateVector n ℂ)
    (S : Finset (Fin n)) (hu : U ∈ _root_.Matrix.unitaryGroup (Fin n) ℂ)
    (hx : weight Finset.univ x = 1)
    {L : ℝ} (hl : 0 < L) (hp : L ≤ weight S (applyVec U x)) (t : ℕ) :
    (1 - chance U x S (budget L)) ^ t ≤ (3 / 4 : ℝ) ^ t := by
  obtain ⟨_, lower, upper, _⟩ := guaranteed U x S hu hx hl hp
  exact pow_le_pow_left₀ (sub_nonneg.mpr upper) (by linarith only [lower]) t

theorem clean_guarantee (U : FiniteMatrix (s * d) (s * d) ℂ)
    (a : Fin s) (b : StateVector d ℂ)
    (hu : U ∈ _root_.Matrix.unitaryGroup (Fin (s * d)) ℂ)
    (hb : (∑ i, Complex.normSq (b i)) = 1)
    {L : ℝ} (hl : 0 < L) (hp : L ≤ ∑ i, Complex.normSq (cleanOutput U a b i)) :
    let S := Finset.univ.image (productIndex (system := d) a)
    1 / 4 ≤ chance U (cleanInput a b) S (budget L) := by
  intro S
  have hx : weight Finset.univ (cleanInput a b) = 1 := (cleanInput_weight a b).trans hb
  have inj : Function.Injective (productIndex (system := d) a) := by
    intro i j h
    apply Fin.ext
    exact Nat.add_left_cancel (congrArg Fin.val h)
  have lower : L ≤ weight S (applyVec U (cleanInput a b)) := by
    unfold S weight
    rw [Finset.sum_image inj.injOn]
    exact hp
  exact (guaranteed U (cleanInput a b) S hu hx hl lower).2.1

end SignalWindow
