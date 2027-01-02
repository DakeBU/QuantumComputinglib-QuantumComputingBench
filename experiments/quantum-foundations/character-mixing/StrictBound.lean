import CharacterTest
import GroupBound

namespace FiniteTwirl
open Matrix FiniteChannel
open scoped ComplexOrder

variable {G : Type} [Group G] [Fintype G] {d : Nat}

/-- If the identity exhausts the character mass, every other trace is zero. -/
private theorem vanishing_traces (U : G →* Mat d) (h : characterMass U = (d : ℝ) ^ 2)
    (g : G) (hg : g ≠ 1) : (U g).trace = 0 := by
  classical
  let w : G → ℝ := fun x => ‖(U x).trace‖ ^ 2
  have e : w 1 = (d : ℝ) ^ 2 := by simp [w]
  have zero : ∑ x ∈ Finset.univ.erase (1 : G), w x = 0 := by
    apply add_right_cancel (b := w 1)
    rw [Finset.sum_erase_add _ _ (Finset.mem_univ _), zero_add, e]
    exact h
  have vanish := (Finset.sum_eq_zero_iff_of_nonneg
    (fun x _ => sq_nonneg ‖(U x).trace‖)).mp zero g (Finset.mem_erase.mpr ⟨hg, Finset.mem_univ _⟩)
  simpa using vanish

/-- The sum of the representation matrices is invariant under both translations. -/
private theorem sum_fixed (U : G →* Mat d) (g : G) :
    U g * (∑ x, U x) = ∑ x, U x ∧ (∑ x, U x) * U g = ∑ x, U x := by
  simp only [Matrix.mul_sum, Matrix.sum_mul, ← map_mul]
  exact ⟨Equiv.sum_comp (Equiv.mulLeft g) U, Equiv.sum_comp (Equiv.mulRight g) U⟩

theorem strict_group_bound (hd : 1 < d) (U : G →* Mat d) (hu : ∀ g, (U g)ᴴ * U g = 1)
    (hs : orbitSpans U) : d ^ 2 < Fintype.card G := by
  have pos : 0 < d := lt_trans Nat.zero_lt_one hd
  refine lt_of_le_of_ne (group_bound pos U hu hs) ?_
  intro eq
  have mass := (character_criterion pos U hu).mp hs
  rw [← eq, Nat.cast_pow] at mass
  have vanish := vanishing_traces U mass
  let A := ∑ x, U x
  have tr : A.trace = (d : ℂ) := by
    unfold A
    rw [trace_sum, Finset.sum_eq_single (1 : G)]
    · simp
    · exact fun g _ hg => vanish g hg
    · simp
  have comm (g : G) : U g * A = A * U g :=
    (sum_fixed U g).1.trans (sum_fixed U g).2.symm
  have fixed := ((average_projection U hu A).2.mpr comm).symm
  have nz : (d : ℂ) ≠ 0 := Nat.cast_ne_zero.mpr pos.ne'
  have one : A = 1 := by
    calc
      A = average U A := fixed
      _ = 1 := by rw [(orbit_criterion pos U hu).mpr hs, tr, div_self nz, one_smul]
  have : Nontrivial G := Fintype.one_lt_card_iff_nontrivial.mp
    (by rw [← eq]; exact one_lt_pow₀ hd (by decide))
  obtain ⟨g, hg⟩ := exists_ne (1 : G)
  have trivial : U g * A = A := (sum_fixed U g).1
  rw [one, Matrix.mul_one] at trivial
  have z := vanish g hg
  rw [trivial, trace_one, Fintype.card_fin] at z
  exact nz z

end FiniteTwirl
