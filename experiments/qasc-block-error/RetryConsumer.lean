import ApproximateConsumer
import FreshRetries
import RetryRecycle

/-! Retry costs for the physical block, with the same global error norm. -/

open scoped Matrix.Norms.L2Operator

namespace QuantumBlockEncoding.QASCChapter9

open ConcreteSemantics BlockEncodingClassics

theorem retryConsumer {s d : Nat} (A : FiniteMatrix d d ℂ)
    (U : FiniteMatrix (s*d) (s*d) ℂ) (a : Fin s) (b : StateVector d ℂ)
    (α ε : ℝ) (hα : 0 < α)
    (hu : U ∈ _root_.Matrix.unitaryGroup (Fin (s*d)) ℂ)
    (hb : (∑ i, Complex.normSq (b i)) = 1)
    (hE : ‖A - (α : ℂ) • _root_.Matrix.of (signalSystemBlockProjection s d d U a)‖ ≤ ε)
    (hm : ε < ‖WithLp.toLp 2 (applyVec A b)‖) :
    let r := ‖WithLp.toLp 2 (applyVec A b)‖
    let p := ∑ i, Complex.normSq (cleanOutput U a b i)
    let S := (Finset.univ.image (productIndex (system := d) a))ᶜ
    let w := fun i => Complex.normSq (applyVec U (cleanInput a b) i)
    0 < p ∧
    (∀ k, 0 ≤ Fresh.first S w p k) ∧
    HasSum (Fresh.first S w p) 1 ∧
    HasSum (fun k : ℕ => ((k : ℝ) + 1) * Fresh.first S w p k) (1 / p) ∧
    1 / p ≤ α ^ 2 / (r - ε) ^ 2 ∧
    ∀ N, Fresh.survival S w N = (1 - p) ^ N ∧
      Fresh.survival S w N ≤ (1 - ((r - ε) / α) ^ 2) ^ N ∧
      Fresh.capped S w p N = (1 - (1 - p) ^ N) / p := by
  intro r p S w
  have h : p + ∑ i ∈ S, w i = 1 :=
    (cleanOutput_weight_add_rejected U a b hu).trans hb
  have hr : 0 < r - ε := sub_pos.mpr hm
  have hlo : ((r - ε) / α) ^ 2 ≤ p := by
    have hl : (max 0 (r - ε) / α) ^ 2 ≤ p :=
      (approximateConsumer A U a b α ε hα hu hb hE).2.1
    rwa [max_eq_right hr.le] at hl
  have hp0 := pow_pos (div_pos hr hα) 2
  have hp := hp0.trans_le hlo
  have hp1 := cleanOutput_probability_le_one U a b hu hb
  obtain ⟨hn, hs, hmom⟩ := Fresh.stopping_law S w h hp hp1
  refine ⟨hp, hn, hs, hmom, ?_, fun N => ⟨Fresh.tail S w h N, ?_,
    Fresh.capped_cost S w h hp N⟩⟩
  · simpa only [one_div, inv_pow, inv_div, div_pow] using one_div_le_one_div_of_le hp0 hlo
  · rw [Fresh.tail S w h]
    exact pow_le_pow_left₀ (sub_nonneg.mpr hp1) (sub_le_sub_left hlo 1) N

-- The two histories with distinct rejection coordinates together contribute 8/81.
example :
    let w : Fin 3 → ℝ := ![1/9, 4/9, 0]
    Fresh.survival Finset.univ w 2 = 25/81 ∧
    ∑ i, w i ^ 2 = 17/81 := by
  intro w
  have h : 4/9 + ∑ i, w i = (1 : ℝ) := by norm_num [w, Fin.sum_univ_succ]
  rw [Fresh.tail _ _ h]
  norm_num [w, Fin.sum_univ_succ]

-- Certain success still consumes the first attempt if there is budget.
example (w : Fin 1 → ℝ) (k : ℕ) :
    Fresh.first ∅ w 1 0 = 1 ∧ Fresh.capped ∅ w 1 0 = 0 ∧
    Fresh.capped ∅ w 1 (k+1) = 1 := by
  have h : 1 + ∑ i ∈ (∅ : Finset (Fin 1)), w i = 1 := by simp
  simp [Fresh.first, Fresh.tail _ _ h, Fresh.capped_cost _ _ h zero_lt_one]

#print axioms Fresh.impossible
#print axioms Fresh.capped_sum
#print axioms retryConsumer
#print axioms recycleContrast

end QuantumBlockEncoding.QASCChapter9
