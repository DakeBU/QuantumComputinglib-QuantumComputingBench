import ChannelLift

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

end FiniteTwirl
