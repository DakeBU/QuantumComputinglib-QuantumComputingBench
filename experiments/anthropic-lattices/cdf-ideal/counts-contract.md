# Audit question: how many gates does this exact emitter list?

Local derived result, not an upstream resource theorem. The contract below is for the **unoptimized primitive gate list** returned by the already fixed `LatticeCDF.circuit` (definition source SHA-256 `9dafa64c29c4df588b53473afc62733b7b768b675dfd8fc0068fb838c071033f`). Count every RY instruction, including a zero-angle rotation, and every CX; do not fold identities. Use natural subtraction. No ancilla/gate-cost equivalence for a hardware transpiler or a different supplier follows.

```lean
∀ (g : ℕ) (F : ℕ → ℚ),
  (circuit g F).ryCount = 2^g - 1 ∧
  (circuit g F).cxCount = 2 * (2^g - 1 - g)
```

Both binders are typing inputs. No monotonicity, positivity, exact-angle evaluator or resource bound is supplied as a premise: list shape does not depend on these facts. Width zero must yield zero of each instruction. Scope is exact **emitted logical counts** only; no lower bound on all CDF algorithms, bit-level cost, evaluator oracle, scheduled depth, routing or Hermite claim. Existing table-preparation counts are comparison evidence, not a proof about this emitter; reuse the compiler's own per-layer counts, wire-lift and operand-renaming theorems.
