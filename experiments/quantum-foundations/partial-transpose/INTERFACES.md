# Right partial transpose

```lean
import MixtureLayout

namespace FiniteTwirl
open Matrix FiniteChannel
open scoped ComplexOrder Kronecker

variable {d : Nat}

noncomputable def rightTranspose (d : ℕ) (X : Mat (d * d)) : Mat (d * d) :=
  Matrix.of fun p q =>
    let e : Fin d × Fin d ≃ Fin (d * d) := finProdFinEquiv
    X (e ((e.symm p).1, (e.symm q).2)) (e ((e.symm q).1, (e.symm p).2))

noncomputable def twinKet (d : ℕ) : Fin (d * d) → ℂ := fun p =>
  let e : Fin d × Fin d ≃ Fin (d * d) := finProdFinEquiv
  if (e.symm p).1 = (e.symm p).2 then 1 else 0

noncomputable def twinMatrix (d : ℕ) : Mat (d * d) :=
  vecMulVec (twinKet d) (star (twinKet d))

theorem transpose_product (A B : Mat d) :
    rightTranspose d (jointInput A B) = jointInput A Bᵀ

theorem product_mixture_ppt {X : Mat (d * d)} (h : ProductMixture X) :
    (rightTranspose d X).PosSemidef

theorem transpose_exchange (d : ℕ) :
    rightTranspose d (exchange d) = twinMatrix d

theorem transpose_pairing (X Y : Mat (d * d)) :
    (rightTranspose d X * Y).trace = (X * rightTranspose d Y).trace

theorem ppt_swap_test (X : Mat (d * d)) :
    star (twinKet d) ⬝ᵥ (rightTranspose d X *ᵥ twinKet d) = (exchange d * X).trace

theorem negative_swap {X : Mat (d * d)} (h : (exchange d * X).trace.re < 0) :
    ¬ (rightTranspose d X).PosSemidef ∧ ¬ ProductMixture X

theorem werner_ppt_iff (hd : 1 < d) {s : ℝ} (hs : s ∈ Set.Icc (-1 : ℝ) 1) :
    (rightTranspose d (werner d 1 (s : ℂ))).PosSemidef ↔ 0 ≤ s

end FiniteTwirl
```
