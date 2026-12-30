import Contraction

/-! Zero loss requires a test to separate both positive matrices exactly. -/

namespace StateTesting
open Matrix FiniteChannel
open scoped MatrixOrder ComplexOrder

variable {d f : Nat}

theorem gain_zero_iff {A B : Mat d} (ha : A.PosSemidef) (hb : B.PosSemidef) :
    gain A B = 0 ↔ A * B = 0 := by
  constructor
  · intro h
    obtain ⟨V,hv⟩ := psd_columns B B.rank hb le_rfl
    rw [gain, ← hv, ← Matrix.mul_assoc, trace_mul_cycle] at h
    have im := (Complex.nonneg_iff.mp (ha.conjTranspose_mul_mul_same V).trace_nonneg).2
    have ht : (Vᴴ * A * V).trace = 0 := Complex.ext h im.symm
    obtain ⟨U,hu⟩ := psd_columns A A.rank ha le_rfl
    have z : Uᴴ * V = 0 := by
      apply trace_conjTranspose_mul_self_eq_zero_iff.mp
      rw [conjTranspose_mul, conjTranspose_conjTranspose, Matrix.mul_assoc Vᴴ U,
        ← Matrix.mul_assoc U, hu, ← Matrix.mul_assoc, ht]
    rw [← hv, ← hu, ← Matrix.mul_assoc, Matrix.mul_assoc U, z, Matrix.mul_zero, Matrix.zero_mul]
  · intro h
    simp [gain, h]

theorem saturate_iff {E P N : Mat d} (he : IsTest E) (hp : P.PosSemidef)
    (hn : N.PosSemidef) :
    gain E (P - N) = P.trace.re ↔ E * P = P ∧ E * N = 0 := by
  have pos := gain_nonneg he.1 hn
  have neg := gain_nonneg he.2 hp
  rw [gain_complement] at neg
  constructor
  · intro h
    rw [gain_sub] at h
    have hit := (gain_zero_iff he.2 hp).mp (by
      rw [gain_complement]
      linarith only [h, pos, neg])
    rw [Matrix.sub_mul, one_mul, sub_eq_zero] at hit
    exact ⟨hit.symm, (gain_zero_iff he.1 hn).mp (by linarith only [h, pos, neg])⟩
  · rintro ⟨hit, miss⟩
    rw [gain, Matrix.mul_sub, hit, miss, sub_zero]

theorem separated_product {E P N : Mat d} (he : IsTest E) (hp : P.PosSemidef)
    (hit : E * P = P) (miss : E * N = 0) : P * N = 0 := by
  have h := congrArg Matrix.conjTranspose hit
  rw [conjTranspose_mul, hp.isHermitian.eq, he.1.isHermitian.eq] at h
  rw [← h, Matrix.mul_assoc, miss, Matrix.mul_zero]

theorem mass_add_iff {P N : Mat d} (hp : P.PosSemidef) (hn : N.PosSemidef) :
    mass (P - N) = P.trace.re + N.trace.re ↔ P * N = 0 := by
  constructor
  · intro eq
    obtain ⟨E, he, _, opt⟩ := (variational (hp.isHermitian.sub hn.isHermitian)).2
    rw [eq, trace_sub, Complex.sub_re] at opt
    obtain ⟨hit, miss⟩ := (saturate_iff he hp hn).mp (by linarith only [opt])
    exact separated_product he hp hit miss
  · intro orth
    have rev := congrArg Matrix.conjTranspose orth
    rw [conjTranspose_mul, hp.isHermitian.eq, hn.isHermitian.eq, conjTranspose_zero] at rev
    have h : CFC.abs (P - N) = P + N := by
      apply CFC.sqrt_unique _ (hp.add hn).nonneg
      rw [star_eq_conjTranspose, (hp.isHermitian.sub hn.isHermitian).eq,
        Matrix.add_mul, Matrix.sub_mul, Matrix.mul_add, Matrix.mul_add,
        Matrix.mul_sub, Matrix.mul_sub, orth, rev, add_zero, zero_add, sub_zero,
        zero_sub, sub_neg_eq_add]
    rw [mass, h, trace_add, Complex.add_re]

end StateTesting
