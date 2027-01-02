import WernerTest

namespace FiniteTwirl
open Matrix FiniteChannel
open scoped ComplexOrder

variable {G : Type} [Group G] [Fintype G] {d : Nat}

theorem exchange_adjoint (d : Nat) : (exchange d)ᴴ = exchange d := by
  ext i j
  simp only [conjTranspose_apply, exchange, Matrix.of_apply, apply_ite (star : ℂ → ℂ),
    star_one, star_zero]
  have flip (a b : Fin d × Fin d) : a = b.swap ↔ b = a.swap := by
    rw [← Prod.swap_eq_iff_eq_swap, eq_comm]
  simp only [flip]

theorem swap_expectation {X : Mat (d * d)} (hp : X.PosSemidef) (ht : X.trace = 1) :
    ∃ s : ℝ, s ∈ Set.Icc (-1 : ℝ) 1 ∧ (exchange d * X).trace = (s : ℂ) := by
  let F := exchange d
  have adj : Fᴴ = F := exchange_adjoint d
  have sq : F * F = 1 := (exchange_laws d).1
  have hi := (hp.mul_mul_conjTranspose_same (1 + F)).trace_nonneg
  have lo := (hp.mul_mul_conjTranspose_same (1 - F)).trace_nonneg
  rw [trace_mul_cycle, conjTranspose_add, conjTranspose_one, adj, Matrix.add_mul,
      Matrix.mul_add F, sq, Matrix.one_mul, Matrix.mul_one, Matrix.add_mul,
      Matrix.add_mul, Matrix.add_mul, Matrix.one_mul, trace_add, trace_add,
      trace_add, ht] at hi
  rw [trace_mul_cycle, conjTranspose_sub, conjTranspose_one, adj, Matrix.sub_mul,
      Matrix.mul_sub F, sq, Matrix.one_mul, Matrix.mul_one, Matrix.sub_mul,
      Matrix.sub_mul, Matrix.sub_mul, Matrix.one_mul, trace_sub, trace_sub,
      trace_sub, ht] at lo
  rw [Complex.nonneg_iff] at hi lo
  simp only [Complex.add_re, Complex.add_im, Complex.sub_re, Complex.sub_im,
    Complex.one_re, Complex.one_im] at hi lo
  refine ⟨(F * X).trace.re, ⟨by linarith [hi.1], by linarith [lo.1]⟩, ?_⟩
  change (F * X).trace = _
  exact Complex.ext rfl (by rw [Complex.ofReal_im]; linarith [hi.2])

end FiniteTwirl
