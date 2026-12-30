import FirstSlice
import Mathlib.Analysis.Matrix.PosDef
import Mathlib.LinearAlgebra.Matrix.Rank
import Mathlib.Analysis.Convex.Extreme

namespace QITFirstSlice
open scoped ComplexOrder
open QuantumBlockEncoding.ConcreteSemantics

variable {d : Nat} (ρ : FiniteMatrix d d ℂ)

open Matrix

/-- A single spectral expansion gives both a convex decomposition
and the exact support count. No eigenbasis is required of the caller. -/
private theorem expansion (hp : ρ.PosSemidef) (ht : ρ.trace = 1) :
    ∃ (w : Fin d → ℝ) (v : Fin d → StateVector d ℂ),
      (∀ i, 0 ≤ w i) ∧ (∑ i, w i) = 1 ∧
      (∀ i, star (v i) ⬝ᵥ v i = 1) ∧
      ρ.rank = Fintype.card {i // w i ≠ 0} ∧
      ρ = ∑ i, w i • vecMulVec (v i) (star (v i)) := by
  let h := hp.isHermitian
  let U : FiniteMatrix d d ℂ := h.eigenvectorUnitary
  refine ⟨h.eigenvalues, U.col, hp.eigenvalues_nonneg, ?_, ?_,
    h.rank_eq_card_non_zero_eigs, ?_⟩
  · apply Complex.ofReal_injective
    rw [Complex.ofReal_sum, Complex.ofReal_one, ← ht]
    exact h.trace_eq_sum_eigenvalues.symm
  · intro i
    have hu : Uᴴ * U = 1 := Unitary.coe_star_mul_self h.eigenvectorUnitary
    have hi := congrArg (fun A : FiniteMatrix d d ℂ => A i i) hu
    simpa [Matrix.mul_apply, dotProduct, Matrix.col] using hi
  · conv_lhs => rw [h.spectral_theorem, Unitary.conjStarAlgAut_apply]
    ext i j
    rw [Matrix.sum_apply, Matrix.mul_apply]
    apply Finset.sum_congr rfl
    intro k _
    rw [Matrix.mul_diagonal, Matrix.star_eq_conjTranspose, Matrix.conjTranspose_apply,
      Matrix.smul_apply, Complex.real_smul, Matrix.vecMulVec_apply, Pi.star_apply]
    change U i k * (h.eigenvalues k : ℂ) * star (U j k) =
      (h.eigenvalues k : ℂ) * (U i k * star (U j k))
    rw [mul_comm (U i k), mul_assoc]

private theorem selected_projector
    (he : ρ ∈ ({A : FiniteMatrix d d ℂ | A.PosSemidef ∧ A.trace = 1} : Set _).extremePoints ℝ)
    (P R : FiniteMatrix d d ℂ) (hp : P.PosSemidef) (ht : P.trace = 1)
    (hr : R.PosSemidef) (a : ℝ) (ha : 0 < a) (hs : a • P + R = ρ) :
    ρ = P := by
  have htρ : ρ.trace = 1 := he.1.2
  rw [← hs, trace_add, trace_smul, ht, Complex.real_smul, mul_one] at htρ
  have tr : R.trace = ((1 - a : ℝ) : ℂ) := by
    rw [Complex.ofReal_sub, Complex.ofReal_one, eq_sub_iff_add_eq', htρ]
  have hn := hr.trace_nonneg
  rw [tr] at hn
  have hn : 0 ≤ 1 - a := (Complex.nonneg_iff.mp hn).1
  rcases hn.eq_or_lt with hz | h
  · have h0 := hr.trace_eq_zero_iff.mp (by rw [tr, ← hz, Complex.ofReal_zero])
    have h1 : a = 1 := (sub_eq_zero.mp hz.symm).symm
    rwa [h1, one_smul, h0, add_zero, eq_comm] at hs
  · have ht' : ((1-a)⁻¹ • R).trace = 1 := by
      rw [trace_smul, tr, Complex.real_smul, Complex.ofReal_inv,
        inv_mul_cancel₀ (Complex.ofReal_ne_zero.mpr h.ne')]
    exact ((mem_extremePoints_iff_left.mp he).2 P ⟨hp, ht⟩ ((1-a)⁻¹ • R) ⟨hr.smul (inv_nonneg.mpr h.le), ht'⟩
      ⟨a, 1-a, ha, h, add_sub_cancel _ _, by rwa [smul_inv_smul₀ h.ne']⟩).symm

private theorem vector_of_extreme
    (he : ρ ∈ ({A : FiniteMatrix d d ℂ | A.PosSemidef ∧ A.trace = 1} : Set _).extremePoints ℝ) :
    ∃ ψ : StateVector d ℂ, star ψ ⬝ᵥ ψ = 1 ∧ ρ = vecMulVec ψ (star ψ) := by
  obtain ⟨w, v, hw, hs, hv, _, hm⟩ := expansion ρ he.1.1 he.1.2
  obtain ⟨i, hi, hn⟩ := Finset.exists_ne_zero_of_sum_ne_zero (hs ▸ one_ne_zero :
    ∑ i, w i ≠ 0)
  let P := fun j => vecMulVec (v j) (star (v j))
  have hd := fun j => pureState_density (v j) (hv j)
  refine ⟨v i, hv i, selected_projector ρ he (P i)
    (∑ j ∈ Finset.univ.erase i, w j • P j) (hd i).1 (hd i).2
    (Matrix.posSemidef_sum _ (fun j _ => (hd j).1.smul (hw j)))
    (w i) (lt_of_le_of_ne (hw i) hn.symm) ?_⟩
  exact (Finset.add_sum_erase _ (fun j => w j • P j) hi).trans hm.symm


/-- A zero weight after applying B forces the entire amplitude Bρ to vanish.
Expand in unit projectors, so each trace is a squared matrix norm. -/
private theorem annihilate (hp : ρ.PosSemidef) (ht : ρ.trace = 1)
    (B : FiniteMatrix d d ℂ) (hz : (B * ρ * Bᴴ).trace = 0) : B * ρ = 0 := by
  obtain ⟨w, v, hw, _, hv, _, hm⟩ := expansion ρ hp ht
  let P := fun i => vecMulVec (v i) (star (v i))
  have hd : ∀ i, (P i).PosSemidef := fun i => (pureState_density (v i) (hv i)).1
  rw [hm, Matrix.mul_sum, Matrix.sum_mul, Matrix.trace_sum] at hz
  have hn : ∀ i ∈ Finset.univ, 0 ≤ (B * (w i • P i) * Bᴴ).trace :=
    fun i _ => (((hd i).smul (hw i)).mul_mul_conjTranspose_same B).trace_nonneg
  have hall := (Finset.sum_eq_zero_iff_of_nonneg hn).mp hz
  rw [hm, Matrix.mul_sum]
  refine Finset.sum_eq_zero fun i hi => ?_
  change B * (w i • P i) = 0
  rw [Matrix.mul_smul]
  by_cases h : w i = 0
  · rw [h, zero_smul]
  have h0 := hall i hi
  rw [Matrix.mul_smul, Matrix.smul_mul, trace_smul, Complex.real_smul] at h0
  have h1 := (mul_eq_zero.mp h0).resolve_left (Complex.ofReal_ne_zero.mpr h)
  have h2 : P i * P i = P i := pureState_projector _ (hv i)
  have hb : B * P i = 0 := by
    apply Matrix.trace_mul_conjTranspose_self_eq_zero_iff.mp
    rw [conjTranspose_mul, (hd i).isHermitian.eq, ← Matrix.mul_assoc,
      Matrix.mul_assoc B (P i) (P i), h2, h1]
  rw [hb, smul_zero]

private theorem extreme_of_vector (v : StateVector d ℂ) (hv : star v ⬝ᵥ v = 1) :
    vecMulVec v (star v) ∈
      ({A : FiniteMatrix d d ℂ | A.PosSemidef ∧ A.trace = 1} : Set _).extremePoints ℝ := by
  let P := vecMulVec v (star v)
  let B := 1 - P
  have hd : P.PosSemidef ∧ P.trace = 1 := pureState_density _ hv
  have hb : B * P = 0 := by
    dsimp only [B, P]
    rw [Matrix.sub_mul, Matrix.one_mul, pureState_projector v hv, sub_self]
  refine mem_extremePoints_iff_left.mpr ⟨hd, ?_⟩
  rintro X ⟨hx, tx⟩ Y ⟨hy, _⟩ ⟨a, b, ha, hby, _, hs⟩
  have hz : (B * (a • X + b • Y) * Bᴴ).trace = 0 := by
    rw [hs, hb, Matrix.zero_mul, trace_zero]
  rw [Matrix.mul_add, Matrix.add_mul, trace_add] at hz
  have h1 := ((hx.smul ha.le).mul_mul_conjTranspose_same B).trace_nonneg
  have h2 := ((hy.smul hby.le).mul_mul_conjTranspose_same B).trace_nonneg
  have hzero := (add_eq_zero_iff_of_nonneg h1 h2).mp hz |>.1
  rw [Matrix.mul_smul, Matrix.smul_mul, trace_smul, Complex.real_smul] at hzero
  have hbx := annihilate X hx tx B
    ((mul_eq_zero.mp hzero).resolve_left (Complex.ofReal_ne_zero.mpr ha.ne'))
  have px : P * X = X := by
    rw [show B = 1 - P from rfl, Matrix.sub_mul, Matrix.one_mul, sub_eq_zero] at hbx
    exact hbx.symm
  have xp : X * P = X := by
    have h := congrArg Matrix.conjTranspose px
    rwa [conjTranspose_mul, hx.isHermitian.eq, hd.1.isHermitian.eq] at h
  have ht : (P * X).trace = 1 := by rw [px, tx]
  change X = P
  calc
    X = P * X * P := by rw [px, xp]
    _ = P := by
      dsimp only [P] at ht ⊢
      rw [vecMulVec_mul, trace_vecMulVec, dotProduct_comm] at ht
      rw [vecMulVec_mul, vecMulVec_mul_vecMulVec, ht, one_smul]


theorem extreme_iff_vector :
    ρ ∈ ({A : FiniteMatrix d d ℂ | A.PosSemidef ∧ A.trace = 1} : Set _).extremePoints ℝ ↔
      ∃ ψ : StateVector d ℂ, star ψ ⬝ᵥ ψ = 1 ∧ ρ = Matrix.vecMulVec ψ (star ψ) := by
  refine ⟨vector_of_extreme ρ, ?_⟩
  rintro ⟨v, hv, rfl⟩
  exact extreme_of_vector v hv

theorem rank_one_iff_vector (hp : ρ.PosSemidef) (ht : ρ.trace = 1) :
    ρ.rank = 1 ↔
      ∃ ψ : StateVector d ℂ, star ψ ⬝ᵥ ψ = 1 ∧ ρ = Matrix.vecMulVec ψ (star ψ) := by
  obtain ⟨w, v, _, hs, hv, hr, hm⟩ := expansion ρ hp ht
  constructor
  · intro h
    obtain ⟨⟨i, _⟩, hi⟩ := Fintype.card_eq_one_iff.mp (hr.symm.trans h)
    have hz : ∀ j, j ≠ i → w j = 0 := by
      intro j hj
      by_contra hne
      exact hj (congrArg Subtype.val (hi ⟨j, hne⟩))
    rw [Fintype.sum_eq_single i (fun j hj => hz j hj)] at hs
    refine ⟨v i, hv i, hm.trans ?_⟩
    rw [Fintype.sum_eq_single i, hs, one_smul]
    intro j hj
    rw [hz j hj, zero_smul]
  · rintro ⟨ψ, _, rfl⟩
    refine le_antisymm (rank_vecMulVec_le _ _) ?_
    rw [hr]
    obtain ⟨i, _, hi⟩ := Finset.exists_ne_zero_of_sum_ne_zero (hs ▸ one_ne_zero :
      ∑ i, w i ≠ 0)
    exact Fintype.card_pos_iff.mpr ⟨⟨i, hi⟩⟩

theorem extreme_iff_rank_one (hp : ρ.PosSemidef) (ht : ρ.trace = 1) :
    ρ ∈ ({A : FiniteMatrix d d ℂ | A.PosSemidef ∧ A.trace = 1} : Set _).extremePoints ℝ ↔
      ρ.rank = 1 :=
  (extreme_iff_vector ρ).trans (rank_one_iff_vector ρ hp ht).symm

end QITFirstSlice
