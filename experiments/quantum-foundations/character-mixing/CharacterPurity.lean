import CharacterLayout

namespace FiniteTwirl
open Matrix FiniteChannel
open scoped ComplexOrder

variable {G : Type} [Group G] [Fintype G] {d : Nat}

/-- Reshuffling the channel entries leaves the sum of squared moduli unchanged. -/
private theorem choi_squares (Φ : Process d d) :
    ((choi Φ)ᴴ * choi Φ).trace =
      ∑ j, ∑ i, ((Φ (Matrix.single i j 1))ᴴ * Φ (Matrix.single i j 1)).trace := by
  simp only [Matrix.trace, diag_apply, Fintype.sum_prod_type, Matrix.mul_apply,
    conjTranspose_apply, choi, Matrix.of_apply]
  rw [Finset.sum_comm]
  refine Finset.sum_congr rfl fun j _ => ?_
  conv_lhs =>
    enter [2, b]
    rw [Finset.sum_comm]
  rw [Finset.sum_comm]

/-- Every conjugate has the same pairing with the invariant output. -/
private theorem average_pairing (U : G →* Mat d) (hu : ∀ g, (U g)ᴴ * U g = 1)
    (X : Mat d) :
    ((average U X)ᴴ * average U X).trace = (Xᴴ * average U X).trace := by
  have pair (g : G) : ((U g * X * (U g)ᴴ)ᴴ * average U X).trace =
      (Xᴴ * average U X).trace := by
    simp only [conjTranspose_mul, conjTranspose_conjTranspose, Matrix.mul_assoc]
    rw [trace_mul_comm, Matrix.mul_assoc, Matrix.mul_assoc, ← in_commutant U hu X g,
      ← Matrix.mul_assoc (U g)ᴴ, hu, Matrix.one_mul]
  change (((Fintype.card G : ℂ)⁻¹ • ∑ g, U g * X * (U g)ᴴ)ᴴ *
    average U X).trace = _
  simp only [conjTranspose_smul, star_inv₀, star_natCast, conjTranspose_sum,
    Matrix.smul_mul, Matrix.sum_mul, trace_smul, trace_sum, pair, Finset.sum_const,
    Finset.card_univ]
  rw [← Nat.cast_smul_eq_nsmul ℂ, smul_smul, inv_mul_cancel₀
    (Nat.cast_ne_zero.mpr Fintype.card_pos.ne'), one_smul]

private theorem unit_diagonal (A : Mat d) (i j : Fin d) :
    (A * Matrix.single i j (1 : ℂ) * Aᴴ) i j = A i i * star (A j j) := by
  rw [Matrix.mul_apply, Finset.sum_eq_single j]
  · rw [Matrix.mul_single_apply_same, mul_one, conjTranspose_apply]
  · intro x _ hx
    rw [Matrix.mul_single_apply_of_ne _ _ _ _ _ hx, zero_mul]
  · simp

theorem average_purity (U : G →* Mat d) (hu : ∀ g, (U g)ᴴ * U g = 1) :
    ((choi (average U))ᴴ * choi (average U)).trace =
      (characterMass U : ℂ) / (Fintype.card G : ℂ) := by
  rw [choi_squares]
  simp only [average_pairing U hu, conjTranspose_single, star_one, trace_single_mul,
    one_smul]
  simp only [average, LinearMap.coe_mk, AddHom.coe_mk, Matrix.smul_apply,
    Matrix.sum_apply, unit_diagonal, ← Finset.mul_sum, smul_eq_mul, div_eq_inv_mul]
  congr 1
  conv_lhs =>
    enter [2, j]
    rw [Finset.sum_comm]
  rw [Finset.sum_comm, characterMass, Complex.ofReal_sum]
  refine Finset.sum_congr rfl fun g _ => ?_
  rw [← Complex.normSq_eq_norm_sq, ← Complex.mul_conj, Matrix.trace, map_sum,
    Finset.mul_sum]
  simp only [diag_apply, Finset.sum_mul]
  rfl

end FiniteTwirl
