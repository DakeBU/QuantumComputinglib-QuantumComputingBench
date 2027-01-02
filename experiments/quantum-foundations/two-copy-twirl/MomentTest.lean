import AverageDimension
import PairAction
import SwapPair

namespace FiniteTwirl
open Matrix FiniteChannel
open scoped ComplexOrder

variable {G : Type} [Group G] [Fintype G] {d : Nat}

/-- The range test is expressed in the physical two-register indexing. -/
private theorem fixed_range (U : G →* Mat d) (V : G →* Mat (d * d))
    (hv : ∀ g, V g = tensorSquare (U g)) (hu : ∀ g, (V g)ᴴ * V g = 1)
    (X : Mat (d * d)) :
    X ∈ LinearMap.range (average V) ↔
      ∀ g, tensorSquare (U g) * X = X * tensorSquare (U g) := by
  simp only [← hv, ← (average_projection V hu X).2]
  constructor
  · rintro ⟨Y, rfl⟩
    exact (average_projection V hu Y).1
  · intro h
    exact ⟨X, h⟩

theorem fourth_moment_test (hd : 1 < d) (U : G →* Mat d) (hu : ∀ g, (U g)ᴴ * U g = 1) :
    2 ≤ fourthMoment U ∧
    (fourthMoment U = 2 ↔
      ∀ X : Mat (d * d), (∀ g, tensorSquare (U g) * X = X * tensorSquare (U g)) ↔
        X ∈ pairSpan d) ∧
    (fourthMoment U ≠ 2 → 3 ≤ fourthMoment U) := by
  obtain ⟨V, hv, unitary, mass⟩ := pair_representation U hu
  let W := LinearMap.range (average V)
  have member := fixed_range U V hv unitary
  have below : pairSpan d ≤ W := by
    refine Submodule.span_le.mpr ?_
    rintro X (rfl | hx)
    · exact (member 1).mpr fun g => by rw [Matrix.mul_one, Matrix.one_mul]
    · have eq : X = exchange d := hx
      rw [eq]
      exact (member _).mpr fun g => exchange_commutes (U g)
  have dim := pair_dimension hd
  have lb : 2 ≤ Module.finrank ℂ W := dim ▸ Submodule.finrank_mono below
  have value : fourthMoment U = (Module.finrank ℂ W : ℝ) :=
    mass.symm.trans (dimension_average V unitary)
  rw [value]
  refine ⟨by exact_mod_cast lb, ⟨?_, ?_⟩, ?_⟩
  · intro two X
    have eq : Module.finrank ℂ W = 2 := by exact_mod_cast two
    have same : pairSpan d = W := Submodule.eq_of_le_of_finrank_eq below (dim.trans eq.symm)
    rw [same]
    exact (member X).symm
  · intro h
    have same : W = pairSpan d := Submodule.ext fun X => (member X).trans (h X)
    rw [same, dim]
    norm_num
  · intro ne
    have neq : Module.finrank ℂ W ≠ 2 := by exact_mod_cast ne
    have h : 3 ≤ Module.finrank ℂ W := by omega
    exact_mod_cast h

end FiniteTwirl
