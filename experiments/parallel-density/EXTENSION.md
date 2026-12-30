# Further local question

This separate application was fixed after the density identity and before
the column completion proof. It is outside the three reconstructed source
interfaces. It combines existing finite purification results.

For fixed dimensions and a selected pair `z`, characterize the possible
selected blocks of the same-preparation swap construction. The input
matrix is arbitrary. Neither a preparation nor positivity is assumed on
the right except for the three explicit density and rank conditions below.

```lean
theorem realizable_iff {d r : Nat} (z : Fin d × Fin r) (ρ : Sq d) :
    (∃ P : Prep d r, P ∈ Matrix.unitaryGroup _ ℂ ∧
      signalKraus (sandwich P P) (slot z) (slot z) = ρ) ↔
    ρ.PosSemidef ∧ ρ.trace = 1 ∧ ρ.rank ≤ r
```

Necessity follows from the marginal theorem and finite rank bound.
Sufficiency must give an actual square unitary matrix with its indicated
column equal to the desired purification. A vector alone does not close
this implication. Reuse purifications of a one-dimensional state for this
completion. The bound need not apply to other block encodings of the same
matrix. There is no claim about an efficient gate implementation.
