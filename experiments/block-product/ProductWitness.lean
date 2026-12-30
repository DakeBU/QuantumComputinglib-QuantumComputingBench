import DistinctError
import Leakage
import Mathlib.Tactic.FinCases

/-! Exact witnesses for excess target norm and coherent return. -/

namespace SignalProduct
open Matrix QITInstrument QuantumBlockEncoding.BlockEncodingClassics
open scoped Matrix.Norms.L2Operator

private theorem scalar_distance (d : Nat) [NeZero d] (x y : ℝ) (h : y ≤ x) :
    ‖(x : ℂ) • (1 : Matrix (Fin d) (Fin d) ℂ) - (y : ℂ) • (1 : Matrix (Fin d) (Fin d) ℂ)‖ =
      x - y := by
  rw [← sub_smul, ← Complex.ofReal_sub, norm_smul, Complex.norm_of_nonneg (sub_nonneg.mpr h),
    norm_one, mul_one]

/-- Identity encoders on one system qubit and one ancilla qubit each attain
the general bound. Both target norms exceed their scales for positive errors. -/
theorem sharp_product (α β δ ε : ℝ) (hα : 0 < α) (hβ : 0 < β)
    (hd : 0 < δ) (he : 0 < ε) :
    let I : Matrix (Fin (2*2)) (Fin (2*2)) ℂ := 1
    let A := ((α + δ : ℝ) : ℂ) • (1 : Matrix (Fin 2) (Fin 2) ℂ)
    let B := ((β + ε : ℝ) : ℂ) • (1 : Matrix (Fin 2) (Fin 2) ℂ)
    let c := productIndex (0 : Fin 2) (0 : Fin 2)
    I ∈ Matrix.unitaryGroup _ ℂ ∧
    ‖A - (α : ℂ) • signalKraus I (0 : Fin 2) 0‖ = δ ∧
    ‖B - (β : ℂ) • signalKraus I (0 : Fin 2) 0‖ = ε ∧
    ‖A * B - ((α * β : ℝ) : ℂ) • signalKraus (separate (l := 2) (r := 2) (d := 2) I I)
      c c‖ = α * ε + β * δ + δ * ε ∧
    α * ε + β * δ < α * ε + β * δ + δ * ε := by
  intro I A B c
  refine ⟨(Matrix.unitaryGroup _ ℂ).one_mem, ?_, ?_, ?_, lt_add_of_pos_right _ (mul_pos hd he)⟩
  · dsimp only [I, A]
    rw [selected_one, scalar_distance _ _ _ (le_add_of_nonneg_right hd.le), add_sub_cancel_left]
  · dsimp only [I, B]
    rw [selected_one, scalar_distance _ _ _ (le_add_of_nonneg_right he.le), add_sub_cancel_left]
  · have h := mul_le_mul (le_add_of_nonneg_right (a := α) hd.le)
      (le_add_of_nonneg_right (a := β) he.le) hβ.le (add_nonneg hα.le hd.le)
    dsimp only [I, A, B, c]
    rw [separate_block, selected_one, Matrix.one_mul, Matrix.smul_mul, Matrix.mul_smul,
      Matrix.one_mul, smul_smul, ← Complex.ofReal_mul, scalar_distance _ _ _ h]
    ring

/-- A second signal flip returns everything to the clean sector, even
though each factor's clean block is zero. -/
theorem coherent_return :
    let X : Matrix (Fin (2*1)) (Fin (2*1)) ℂ := !![0, 1; 1, 0]
    let a : Fin 2 := 0
    X ∈ Matrix.unitaryGroup _ ℂ ∧ signalKraus X a a = (0 : Matrix (Fin 1) (Fin 1) ℂ) ∧
    signalKraus (X * X) a a = (1 : Matrix (Fin 1) (Fin 1) ℂ) ∧
    (leakage (d := 1) Xᴴ a)ᴴ * leakage X a ≠ 0 := by
  intro X a
  have hX : X * X = 1 := by
    ext i j
    fin_cases i <;> fin_cases j <;> norm_num [X, Matrix.mul_apply, Fin.sum_univ_two, one_apply]
  have hx : Xᴴ = X := by
    ext i j
    fin_cases i <;> fin_cases j <;> simp [X]
  have hz : signalKraus (d := 1) X a a = 0 := by
    ext i j
    fin_cases i
    fin_cases j
    change (0 : ℂ) = 0
    rfl
  refine ⟨Matrix.mem_unitaryGroup_iff'.mpr ?_, hz, ?_, ?_⟩
  · rwa [Matrix.star_eq_conjTranspose, hx]
  · rw [hX, selected_one]
  · intro he
    have h := (shared_iff (d := 1) X X a).mpr he
    rw [hX, hz, selected_one, Matrix.zero_mul] at h
    exact one_ne_zero h

end SignalProduct
