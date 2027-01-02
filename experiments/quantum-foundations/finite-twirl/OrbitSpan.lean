import AverageChannel
import Mathlib.LinearAlgebra.Eigenspace.Triangularizable
import Mathlib.Analysis.Complex.Polynomial.Basic

namespace FiniteTwirl
open Matrix FiniteChannel
open scoped ComplexOrder

variable {G : Type} [Group G] [Fintype G] {d : Nat}

omit [Fintype G] in
/-- A commuting operator agrees with a scalar on an orbit that spans. -/
private theorem scalar (hd : 0 < d) {U : G →* Mat d} (span : orbitSpans U)
    (A : Mat d) (h : ∀ g, U g * A = A * U g) : ∃ c : ℂ, A = c • (1 : Mat d) := by
  let : Nonempty (Fin d) := ⟨⟨0, hd⟩⟩
  obtain ⟨c, hc⟩ := Module.End.exists_eigenvalue A.mulVecLin
  obtain ⟨v, hv⟩ := hc.exists_hasEigenvector
  have ev : A *ᵥ v = c • v := hv.apply_eq_smul
  let W := Module.End.eigenspace A.mulVecLin c
  have sub : Submodule.span ℂ (Set.range fun g => U g *ᵥ v) ≤ W := by
    apply Submodule.span_le.mpr
    rintro _ ⟨g, rfl⟩
    apply Module.End.mem_eigenspace_iff.mpr
    rw [mulVecLin_apply, mulVec_mulVec, ← h, ← mulVec_mulVec, ev, mulVec_smul]
  rw [span v hv.2] at sub
  refine ⟨c, Matrix.mulVec_injective ?_⟩
  funext w
  have hw := Module.End.mem_eigenspace_iff.mp (show w ∈ W from sub (Submodule.mem_top))
  rw [smul_mulVec, one_mulVec]
  exact hw

/-- The output of a twirled rank-one operator maps into the orbit span. -/
private theorem in_orbit (U : G →* Mat d) (v w : Fin d → ℂ) :
    average U (vecMulVec v (star v)) *ᵥ w ∈
      Submodule.span ℂ (Set.range fun g => U g *ᵥ v) := by
  let S := Submodule.span ℂ (Set.range fun g => U g *ᵥ v)
  simp only [average, LinearMap.coe_mk, AddHom.coe_mk, smul_mulVec, sum_mulVec]
  apply S.smul_mem
  apply S.sum_mem
  intro g _
  have hg : U g *ᵥ v ∈ S := Submodule.subset_span (Set.mem_range_self g)
  rw [← mulVec_mulVec, ← mulVec_mulVec, vecMulVec_mulVec, mulVec_smul]
  have flip (c : ℂ) (x : Fin d → ℂ) : MulOpposite.op c • x = c • x := by
    funext i
    exact mul_comm (x i) c
  rw [flip]
  exact S.smul_mem _ hg

theorem orbit_criterion (hd : 0 < d) (U : G →* Mat d) (hu : ∀ g, (U g)ᴴ * U g = 1) :
    uniform (average U) ↔ orbitSpans U := by
  have nz : (d : ℂ) ≠ 0 := Nat.cast_ne_zero.mpr hd.ne'
  constructor
  · intro h v hv
    apply top_unique
    intro w _
    have hw := in_orbit U v w
    rw [h, smul_mulVec, one_mulVec, trace_vecMulVec, dotProduct_comm] at hw
    exact (Submodule.smul_mem_iff _ (div_ne_zero
      (mt dotProduct_star_self_eq_zero.mp hv) nz)).mp hw
  · intro span X
    obtain ⟨c, hc⟩ := scalar hd span _ (in_commutant U hu X)
    have ht := (average_channel U hu).2.1 X
    rw [hc, trace_smul, trace_one, Fintype.card_fin, smul_eq_mul] at ht
    rw [hc, ← ht, mul_div_cancel_right₀ _ nz]

end FiniteTwirl
