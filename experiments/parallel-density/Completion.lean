import Density
import ReferenceIsometry
import Purification

/-! An actual preparation matrix, using equal one-dimensional marginals. -/

namespace ParallelBlock
open Matrix QuantumBlockEncoding.BlockEncodingClassics QITInstrument
open QuantumBlockEncoding.Robin.ComplexLCU QITMarginal
open scoped Kronecker ComplexOrder

private theorem column_on_fin {n : Nat} (z : Fin n) (v : Fin n → ℂ)
    (hv : star v ⬝ᵥ v = 1) :
    ∃ U : Sq n, U ∈ Matrix.unitaryGroup _ ℂ ∧ ∀ i, U i z = v i := by
  let x : Fin 1 × Fin n → ℂ := fun p => if p.2 = z then 1 else 0
  let y : Fin 1 × Fin n → ℂ := fun p => v p.2
  have h : traceRight (vecMulVec x (star x)) = traceRight (vecMulVec y (star y)) := by
    ext i j
    rw [dotProduct_comm] at hv
    simpa [traceRight, vecMulVec_apply, x, y, dotProduct] using hv.symm
  obtain ⟨V, hV⟩ := purification_isometry x y le_rfl h
  let b (j : Fin n) := EuclideanSpace.single j (1 : ℂ)
  let U : Sq n := Matrix.of fun i j => (V (b j)) i
  refine ⟨U, Matrix.mem_unitaryGroup_iff'.mpr ?_, ?_⟩
  · ext i j
    have g := V.inner_map_map (b i) (b j)
    rw [EuclideanSpace.inner_eq_star_dotProduct, dotProduct_comm] at g
    simpa only [U, Matrix.star_eq_conjTranspose, Matrix.mul_apply, conjTranspose_apply,
      of_apply, dotProduct, Pi.star_apply, b, EuclideanSpace.inner_single_left, map_one,
      one_mul, PiLp.single_apply, Matrix.one_apply, eq_comm] using g
  · have e : (WithLp.toLp 2 (fun k => x (0,k)) : EuclideanSpace ℂ (Fin n)) = b z := by
      ext k
      simp only [b, PiLp.single_apply, x]
    have g := hV 0
    rw [e] at g
    exact fun i => congrArg (fun w : EuclideanSpace ℂ (Fin n) => w i) g

theorem realize_column {d r : Nat} (z : Fin d × Fin r) (ψ : Fin d × Fin r → ℂ)
    (hn : star ψ ⬝ᵥ ψ = 1) :
    ∃ P : Prep d r, P ∈ Matrix.unitaryGroup _ ℂ ∧ prepared P z = ψ := by
  let f := (finProdFinEquiv (m := d) (n := r)).symm
  have h : star (ψ ∘ f) ⬝ᵥ (ψ ∘ f) = 1 := by
    exact (f.sum_comp (fun i => star (ψ i) * ψ i)).trans hn
  obtain ⟨U, hu, hv⟩ := column_on_fin (f.symm z) (ψ ∘ f) h
  refine ⟨_, reindex_unitary f U hu, ?_⟩
  funext i
  change U (f.symm i) (f.symm z) = ψ i
  rw [hv, Function.comp_apply, Equiv.apply_symm_apply]

theorem realizable_iff {d r : Nat} (z : Fin d × Fin r) (ρ : Sq d) :
    (∃ P : Prep d r, P ∈ Matrix.unitaryGroup _ ℂ ∧
      signalKraus (sandwich P P) (slot z) (slot z) = ρ) ↔
    ρ.PosSemidef ∧ ρ.trace = 1 ∧ ρ.rank ≤ r := by
  constructor
  · rintro ⟨P, hp, h⟩
    have ht := (sandwich_block P P z z).symm.trans h
    obtain ⟨_, _, hρ, htρ⟩ := density_encoding P z hp ρ ht
    exact ⟨hρ, htρ, (purification_iff ρ hρ htρ).mp ⟨_, column_norm P z hp, ht⟩⟩
  · rintro ⟨hp, ht, hr⟩
    obtain ⟨ψ, hn, he⟩ := (purification_iff ρ hp ht).mpr hr
    obtain ⟨P, hu, hψ⟩ := realize_column z ψ hn
    exact ⟨P, hu, by rw [sandwich_block, hψ, he]⟩

end ParallelBlock
