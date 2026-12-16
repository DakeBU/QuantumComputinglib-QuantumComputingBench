# R24: anonymous interface packet

Identifiers in these five interfaces are neutral aliases. The argument ordering and primitive operations are unchanged.

* `B n = Fin n → Fin 2`. `idx₀(x)=0`; on width `n+1`, `idx(x)=x(0).val+2*idx(i ↦ x(i.succ))`.
  `rev x` maps `i ↦ x(i.rev)`, where `i.rev.val=n-1-i.val`.
* `I(F,d,r) = F((r+1)*2^d)-F(r*2^d)` in the rationals. Inputs to F are naturals.
* For width parameter g, level b, and x:B b, set
  `d=g-(b+1)` in naturals, `r=idx(rev x)`,
  `p=I(F,d,2*r+1)/I(F,d+1,r)` in rationals (division by zero is zero).
  `a(g,F,b,x)` is the exact real angle `2*Real.arcsin(Real.sqrt((p:ℝ)))`.
* `T(0,a)=[]`. `T(b+1,a)` lifts the earlier list to the first b wires and appends the existing compiler's exact uniformly controlled standard RY, using those b wires as controls, wire b as target, and table `a(b,·)`. On target |0⟩ its column is (cos(angle/2),sin(angle/2)). List order is chronological.
* `C(g,F)` replaces **each operand of every instruction** of `T(g,a(g,F))` by the reversal permutation of the g wires. `eval` is the complex matrix of the primitive list; arguments after the circuit are row then column. The type of the circuit has exactly g wires; there are no additional circuit fields.

```text
∀ (g : ℕ) (F : ℕ → ℚ), Monotone F → F 0 < F (2^g) →
  ∀ x : B g, let j := idx x
    eval (C(g,F)) x (fun _ => 0) =
        ((Real.sqrt (((F (j+1) - F j) / (F (2^g) - F 0) : ℚ) : ℝ)) : ℂ)
```

`ryCount` and `cxCount` traverse the chronological primitive instruction list and count instructions with the corresponding tag, regardless of operands or angle. Natural subtraction saturates at zero. In the compiler, the width-zero control table emits one RY and no CNOT. A successor control table emits two lower-control circuits and two CNOT instructions. Lifting and renaming do not change instruction tags.

```text
∀ (g : ℕ) (F : ℕ → ℚ),
  ryCount(C(g,F)) = 2^g - 1 ∧ cxCount(C(g,F)) = 2 * (2^g - 1 - g)
```

Opaque module byte identity: a1d8e9069b09a9a58e25155b6dda0024d64afe7ecb300e9f54663c441a078be5. These statements and definitions, not a source text or proof transcript, are the subject of reconstruction.
