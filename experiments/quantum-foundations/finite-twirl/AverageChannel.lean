import TwirlLayout

namespace FiniteTwirl
open Matrix FiniteChannel
open scoped ComplexOrder

variable {G : Type} [Group G] [Fintype G] {d : Nat}

private theorem normalized_sum (X : Mat d) :
    (Fintype.card G : ℂ)⁻¹ • (∑ _ : G, X) = X := by
  have n : (Fintype.card G : ℂ) ≠ 0 := Nat.cast_ne_zero.mpr Fintype.card_pos.ne'
  rw [Finset.sum_const, Finset.card_univ, ← Nat.cast_smul_eq_nsmul ℂ,
    smul_smul, inv_mul_cancel₀ n, one_smul]

theorem average_channel (U : G →* Mat d) (hu : ∀ g, (U g)ᴴ * U g = 1) :
    CP (average U) ∧ TP (average U) ∧
      ∃ K : Family d d (Fintype.card G), Represents (average U) K := by
  let c : ℂ := ((Real.sqrt (Fintype.card G))⁻¹ : ℝ)
  have norm : star c * c = (Fintype.card G : ℂ)⁻¹ := by
    dsimp [c]
    rw [Complex.conj_ofReal, ← Complex.ofReal_mul, ← sq, inv_pow,
      Real.sq_sqrt (Nat.cast_nonneg _), Complex.ofReal_inv, Complex.ofReal_natCast]
  let K : Family d d (Fintype.card G) := fun j => c • U ((Fintype.equivFin G).symm j)
  have rep : Represents (average U) K := by
    intro X
    change (Fintype.card G : ℂ)⁻¹ • (∑ g, U g * X * (U g)ᴴ) = _
    simp only [QITInstrument.branch, K, conjTranspose_smul, Matrix.smul_mul,
      Matrix.mul_smul, smul_smul, norm, ← Finset.smul_sum]
    rw [(Fintype.equivFin G).symm.sum_comp (fun g => U g * X * (U g)ᴴ)]
  refine ⟨represents_cp rep, ?_, K, rep⟩
  intro X
  change ((Fintype.card G : ℂ)⁻¹ • (∑ g, U g * X * (U g)ᴴ)).trace = X.trace
  simp only [trace_smul, trace_sum, trace_mul_cycle (U _) X, hu, Matrix.one_mul,
    Finset.sum_const, Finset.card_univ]
  rw [← Nat.cast_smul_eq_nsmul ℂ, smul_smul, inv_mul_cancel₀
    (Nat.cast_ne_zero.mpr Fintype.card_pos.ne'), one_smul]

theorem in_commutant (U : G →* Mat d) (hu : ∀ g, (U g)ᴴ * U g = 1)
    (X : Mat d) (h : G) : U h * average U X = average U X * U h := by
  have fixed : U h * average U X * (U h)ᴴ = average U X := by
    simp only [average, LinearMap.coe_mk, AddHom.coe_mk, Matrix.mul_smul,
      Matrix.smul_mul, Matrix.mul_sum, Matrix.sum_mul]
    congr 1
    refine Fintype.sum_equiv (Equiv.mulLeft h) _ _ ?_
    intro g
    simp only [Equiv.coe_mulLeft, map_mul, conjTranspose_mul, Matrix.mul_assoc]
  have eq := congrArg (fun A : Mat d => A * U h) fixed
  simpa only [Matrix.mul_assoc, hu, Matrix.mul_one] using eq

theorem average_projection (U : G →* Mat d) (hu : ∀ g, (U g)ᴴ * U g = 1) (X : Mat d) :
    average U (average U X) = average U X ∧
      (average U X = X ↔ ∀ g, U g * X = X * U g) := by
  have fix (Y : Mat d) (h : ∀ g, U g * Y = Y * U g) : average U Y = Y := by
    have inv (g : G) : U g * (U g)ᴴ = 1 := mul_eq_one_comm.mp (hu g)
    change (Fintype.card G : ℂ)⁻¹ • (∑ g, U g * Y * (U g)ᴴ) = Y
    simp only [h, Matrix.mul_assoc, inv, Matrix.mul_one]
    exact normalized_sum Y
  refine ⟨fix _ (in_commutant U hu X), ⟨?_, fix X⟩⟩
  intro hx g
  simpa only [hx] using in_commutant U hu X g

end FiniteTwirl
