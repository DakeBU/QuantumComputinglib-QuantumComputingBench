import WernerPositive

namespace FiniteTwirl
open Matrix FiniteChannel
open scoped ComplexOrder

variable {G : Type} [Group G] [Fintype G] {d : Nat}

theorem invariant_states (hd : 1 < d) (U : G →* Mat d) (hu : ∀ g, (U g)ᴴ * U g = 1)
    (hm : fourthMoment U = 2) (X : Mat (d * d)) :
    X.PosSemidef ∧ X.trace = 1 ∧
        (∀ g, tensorSquare (U g) * X = X * tensorSquare (U g)) ↔
      ∃! r : ℝ, r ∈ Set.Icc (-1 : ℝ) 1 ∧ X = werner d 1 (r : ℂ) := by
  have fixed := (fourth_moment_test hd U hu).2.1.mp hm X
  rw [fixed]
  constructor
  · rintro ⟨hp, ht, h⟩
    obtain ⟨s, hs, value⟩ := swap_expectation hp ht
    refine ⟨s, ⟨hs, ?_⟩, ?_⟩
    · simpa only [ht, value] using (reconstruct hd X).mp h
    · rintro r ⟨_, hr⟩
      apply Complex.ofReal_injective
      rw [← value, hr, (werner_readout hd 1 r).2]
  · rintro ⟨s, ⟨hs, rfl⟩, _⟩
    obtain ⟨ht, value⟩ := werner_readout hd 1 s
    refine ⟨(werner_positive hd _).mpr ⟨s, hs, rfl⟩, ht, (reconstruct hd _).mpr ?_⟩
    rw [ht, value]

end FiniteTwirl
