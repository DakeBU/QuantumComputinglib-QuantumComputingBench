import TestChannelLayout

/-! Factor the entire amplified output, retaining both Kraus and input column indices. -/

namespace ChannelTesting
open Matrix FiniteChannel QITMarginal StateTesting
open scoped ComplexOrder Kronecker

variable {d f r m n : Nat}

private theorem readout_state {Φ : Process d f} (hp : CP Φ) (ht : TP Φ)
    {X : Joint d r} (hx : X.PosSemidef) (tx : X.trace = 1) :
    (readout Φ X).PosSemidef ∧ (readout Φ X).trace = 1 := by
  refine ⟨(hp (Fin r) X hx).submatrix _, ?_⟩
  calc
    _ = (amplify Φ X).trace := finProdFinEquiv.symm.sum_comp (amplify Φ X).diag
    _ = X.trace := by
      simp only [Matrix.trace, diag_apply, Fintype.sum_prod_type]
      conv_lhs => rw [Finset.sum_comm]
      conv_rhs => rw [Finset.sum_comm]
      exact Finset.sum_congr rfl fun a _ => ht (Matrix.of fun i j => X (i,a) (j,a))
    _ = 1 := tx

private theorem perfect_product {Φ Ψ : Process d f} (hp : CP Φ) (hq : CP Ψ)
    (ht : TP Φ) (hu : TP Ψ) {X : Joint d r} (hx : X.PosSemidef) (tx : X.trace = 1) :
    Perfect Φ Ψ X ↔ amplify Φ X * amplify Ψ X = 0 := by
  obtain ⟨hA, tA⟩ := readout_state hp ht hx tx
  obtain ⟨hB, tB⟩ := readout_state hq hu hx tx
  rw [Perfect, perfect_iff hA hB tA tB (by norm_num) (by norm_num),
    readout, readout, submatrix_mul_equiv]
  norm_num
  constructor
  · intro h
    ext i j
    simpa using congrArg (fun M : Mat (f*r) => M (finProdFinEquiv i) (finProdFinEquiv j)) h
  · intro h
    rw [h]
    rfl

variable {A : Type} [Fintype A]

private noncomputable def outputColumns (K : Family d f m)
    (C : Matrix (Fin d × Fin r) A ℂ) : Matrix (Fin f × Fin r) (Fin m × A) ℂ :=
  Matrix.of fun u ia => ((K ia.1 ⊗ₖ (1 : Mat r)) * C) u ia.2

private theorem output_gram {Φ : Process d f} {K : Family d f m}
    (hk : Represents Φ K) (C : Matrix (Fin d × Fin r) A ℂ) :
    amplify Φ (C * Cᴴ) = outputColumns K C * (outputColumns K C)ᴴ := by
  rw [represents_amplify hk, QITInstrument.branch]
  have assoc (B : Matrix (Fin f × Fin r) (Fin d × Fin r) ℂ) :
      B * (C * Cᴴ) * Bᴴ = B * C * (B * C)ᴴ := by
    rw [conjTranspose_mul, ← Matrix.mul_assoc B, Matrix.mul_assoc (B * C)]
  simp_rw [assoc]
  ext u v
  rw [Matrix.sum_apply, Matrix.mul_apply, Fintype.sum_prod_type]
  rfl

private theorem orthogonal_grams {U V W : Type} [Fintype U] [Fintype V] [Fintype W]
    (B : Matrix U V ℂ) (D : Matrix U W ℂ) :
    B * Bᴴ * (D * Dᴴ) = 0 ↔ Bᴴ * D = 0 := by
  constructor
  · intro h
    apply trace_conjTranspose_mul_self_eq_zero_iff.mp
    rw [conjTranspose_mul, conjTranspose_conjTranspose, ← Matrix.mul_assoc,
      Matrix.mul_assoc Dᴴ B Bᴴ, Matrix.mul_assoc Dᴴ, trace_mul_comm, Matrix.mul_assoc, h, trace_zero]
  · intro h
    rw [← Matrix.mul_assoc, Matrix.mul_assoc B, h, Matrix.mul_zero, Matrix.zero_mul]

theorem factor_iff {Φ Ψ : Process d f} {K : Family d f m} {L : Family d f n}
    (hk : Represents Φ K) (hl : Represents Ψ L) (ht : TP Φ) (hu : TP Ψ)
    (C : Matrix (Fin d × Fin r) A ℂ) (tc : (C * Cᴴ).trace = 1) :
    Perfect Φ Ψ (C * Cᴴ) ↔
      ∀ i j, Cᴴ * (((K i)ᴴ * L j) ⊗ₖ (1 : Mat r)) * C = 0 := by
  rw [perfect_product (represents_cp hk) (represents_cp hl) ht hu
      (posSemidef_self_mul_conjTranspose C) tc, output_gram hk, output_gram hl,
      orthogonal_grams]
  have entry (i : Fin m) (j : Fin n) (a b : A) :
      ((outputColumns K C)ᴴ * outputColumns L C) (i,a) (j,b) =
        (Cᴴ * (((K i)ᴴ * L j) ⊗ₖ (1 : Mat r)) * C) a b := by
    change (((K i ⊗ₖ (1 : Mat r)) * C)ᴴ * ((L j ⊗ₖ (1 : Mat r)) * C)) a b = _
    rw [conjTranspose_mul, conjTranspose_kronecker, conjTranspose_one,
      ← Matrix.mul_assoc, Matrix.mul_assoc Cᴴ, ← mul_kronecker_mul, one_mul]
  constructor
  · intro h i j
    ext a b
    rw [← entry, h, Matrix.zero_apply, Matrix.zero_apply]
  · intro h
    ext ⟨i,a⟩ ⟨j,b⟩
    rw [entry, h, Matrix.zero_apply, Matrix.zero_apply]

end ChannelTesting
