# S17: formal-context export for reconstruction

This packet uses neutral local identifiers for the exported constants. The
statement, arithmetic and order of composition below are the input. No
source, author intent, comparison or verdict is supplied.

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

Raw identity of sealed declaration context: 9dafa64c29c4df588b53473afc62733b7b768b675dfd8fc0068fb838c071033f.
Raw identity of implementation under consideration: 792b6b95557dc3ec299d72b4332e54949ab31a7ef0be7d66e740b65eb26844ba.
