import MixedInstrument
import SignalOperators
import FirstSlice

/-! Apply the mixed instrument to the signal sectors of a unitary and recover
the existing accepted branch, including its normalized projector. -/

namespace QITInstrument

open QuantumBlockEncoding.QASCChapter9
open scoped ComplexOrder

variable {s d : Nat} (U : Matrix (Fin (s*d)) (Fin (s*d)) ℂ) (a : Fin s)

/-- There is a single amplitude map per sector. No sector is dropped. -/
noncomputable def recorded (j : Fin s) (_ : Unit) := signalKraus U a j

theorem recorded_complete (hu : U ∈ Matrix.unitaryGroup (Fin (s*d)) ℂ) :
    ∑ j, effect (recorded U a) j = 1 := by
  simpa [effect, recorded] using signal_complete U a hu

theorem recorded_density (hu : U ∈ Matrix.unitaryGroup (Fin (s*d)) ℂ)
    (ρ : Matrix (Fin d) (Fin d) ℂ) (hρ : ρ.PosSemidef) (h1 : ρ.trace = 1) :
    (∑ j, weight (recorded U a) ρ j = 1) ∧
    (∑ j, branch (recorded U a) ρ j).PosSemidef ∧
    (∑ j, branch (recorded U a) ρ j).trace = 1 :=
  ⟨weight_sum _ ρ (recorded_complete U a hu) h1,
    discard_density _ ρ (recorded_complete U a hu) hρ h1⟩

variable (b : Fin d → ℂ)

theorem clean_branch :
    branch (recorded U a) (Matrix.vecMulVec b (star b)) a =
      Matrix.vecMulVec (cleanOutput U a b) (star (cleanOutput U a b)) := by
  simp [branch, recorded, Matrix.mul_vecMulVec, Matrix.vecMulVec_mul,
    ← Matrix.star_mulVec, signal_action]

private theorem trace_pure (v : Fin d → ℂ) :
    (Matrix.vecMulVec v (star v)).trace = ((∑ i, Complex.normSq (v i) : ℝ) : ℂ) := by
  rw [Matrix.trace_vecMulVec, dotProduct_comm, Complex.ofReal_sum]
  exact Finset.sum_congr rfl fun _ _ => Complex.normSq_eq_conj_mul_self.symm

theorem clean_weight :
    weight (recorded U a) (Matrix.vecMulVec b (star b)) a =
      ∑ i, Complex.normSq (cleanOutput U a b i) := by
  rw [weight, clean_branch, trace_pure, Complex.ofReal_re]

/-- The same probability belongs to the full distribution, including rejection. -/
theorem clean_distribution (hu : U ∈ Matrix.unitaryGroup (Fin (s*d)) ℂ)
    (hb : ∑ i, Complex.normSq (b i) = 1) :
    let p := weight (recorded U a) (Matrix.vecMulVec b (star b))
    (∑ j, p j = 1) ∧ (∀ j, 0 ≤ p j ∧ p j ≤ 1) ∧
      p a = ∑ i, Complex.normSq (cleanOutput U a b i) := by
  have h := trace_pure b
  rw [Matrix.trace_vecMulVec, dotProduct_comm, hb, Complex.ofReal_one] at h
  obtain ⟨hp, ht⟩ := QITFirstSlice.pureState_density b h
  obtain ⟨hs, hi⟩ := probabilities _ _ (recorded_complete U a hu) hp ht
  exact ⟨hs, hi, clean_weight U a b⟩

/-- Conditioning divides the density matrix by p and the vector by √p. -/
theorem clean_conditioned
    (hp : 0 < weight (recorded U a) (Matrix.vecMulVec b (star b)) a) :
    let p := weight (recorded U a) (Matrix.vecMulVec b (star b)) a
    let v := (Real.sqrt p)⁻¹ • cleanOutput U a b
    p⁻¹ • branch (recorded U a) (Matrix.vecMulVec b (star b)) a =
      Matrix.vecMulVec v (star v) ∧
    (Matrix.vecMulVec v (star v)).PosSemidef ∧
    (Matrix.vecMulVec v (star v)).trace = 1 ∧
    Matrix.vecMulVec v (star v) * Matrix.vecMulVec v (star v) = Matrix.vecMulVec v (star v) := by
  intro p v
  have heq : p⁻¹ • branch (recorded U a) (Matrix.vecMulVec b (star b)) a =
      Matrix.vecMulVec v (star v) := by
    dsimp only [v]
    rw [clean_branch, star_smul, star_trivial ((Real.sqrt p)⁻¹),
      Matrix.smul_vecMulVec, Matrix.vecMulVec_smul, smul_smul,
      ← mul_inv, Real.mul_self_sqrt (show 0 ≤ p from hp.le)]
  obtain ⟨hpos, ht⟩ := conditioned_density (recorded U a) _
    (Matrix.posSemidef_vecMulVec_self_star b) a hp
  rw [heq] at hpos ht
  exact ⟨heq, hpos, ht, QITFirstSlice.pureState_projector v
    (by rwa [Matrix.trace_vecMulVec, dotProduct_comm] at ht)⟩

end QITInstrument
