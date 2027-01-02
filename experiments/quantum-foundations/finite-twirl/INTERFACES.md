# Formal statements

The matrix and Kraus conventions are given in [ChannelLayout.lean](../channels/ChannelLayout.lean).

```lean
namespace FiniteTwirl
open Matrix FiniteChannel
open scoped ComplexOrder

variable {G : Type} [Group G] [Fintype G] {d : Nat}

noncomputable def average (U : G →* Mat d) : Process d d where
  toFun X := (Fintype.card G : ℂ)⁻¹ • ∑ g, U g * X * (U g)ᴴ
  map_add' X Y := by
    simp only [Matrix.mul_add, Matrix.add_mul, Finset.sum_add_distrib, smul_add]
  map_smul' c X := by
    simp only [Matrix.mul_smul, Matrix.smul_mul, ← Finset.smul_sum, RingHom.id_apply]
    exact smul_comm _ _ _

def orbitSpans (U : G →* Mat d) : Prop :=
  ∀ v : Fin d → ℂ, v ≠ 0 → Submodule.span ℂ (Set.range fun g => U g *ᵥ v) = ⊤

def uniform (Φ : Process d d) : Prop :=
  ∀ X, Φ X = (X.trace / (d : ℂ)) • (1 : Mat d)

theorem average_channel (U : G →* Mat d) (hu : ∀ g, (U g)ᴴ * U g = 1) :
    CP (average U) ∧ TP (average U) ∧
      ∃ K : Family d d (Fintype.card G), Represents (average U) K

theorem average_projection (U : G →* Mat d) (hu : ∀ g, (U g)ᴴ * U g = 1) (X : Mat d) :
    average U (average U X) = average U X ∧
      (average U X = X ↔ ∀ g, U g * X = X * U g)

theorem orbit_criterion (hd : 0 < d) (U : G →* Mat d) (hu : ∀ g, (U g)ᴴ * U g = 1) :
    uniform (average U) ↔ orbitSpans U

theorem uniform_kraus (hd : 0 < d) {Φ : Process d d} (h : uniform Φ) (r : Nat) :
    (∃ K : Family d d r, Represents Φ K) ↔ d ^ 2 ≤ r

theorem group_bound (hd : 0 < d) (U : G →* Mat d) (hu : ∀ g, (U g)ᴴ * U g = 1)
    (h : orbitSpans U) : d ^ 2 ≤ Fintype.card G

end FiniteTwirl
```
