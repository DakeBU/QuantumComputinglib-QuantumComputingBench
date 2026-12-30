import ChannelLift

/-! The input-size positivity test, existential witnesses and minimal witnesses. -/

namespace FiniteChannel
open Matrix QITInstrument QITMarginal
open scoped ComplexOrder Kronecker

variable {d f r : Nat}

theorem input_test (Φ : Process d f) :
    CP Φ ↔ ∀ X : Matrix (Fin d × Fin d) (Fin d × Fin d) ℂ,
      X.PosSemidef → (amplify Φ X).PosSemidef := by
  refine ⟨fun h => h (Fin d), fun h => (cp_iff Φ).mpr ?_⟩
  rw [← omega_test]
  exact h _ (posSemidef_vecMulVec_self_star _)

theorem cp_forms (Φ : Process d f) :
    let n := (choi Φ).rank
    (CP Φ ↔ ∃ r, ∃ K : Family d f r, Represents Φ K) ∧
    (CP Φ ↔ ∃ K : Family d f n, Represents Φ K) ∧
    (CP Φ ↔ ∃ r, ∃ V : Lift d f r, Realizes Φ V) ∧
    (CP Φ ↔ ∃ V : Lift d f n, Realizes Φ V) := by
  intro n
  have k : CP Φ ↔ ∃ K : Family d f n, Represents Φ K := by
    rw [kraus_iff]
    exact ⟨fun h => ⟨h,le_rfl⟩, And.left⟩
  have v : CP Φ ↔ ∃ V : Lift d f n, Realizes Φ V := by
    rw [dilation_iff]
    exact ⟨fun h => ⟨h,le_rfl⟩, And.left⟩
  refine ⟨⟨fun h => ⟨n,k.mp h⟩, ?_⟩, k, ⟨fun h => ⟨n,v.mp h⟩, ?_⟩, v⟩
  · rintro ⟨r,h⟩
    exact ((kraus_iff Φ r).mp h).1
  · rintro ⟨r,h⟩
    exact ((dilation_iff Φ r).mp h).1

theorem channel_forms (Φ : Process d f) :
    let n := (choi Φ).rank
    let N := fun r => ∃ K : Family d f r, effect (fun _ : Unit => K) () = 1 ∧ Represents Φ K
    let S := fun r => ∃ V : Lift d f r, Vᴴ * V = 1 ∧ Realizes Φ V
    (CP Φ ∧ TP Φ ↔ (choi Φ).PosSemidef ∧ outputTrace Φ = 1) ∧
    (CP Φ ∧ TP Φ ↔ ∃ r, N r) ∧ (CP Φ ∧ TP Φ ↔ N n) ∧
    (CP Φ ∧ TP Φ ↔ ∃ r, S r) ∧ (CP Φ ∧ TP Φ ↔ S n) := by
  intro n N S
  have hn (r) : N r ↔ CP Φ ∧ TP Φ ∧ n ≤ r := normalized_kraus_iff Φ r
  have hs (r) : S r ↔ CP Φ ∧ TP Φ ∧ n ≤ r := by
    rw [cp_iff, tp_iff]
    exact channel_iff Φ r
  have both (T : Nat → Prop) (h : ∀ r, T r ↔ CP Φ ∧ TP Φ ∧ n ≤ r) :
      (CP Φ ∧ TP Φ ↔ ∃ r, T r) ∧ (CP Φ ∧ TP Φ ↔ T n) := by
    have u : CP Φ ∧ TP Φ ↔ T n := by rw [h, and_iff_left le_rfl]
    refine ⟨⟨fun x => ⟨n,u.mp x⟩, ?_⟩,u⟩
    rintro ⟨r,hr⟩
    obtain ⟨hp,ht,_⟩ := (h r).mp hr
    exact ⟨hp,ht⟩
  exact ⟨and_congr (cp_iff Φ) (tp_iff Φ), (both N hn).1, (both N hn).2, both S hs⟩

end FiniteChannel
