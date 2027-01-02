import ExchangeTrace

namespace FiniteTwirl
open Matrix FiniteChannel

variable {d : Nat}

theorem reconstruct (hd : 1 < d) (Y : Mat (d * d)) :
    Y ∈ pairSpan d ↔ Y = werner d Y.trace (exchange d * Y).trace := by
  rw [pairSpan, Submodule.mem_span_pair]
  constructor
  · rintro ⟨a, b, rfl⟩
    obtain ⟨square, tr⟩ := exchange_laws d
    have nz : (d : ℂ) * ((d : ℂ) ^ 2 - 1) ≠ 0 := by
      refine mul_ne_zero (Nat.cast_ne_zero.mpr (by omega)) (sub_ne_zero.mpr ?_)
      exact_mod_cast (one_lt_pow₀ hd (by decide : (2 : ℕ) ≠ 0)).ne'
    simp only [werner, Matrix.mul_add, Matrix.mul_smul, Matrix.mul_one, square,
      trace_add, trace_smul, trace_one, Fintype.card_fin, Nat.cast_mul, tr, smul_eq_mul]
    apply congrArg₂ (· + ·) <;> congr 1 <;> symm <;> rw [div_eq_iff nz] <;> ring
  · intro h
    exact ⟨_, _, h.symm⟩

end FiniteTwirl
