import NormTransport

/-! Leakage out of the selected signal sector and coherent return. -/

namespace SignalProduct
open Matrix QITInstrument QuantumBlockEncoding.BlockEncodingClassics
open scoped Matrix.Norms.L2Operator

variable {s d : Nat}

noncomputable def columns (U : Matrix (Fin (s*d)) (Fin (s*d)) ℂ) (a : Fin s) :
    Matrix (Fin (s*d)) (Fin d) ℂ :=
  Matrix.of fun i j => U i (productIndex a j)

noncomputable def leakage (U : Matrix (Fin (s*d)) (Fin (s*d)) ℂ) (a : Fin s) :
    Matrix (Fin (s*d)) (Fin d) ℂ :=
  columns U a - columns 1 a * signalKraus U a a

theorem selected_one (a : Fin s) :
    signalKraus (1 : Matrix (Fin (s*d)) (Fin (s*d)) ℂ) a a = 1 := by
  have hi : Function.Injective (productIndex (system := d) a) := by
    intro i j h
    exact Fin.ext (Nat.add_left_cancel (congrArg Fin.val h))
  ext i j
  simp only [signalKraus, Matrix.of_apply, Matrix.one_apply, hi.eq_iff]

theorem selected_adjoint (U : Matrix (Fin (s*d)) (Fin (s*d)) ℂ) (a : Fin s) :
    signalKraus Uᴴ a a = (signalKraus U a a)ᴴ := rfl

private theorem gram (U V : Matrix (Fin (s*d)) (Fin (s*d)) ℂ) (a : Fin s) :
    (columns U a)ᴴ * columns V a = signalKraus (Uᴴ * V) a a := by
  ext i j
  rfl

theorem leakage_gram (U V : Matrix (Fin (s*d)) (Fin (s*d)) ℂ) (a : Fin s) :
    (leakage U a)ᴴ * leakage V a =
      signalKraus (Uᴴ * V) a a - (signalKraus U a a)ᴴ * signalKraus V a a := by
  let J : Matrix (Fin (s*d)) (Fin d) ℂ := columns 1 a
  have hJ : Jᴴ * J = 1 := by rw [show J = columns 1 a by rfl, gram, conjTranspose_one,
    Matrix.one_mul, selected_one]
  have hU : (columns U a)ᴴ * J = (signalKraus U a a)ᴴ := by
    rw [show J = columns 1 a by rfl, gram, Matrix.mul_one, selected_adjoint]
  have hV : Jᴴ * columns V a = signalKraus V a a := by
    rw [show J = columns 1 a by rfl, gram, conjTranspose_one, Matrix.one_mul]
  have hzero : Jᴴ * leakage V a = 0 := by
    change Jᴴ * (columns V a - J * signalKraus V a a) = 0
    rw [Matrix.mul_sub, ← Matrix.mul_assoc, hJ, Matrix.one_mul, hV, sub_self]
  change (columns U a - J * signalKraus U a a)ᴴ * leakage V a = _
  rw [conjTranspose_sub, Matrix.sub_mul, conjTranspose_mul, Matrix.mul_assoc, hzero,
    Matrix.mul_zero, sub_zero]
  change (columns U a)ᴴ * (columns V a - J * signalKraus V a a) = _
  rw [Matrix.mul_sub, ← Matrix.mul_assoc, hU, gram]

/-- The exact criterion allows cancellation between different rejected sectors. -/
theorem shared_iff (U V : Matrix (Fin (s*d)) (Fin (s*d)) ℂ) (a : Fin s) :
    signalKraus (U * V) a a = signalKraus U a a * signalKraus V a a ↔
    (leakage Uᴴ a)ᴴ * leakage V a = 0 := by
  rw [leakage_gram, selected_adjoint, conjTranspose_conjTranspose,
    conjTranspose_conjTranspose, sub_eq_zero]

end SignalProduct
