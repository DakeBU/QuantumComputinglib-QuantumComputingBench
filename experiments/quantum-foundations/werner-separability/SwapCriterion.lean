import SwapWitness
import ProductOrbit
import Overlap

namespace FiniteTwirl
open Matrix FiniteChannel
open scoped ComplexOrder Kronecker

variable {G : Type} [Group G] [Fintype G] {d : Nat}

theorem werner_separable_iff (hd : 1 < d) (U : G →* Mat d) (hu : ∀ g, (U g)ᴴ * U g = 1)
    (hm : fourthMoment U = 2) {s : ℝ} (hs : s ∈ Set.Icc (-1 : ℝ) 1) :
    ProductMixture (werner d 1 (s : ℂ)) ↔ 0 ≤ s := by
  constructor
  · intro h
    have nonneg := mixture_witness h
    rw [(werner_readout hd 1 (s : ℂ)).2, Complex.ofReal_re] at nonneg
    exact nonneg
  · intro h
    obtain ⟨A, B, ha, ta, hb, tb, overlap⟩ := realize_overlap hd ⟨h, hs.2⟩
    have sep := product_orbit U hu ha ta hb tb
    rw [product_average hd U hu hm, ta, tb, one_mul, overlap] at sep
    exact sep

theorem invariant_separable_iff (hd : 1 < d) (U : G →* Mat d) (hu : ∀ g, (U g)ᴴ * U g = 1)
    (hm : fourthMoment U = 2) {X : Mat (d * d)} (hp : X.PosSemidef) (ht : X.trace = 1)
    (hinv : ∀ g, tensorSquare (U g) * X = X * tensorSquare (U g)) :
    ProductMixture X ↔ 0 ≤ (exchange d * X).trace.re := by
  obtain ⟨s, ⟨hs, value⟩, _⟩ := (invariant_states hd U hu hm X).mp ⟨hp, ht, hinv⟩
  rw [value, (werner_readout hd 1 (s : ℂ)).2, Complex.ofReal_re]
  exact werner_separable_iff hd U hu hm hs

end FiniteTwirl
