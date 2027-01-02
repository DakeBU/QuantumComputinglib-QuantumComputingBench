import MixtureLayout

namespace FiniteTwirl
open Matrix FiniteChannel
open scoped ComplexOrder

variable {d : Nat}

theorem mixture_witness {X : Mat (d * d)} (h : ProductMixture X) :
    0 ≤ (exchange d * X).trace.re := by
  obtain ⟨n, w, A, B, hw, _, hstate, rfl⟩ := h
  rw [Matrix.mul_sum, Matrix.trace_sum, Complex.re_sum]
  refine Finset.sum_nonneg fun i _ => ?_
  rw [Matrix.mul_smul, Matrix.trace_smul, smul_eq_mul, (product_readout _ _).2,
    Complex.re_ofReal_mul]
  exact mul_nonneg (hw i) (StateTesting.gain_nonneg (hstate i).1 (hstate i).2.2.1)

end FiniteTwirl
