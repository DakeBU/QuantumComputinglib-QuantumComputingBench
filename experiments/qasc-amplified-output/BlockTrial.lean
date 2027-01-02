import SignalRay
import TrialCost

namespace AmplifiedOutput
open CoherentSignal SignalWindow
open QuantumBlockEncoding ConcreteSemantics BlockEncodingClassics QASCChapter9
open scoped BigOperators Matrix.Norms.L2Operator

variable {n s d : Nat}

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
      calls M hit N ≤ 4 * (M : ℝ) := by
  intro M hit
  let L := ((r - ε) / α) ^ 2
  let x := cleanInput a b
  let S := Finset.univ.image (productIndex (system := d) a)
  have hpos : 0 < (r - ε) / α := div_pos (sub_pos.mpr hr) hα
  have hl : 0 < L := pow_pos hpos _
  have hm : budget L = M := by
    unfold budget L M
    rw [Real.sqrt_sq hpos.le, one_div, inv_div]
  have initial : L ≤ ∑ i, Complex.normSq (cleanOutput U a b i) := by
    refine le_trans ?_ (approximateConsumer A U a b α ε hα hu hb hE).2.1
    exact pow_le_pow_left₀ hpos.le (div_le_div_of_nonneg_right
      ((sub_le_sub_right hx ε).trans (le_max_right _ _)) hα.le) 2
  have inj : Function.Injective (productIndex (system := d) a) := by
    intro i j he
    apply Fin.ext
    exact Nat.add_left_cancel (congrArg Fin.val he)
  have hp : L ≤ weight S (applyVec U x) := by
    unfold S weight
    rw [Finset.sum_image inj.injOn]
    exact initial
  have hn : weight Finset.univ x = 1 := (cleanInput_weight a b).trans hb
  have hw : mean M hit = chance U x S (budget L) := by
    have e : hit = fun k => weight S (run U x S k) := funext (fun k => selected U a b k)
    rw [e, hm]
    rfl
  obtain ⟨hM, lower, upper, _⟩ := guaranteed U x S hu hn hl hp
  have pos : 0 < M := hm ▸ hM
  have lo : 1 / 4 ≤ mean M hit := hw.symm ▸ lower
  have hi : mean M hit ≤ 1 := hw.symm ▸ upper
  refine ⟨pos, lo, hi, ?_, stopped_cost pos hit lo hi N⟩
  rw [hw]
  exact repeated U x S hu hn hl hp N

end AmplifiedOutput
