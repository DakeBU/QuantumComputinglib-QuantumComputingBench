import MarginalBase

namespace QITMarginal

/-- Two families with identical Gram entries differ by a single isometry of the
ambient finite-dimensional space, even when the families have linear relations. -/
private theorem isometry_of_equal_gram {E : Type*} [NormedAddCommGroup E]
    [InnerProductSpace ℂ E] [FiniteDimensional ℂ E] {d : Nat} (x y : Fin d → E)
    (h : ∀ i j, inner ℂ (x i) (x j) = inner ℂ (y i) (y j)) :
    ∃ U : E →ₗᵢ[ℂ] E, ∀ i, U (x i) = y i := by
  let F := Fintype.linearCombination ℂ x
  let G := Fintype.linearCombination ℂ y
  have hnorm (c : Fin d → ℂ) : ‖G c‖ = ‖F c‖ := by
    simp only [norm_eq_sqrt_re_inner (𝕜 := ℂ), F, G, Fintype.linearCombination_apply,
      sum_inner, inner_sum, inner_smul_left, inner_smul_right, h]
  -- The map F c ↦ G c descends to the range because every relation is preserved.
  have hker : F.ker ≤ G.ker := by
    intro c hc
    rw [LinearMap.mem_ker] at hc ⊢
    rw [← norm_eq_zero, hnorm, hc, norm_zero]
  let T := (F.ker.liftQ G hker).comp F.quotKerEquivRange.symm.toLinearMap
  have hT (c : Fin d → ℂ) : T (F.rangeRestrict c) = G c := by
    change F.ker.liftQ G hker (F.quotKerEquivRange.symm ⟨F c, F.mem_range_self c⟩) = G c
    rw [LinearMap.quotKerEquivRange_symm_apply_image]
    rfl
  let U : F.range →ₗᵢ[ℂ] E := ⟨T, by
    intro z
    obtain ⟨c, rfl⟩ := LinearMap.range_eq_top.mp F.range_rangeRestrict z
    rw [hT]
    exact hnorm c⟩
  have hU (c : Fin d → ℂ) : U.extend (F c) = G c :=
    (U.extend_apply (F.rangeRestrict c)).trans (hT c)
  refine ⟨U.extend, fun i => ?_⟩
  simpa only [F, G, Fintype.linearCombination_apply_single, one_smul] using hU (Pi.single i 1)

theorem purification_isometry {d r s : Nat} (ψ : Fin d × Fin r → ℂ)
    (φ : Fin d × Fin s → ℂ) (hrs : r ≤ s)
    (he : traceRight (Matrix.vecMulVec ψ (star ψ)) =
      traceRight (Matrix.vecMulVec φ (star φ))) :
    ∃ V : EuclideanSpace ℂ (Fin r) →ₗᵢ[ℂ] EuclideanSpace ℂ (Fin s),
      ∀ i, V (WithLp.toLp 2 (fun k => ψ (i, k))) = WithLp.toLp 2 (fun k => φ (i, k)) := by
  -- Embed the smaller reference by sending its basis to the first r coordinates.
  let b := (EuclideanSpace.basisFun (Fin r) ℂ).toBasis
  let w := (EuclideanSpace.basisFun (Fin s) ℂ) ∘ Fin.castLE hrs
  let P := b.constr ℂ w
  have hb : Orthonormal ℂ b := by
    unfold b
    rw [OrthonormalBasis.coe_toBasis]
    exact OrthonormalBasis.orthonormal _
  have hPw : P ∘ b = w := funext (b.constr_basis ℂ w)
  let J := P.isometryOfOrthonormal hb (by
    rw [hPw]
    exact (EuclideanSpace.basisFun (Fin s) ℂ).orthonormal.comp _ (Fin.castLE_injective hrs))
  let x (i : Fin d) := J (WithLp.toLp 2 (fun k => ψ (i, k)))
  let y (i : Fin d) : EuclideanSpace ℂ (Fin s) := WithLp.toLp 2 (fun k => φ (i, k))
  have hgram (i j : Fin d) : inner ℂ (x i) (x j) = inner ℂ (y i) (y j) := by
    -- The inner product conjugates the first argument, so use marginal entry (j,i).
    unfold x
    rw [LinearIsometry.inner_map_map,
      EuclideanSpace.inner_eq_star_dotProduct, EuclideanSpace.inner_eq_star_dotProduct]
    exact congrArg (fun M => M j i) he
  obtain ⟨U, hU⟩ := isometry_of_equal_gram x y hgram
  exact ⟨U.comp J, hU⟩

end QITMarginal
