import ChannelUnits
import ChannelFactor

/-! Flatten a Kraus family into the columns of an output-first Choi factor. -/

namespace FiniteChannel
open Matrix QITInstrument QITMarginal
open scoped ComplexOrder Kronecker

variable {d f r : Nat}

noncomputable def columns (K : Family d f r) :
    Matrix (Fin f × Fin d) (Fin r) ℂ :=
  Matrix.of fun p a => K a p.1 p.2

private theorem unit_action (K : Family d f r) (i j : Fin d) (u v : Fin f) :
    branch (fun _ : Unit => K) (Matrix.single i j 1) () u v =
      (columns K * (columns K)ᴴ) (u,i) (v,j) := by
  rw [branch, Matrix.sum_apply, Matrix.mul_apply]
  refine Finset.sum_congr rfl fun a _ => ?_
  rw [Matrix.mul_apply, Finset.sum_eq_single j]
  · rw [Matrix.mul_single_apply_same, mul_one]
    rfl
  · intro x _ hx
    rw [Matrix.mul_single_apply_of_ne _ _ _ _ _ hx, zero_mul]
  · simp

theorem represents_iff (Φ : Process d f) (K : Family d f r) :
    Represents Φ K ↔ choi Φ = columns K * (columns K)ᴴ := by
  constructor
  · intro h
    ext ⟨u,i⟩ ⟨v,j⟩
    exact (congrArg (fun M : Mat f => M u v) (h (Matrix.single i j 1))).trans
      (unit_action K i j u v)
  · intro h X
    have e (i j : Fin d) : Φ (Matrix.single i j 1) =
        branch (fun _ : Unit => K) (Matrix.single i j 1) () := by
      ext u v
      exact (congrArg (fun M => M (u,i) (v,j)) h).trans (unit_action K i j u v).symm
    rw [units X]
    simp only [map_sum, map_smul, e, branch, Matrix.mul_sum, Matrix.sum_mul,
      Matrix.smul_mul, Matrix.mul_smul, Finset.smul_sum]
    conv_rhs => rw [Finset.sum_comm]
    exact Finset.sum_congr rfl fun _ _ => Finset.sum_comm

theorem represents_amplify {Φ : Process d f} {K : Family d f r} (h : Represents Φ K)
    {R : Type} [Fintype R] [DecidableEq R] (X : Matrix (Fin d × R) (Fin d × R) ℂ) :
    amplify Φ X = branch (extended (fun _ : Unit => K) R) X () := by
  ext ⟨u,p⟩ ⟨v,q⟩
  unfold Represents at h
  simp only [amplify, of_apply, h, branch, Matrix.sum_apply]
  refine Finset.sum_congr rfl fun a _ => ?_
  simp [extended, Matrix.mul_apply, Fintype.sum_prod_type,
    Matrix.one_apply, conjTranspose_apply, apply_ite (starRingEnd ℂ)]

theorem represents_cp {Φ : Process d f} {K : Family d f r} (h : Represents Φ K) :
    CP Φ := by
  classical
  intro R _ X hX
  rw [represents_amplify h]
  exact branch_positive _ _ hX _

theorem of_choi (Φ : Process d f) (r : Nat) (hp : (choi Φ).PosSemidef)
    (hr : (choi Φ).rank ≤ r) : ∃ K : Family d f r, Represents Φ K := by
  obtain ⟨V, hV⟩ := psd_columns _ r hp hr
  let K : Family d f r := fun a => Matrix.of fun u i => V (u,i) a
  exact ⟨K, (represents_iff Φ K).mpr hV.symm⟩

theorem cp_iff (Φ : Process d f) :
    CP Φ ↔ (choi Φ).PosSemidef := by
  refine ⟨cp_choi Φ, fun hp => ?_⟩
  obtain ⟨_, h⟩ := of_choi Φ _ hp le_rfl
  exact represents_cp h

theorem kraus_iff (Φ : Process d f) (r : Nat) :
    (∃ K : Family d f r, Represents Φ K) ↔ CP Φ ∧ (choi Φ).rank ≤ r := by
  constructor
  · rintro ⟨K, h⟩
    refine ⟨represents_cp h, ?_⟩
    rw [(represents_iff Φ K).mp h]
    exact (rank_mul_le_left _ _).trans ((rank_le_card_width _).trans_eq (Fintype.card_fin r))
  · rintro ⟨hp, hr⟩
    exact of_choi Φ r ((cp_iff Φ).mp hp) hr

end FiniteChannel
