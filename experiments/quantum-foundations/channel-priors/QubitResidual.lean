import PriorLayout

namespace ChannelTesting
open Matrix FiniteChannel StateTesting
open scoped ComplexOrder

/-- Split off the identity component of the noise on trace-one inputs. -/
theorem qubit_split {ρ : Mat 2} (tρ : ρ.trace = 1) :
    qubitNoise ρ = (8/25 : ℝ) • ρ + (16/25 : ℝ) • (1 - ρ) +
      (1/25 : ℝ) • (signZ * ρ * signZᴴ) := by
  rw [trace_fin_two] at tρ
  change QITInstrument.branch (fun _ : Unit => qubitErrors) ρ () = _
  ext i j
  fin_cases i <;> fin_cases j <;>
    norm_num [QITInstrument.branch, Fin.sum_univ_three, qubitErrors, Matrix.cons_val_two,
      Matrix.mul_apply, Fin.sum_univ_two, Matrix.vecMul, dotProduct, Complex.star_def,
      map_ofNat, Matrix.one_apply, signZ, Complex.real_smul]
  · linear_combination 16 * tρ / 25
  · ring
  · ring
  · linear_combination 16 * tρ / 25

/-- In dimension two the trace-one complement is a conjugate of the transpose. -/
theorem complement_positive {ρ : Mat 2} (hρ : ρ.PosSemidef) (tρ : ρ.trace = 1) :
    (1 - ρ).PosSemidef := by
  let J : Mat 2 := !![0, 1; -1, 0]
  have eq : 1 - ρ = J * ρᵀ * Jᴴ := by
    rw [trace_fin_two] at tρ
    ext i j
    fin_cases i <;> fin_cases j <;>
      norm_num [J, Matrix.one_apply, Matrix.mul_apply, Fin.sum_univ_two,
        Matrix.vecMul, dotProduct, Complex.star_def] <;>
      linear_combination -tρ
  rw [eq]
  exact hρ.transpose.mul_mul_conjTranspose_same J

/-- The equal superposition and its phase flip have orthogonal projectors. -/
theorem balanced_probe :
    ∃ ρ : Mat 2, ρ.PosSemidef ∧ ρ.trace = 1 ∧ ρ * ρ = ρ ∧ ρ * (signZ * ρ * signZᴴ) = 0 := by
  let P : Mat 2 := !![1/2, 1/2; 1/2, 1/2]
  have sq : P * P = P := by
    ext i j
    fin_cases i <;> fin_cases j <;> norm_num [P, Matrix.mul_apply, Fin.sum_univ_two]
  have adj : Pᴴ = P := by
    ext i j
    fin_cases i <;> fin_cases j <;> norm_num [P, Complex.star_def]
  refine ⟨P, ?_, by norm_num [P, trace_fin_two], sq, ?_⟩
  · simpa only [adj, sq] using posSemidef_self_mul_conjTranspose P
  · ext i j
    fin_cases i <;> fin_cases j <;>
      norm_num [P, signZ, Matrix.mul_apply, Fin.sum_univ_two, Matrix.vecMul, dotProduct,
        Complex.star_def]

end ChannelTesting
