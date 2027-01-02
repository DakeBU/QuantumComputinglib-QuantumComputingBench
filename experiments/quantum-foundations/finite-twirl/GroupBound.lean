import OrbitSpan

namespace FiniteTwirl
open Matrix FiniteChannel
open scoped ComplexOrder

variable {G : Type} [Group G] [Fintype G] {d : Nat}

private theorem choi_formula {Φ : Process d d} (h : uniform Φ) :
    choi Φ = (d : ℂ)⁻¹ • (1 : Matrix (Fin d × Fin d) (Fin d × Fin d) ℂ) := by
  have tr (i j : Fin d) : (Matrix.single i j (1 : ℂ)).trace = (1 : Mat d) i j := by
    by_cases e : j = i
    · subst j
      simp [Matrix.trace]
    · simp [Matrix.trace, one_apply, Ne.symm e]
  unfold uniform at h
  ext ⟨a, i⟩ ⟨b, j⟩
  simp only [choi, Matrix.of_apply, h, tr, Matrix.smul_apply, smul_eq_mul, one_apply,
    Prod.mk.injEq]
  by_cases ha : a = b <;> by_cases hi : i = j <;> simp [ha, hi]

theorem uniform_kraus (hd : 0 < d) {Φ : Process d d} (h : uniform Φ) (r : Nat) :
    (∃ K : Family d d r, Represents Φ K) ↔ d ^ 2 ≤ r := by
  have nz : (d : ℂ) ≠ 0 := Nat.cast_ne_zero.mpr hd.ne'
  have cp : CP Φ := by
    rw [cp_iff, choi_formula h]
    exact PosSemidef.one.smul (by simp)
  rw [kraus_iff, choi_formula h,
    rank_smul_of_mem_nonZeroDivisors _ (mem_nonZeroDivisors_of_ne_zero (inv_ne_zero nz)),
    rank_one, Fintype.card_prod, Fintype.card_fin, pow_two, and_iff_right cp]

theorem group_bound (hd : 0 < d) (U : G →* Mat d) (hu : ∀ g, (U g)ᴴ * U g = 1)
    (h : orbitSpans U) : d ^ 2 ≤ Fintype.card G := by
  exact (uniform_kraus hd ((orbit_criterion hd U hu).mpr h) _).mp
    (average_channel U hu).2.2

end FiniteTwirl
