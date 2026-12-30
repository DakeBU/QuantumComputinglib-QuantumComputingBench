import ChannelKraus

/-! Slicing and stacking into a system-first environment dilation. -/

namespace FiniteChannel
open Matrix QITInstrument QITMarginal
open scoped ComplexOrder Kronecker

variable {d f r : Nat}

noncomputable def stack (K : Family d f r) : Lift d f r :=
  Matrix.of fun p j => K p.2 p.1 j

noncomputable def slices (V : Lift d f r) : Family d f r :=
  fun a => Matrix.of fun i j => V (i,a) j

theorem stack_gram (K : Family d f r) :
    (stack K)ᴴ * stack K = effect (fun _ : Unit => K) () := by
  ext i j
  simp only [Matrix.mul_apply, Fintype.sum_prod_type, stack, conjTranspose_apply,
    of_apply, effect, Matrix.sum_apply]
  exact Finset.sum_comm

theorem stack_action (Φ : Process d f) (K : Family d f r) :
    Realizes Φ (stack K) ↔ Represents Φ K := by
  have h (X : Mat d) : traceRight (stack K * X * (stack K)ᴴ) =
      branch (fun _ : Unit => K) X () := by
    ext i j
    simp only [traceRight, stack, of_apply, Matrix.mul_apply, conjTranspose_apply,
      branch, Matrix.sum_apply]
  simp only [Realizes, Represents, h]

theorem marginal_gram {Φ : Process d f} {K : Family d f r} (h : Represents Φ K) :
    outputTrace Φ = ((stack K)ᴴ * stack K)ᵀ := by
  rw [outputTrace, (represents_iff Φ K).mp h]
  ext i j
  simp only [traceRight, Matrix.submatrix_apply, of_apply, Matrix.mul_apply,
    Fintype.sum_prod_type, stack, columns, conjTranspose_apply, transpose_apply, Prod.swap_prod_mk]
  exact Finset.sum_congr rfl fun _ _ => Finset.sum_congr rfl fun _ _ => mul_comm _ _

theorem tp_effect {Φ : Process d f} {K : Family d f r} (h : Represents Φ K) :
    TP Φ ↔ effect (fun _ : Unit => K) () = 1 := by
  rw [tp_iff, marginal_gram h, stack_gram]
  conv_lhs => rhs; rw [← transpose_one]
  exact transpose_injective.eq_iff

theorem normalized_kraus_iff (Φ : Process d f) (r : Nat) :
    (∃ K : Family d f r, effect (fun _ : Unit => K) () = 1 ∧ Represents Φ K) ↔
      CP Φ ∧ TP Φ ∧ (choi Φ).rank ≤ r := by
  constructor
  · rintro ⟨K, hc, h⟩
    obtain ⟨hp, hr⟩ := (kraus_iff Φ r).mp ⟨K,h⟩
    exact ⟨hp, (tp_effect h).mpr hc, hr⟩
  · rintro ⟨hp, ht, hr⟩
    obtain ⟨K,h⟩ := (kraus_iff Φ r).mpr ⟨hp,hr⟩
    exact ⟨K, (tp_effect h).mp ht, h⟩

theorem dilation_iff (Φ : Process d f) (r : Nat) :
    (∃ V : Lift d f r, Realizes Φ V) ↔ CP Φ ∧ (choi Φ).rank ≤ r := by
  rw [← kraus_iff]
  constructor
  · rintro ⟨V,h⟩
    exact ⟨slices V, (stack_action Φ _).mp h⟩
  · rintro ⟨K,h⟩
    exact ⟨stack K, (stack_action Φ K).mpr h⟩

theorem channel_iff (Φ : Process d f) (r : Nat) :
    (∃ V : Lift d f r, Vᴴ * V = 1 ∧ Realizes Φ V) ↔
      (choi Φ).PosSemidef ∧ outputTrace Φ = 1 ∧ (choi Φ).rank ≤ r := by
  rw [← cp_iff, ← tp_iff, ← normalized_kraus_iff]
  constructor
  · rintro ⟨V,hv,h⟩
    exact ⟨slices V, (stack_gram _).symm.trans hv, (stack_action Φ _).mp h⟩
  · rintro ⟨K,hc,h⟩
    exact ⟨stack K, (stack_gram K).trans hc, (stack_action Φ K).mpr h⟩

end FiniteChannel
