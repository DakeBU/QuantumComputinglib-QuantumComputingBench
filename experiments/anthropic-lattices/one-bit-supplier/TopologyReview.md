# One-bit supplier v1 · independent source review

**ACCEPT for source topology with the edge readings below.** Reviewer:
`onebit_topology`, [protocol §4](../../../docs/proof-digestion-protocol.md).
I reconstructed A–F and the pinned excerpt against the interface before
reading the proposal. No implementation, private rationale, build, proof
approval or publication review.

Input SHA-256 (UTF-8 LF):

- [Contract.md](Contract.md): `c59864d886588da04f724caf569fb74370b089b99973850138826f662716f267`
- [Statement.lean](Statement.lean): `f2cc052f48c0585aa69cf89c1cd90af0471858b94ebf9c20e965290f4bc8801a` (matches seal)
- [Topology.md](Topology.md): `8c8a40c450d6af31b0adb5de9fa1decdc31cab2404fde250c8fba59362078bdd`
- Contract D, `487d55985d80f85f6b749248c513ec43eae38336:lattices/proof/QL/Quantum/Built/Prepare/Grover.lean`,
  lines 340–358 inclusive with final LF: `5c101ecbae7fd3421a12c2d07ddd17f600cd9778b6803f974aad0e089c928a11`

Recomputed target SHA-256, replacing each initial `#check ` by `∀ g : ℕ, `
and retaining the parenthesized body verbatim through its last `)` (no LF):

- `window_ok` `16483bd55a270cb8946c1ff9957bc2c34c269257829f089f5ae91a3525e497d2`
- `cdf_ok` `d5ced6941453c9fbf400600d5d600c3ed3dfd6be8f422db90e76465cf6272d5d`
- `column` `13b16651f428581d7d2f5d23a7e5dcb038180e734b31b618c327763e0c51b070`
- `resources` `11e2c855df26d24defabf425ee7337934641f8554d8672ed1a103487230856be`

## Backward coverage and required bridges

- **A → B.** Width, unrestricted natural index and basis word are SOURCE;
  carrier and scalar conventions are TYPING. No extra premise. For parent
  width W, child widths are (W,W) for even r and (2W,0) otherwise, with
  doubled denominator. This includes W=0 without conditioning. Within-pair
  adjacency uses the shared cut; across pairs it uses doubled old adjacency.
  Preserve the leftmost zero and saturated tail to derive normalized,
  monotone F. Empty word has mass one; width two gives (1,1,2,0)/4.
- **B + E → C.** “Prepend” only in little-endian digit order: append s
  chronologically, index 2r+s. Lift preserves earlier wires with a fresh
  zero; chronological wire k becomes public g−1−k, hence adjacent CX,
  no SWAP. Require the compiler's actual four-gate expansion in E order:
  for R = RY(π/4), control zero gives R², one gives XRXR = I. Preserve
  controls coherently; multiply the nonnegative square root of parent
  mass by the corresponding first column. This fixes complex phase,
  with no workspace, garbage, measurement, postselection or oracle.
- **B + local adapter → C.** Lines 340–342 define bisection; 346–354
  use additive splits, monotonicity for nonnegativity, positive total
  and the cited ideal halving action. Here the total is one. Match numeric
  indices, not an implicit identification of carriers. The excerpt does
  not certify local gates or comparator counts. Exclusions 344 and 356–358
  stand; intake and task links are context only.
- **Join.** D OR E suffices for preparation of the target state; the
  sealed `column` needs E AND D for the comparison. No equality of
  unreachable angles or other columns. **E → F** independently: empty
  list at zero, else one RY then g−1 four-gate stages; require count
  preservation under lift/rename, depth ≤ list length and zero calls.
  **B → F** gives g+1 endpoint bits and one ancestor per level, not a
  stored producer, runtime or synthesis bound.

No uncovered in-scope region after these clarifications. Gate expansion,
index transport and cost accounting remain proof obligations, not binders.
Retain the proposal's downstream SOURCE_GAPs; no generic oracle, finite-bit
compiler or Gaussian conclusion follows.
