import MixtureLayout

namespace FiniteTwirl
open Matrix FiniteChannel
open scoped ComplexOrder Kronecker

variable {G : Type} [Group G] [Fintype G] {d : Nat}

theorem product_orbit (U : G →* Mat d) (hu : ∀ g, (U g)ᴴ * U g = 1)
    {A B : Mat d} (ha : A.PosSemidef) (ta : A.trace = 1)
    (hb : B.PosSemidef) (tb : B.trace = 1) :
    ProductMixture (pairAverage U (jointInput A B)) := by
  let e := (Fintype.equivFin G).symm
  let orbit (X : Mat d) (g : G) := U g * X * (U g)ᴴ
  have tr (X : Mat d) (g : G) : (orbit X g).trace = X.trace := by
    dsimp only [orbit]
    rw [trace_mul_cycle, hu, Matrix.one_mul]
  have pair (g : G) : tensorSquare (U g) * jointInput A B * (tensorSquare (U g))ᴴ =
      jointInput (orbit A g) (orbit B g) := by
    simp only [tensorSquare, jointInput, orbit, conjTranspose_submatrix,
      conjTranspose_kronecker, submatrix_mul_equiv, ← mul_kronecker_mul]
  refine ⟨Fintype.card G, fun _ => (Fintype.card G : ℝ)⁻¹,
    fun i => orbit A (e i), fun i => orbit B (e i), ?_, ?_, ?_, ?_⟩
  · exact fun _ => inv_nonneg.mpr (Nat.cast_nonneg _)
  · rw [Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul,
      mul_inv_cancel₀ (Nat.cast_ne_zero.mpr Fintype.card_pos.ne')]
  · intro i
    exact ⟨ha.mul_mul_conjTranspose_same _, (tr A (e i)).trans ta,
      hb.mul_mul_conjTranspose_same _, (tr B (e i)).trans tb⟩
  · simp only [pairAverage, pair, Complex.ofReal_inv, Complex.ofReal_natCast,
      ← Finset.smul_sum]
    rw [e.sum_comp (fun g => jointInput (orbit A g) (orbit B g))]

end FiniteTwirl
