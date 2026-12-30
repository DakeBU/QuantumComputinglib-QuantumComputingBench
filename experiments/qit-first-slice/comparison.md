# Independent semantic comparison

Actor `/root/comparison25`

**Verdict.** The decoding accurately captures both interfaces. They verify two properties of the matrix constructed from a unit vector in finite complex coordinates. This is a faithful, limited consequence of the cited material. Neither statement proves that every pure density matrix admits such a representation.

## Source and direction

I inspected the rendered pages of Felix Leditzky, [Representation-theoretic methods in quantum information theory](https://www.felixleditzky.info/teaching/FT25/math595-repth-qit.pdf), 10 April 2026, §2.1. Three passages in one source play distinct roles.

- Printed page 3 (PDF index 2), Definition 2.1, gives the positivity and trace conditions for a density operator on a complex Hilbert space.
- On the same page, Eq. (2.4) specializes to $\mathbb C^d$ with conjugation in the first slot.
- Printed page 4 (PDF index 3), the paragraph immediately before Definition 2.3, defines purity by extremality. It starts with a pure density matrix and asserts rank one and the existence of a unit vector giving its projector representation. The representation occurs in prose outside Definition 2.3.

The packet starts with the vector. The two conclusions follow by evaluating its outer product. The passages supply the ingredients for this calculation without stating the two interfaces together as a theorem.

## Hypotheses and conclusions

For every natural $d$ and every $\psi$ indexed by `Fin d` with complex entries, the separate hypothesis is $\psi^*\psi=1$. The explicit star conjugates once in the bilinear dot product. Using zero-based indices preserves the sum in Eq. (2.4). The matrix has entries $P_{ij}=\psi_i\overline{\psi_j}$.

- `pureState_density` gives precisely the density conditions for this $P$. It is Hermitian by inspection, and $x^*Px=|\psi^*x|^2$ lies on the nonnegative real axis for every $x$. Its trace equals $\psi^*\psi=1$. Only the forward normalization implication is asserted.
- `pureState_projector` gives $P^2=\psi(\psi^*\psi)\psi^*=P$. Idempotence is the entire stated conclusion. The formula $Px=\psi(\psi^*x)$ and $P\psi=\psi$ explain the rank-one range, and Hermiticity gives orthogonality. These are mathematical interpretations of the construction.

For $d=0$ the premise is impossible. For $d=1$ the matrix is $[1]$, and for $d>1$ it annihilates a nonzero orthogonal complement. Neither interface asserts extremality, a converse, uniqueness, or a result for general Hilbert spaces. This comparison covers statement semantics only. I did not inspect proofs or run Lean.

## Input integrity

| Input | SHA-256 | Status |
| --- | --- | --- |
| `FORMAL_PACKET.md` | `71f054a3d0454923333ae4714288bc766d9018c8442421043d2fc1615df4f4c3` | Computed |
| Independent decoding | `b1eb537c3b8d0ad43ac5b43471fb80cdc52a12cf2611f34510317e3a19bcce0f` | Computed |
| Leditzky PDF | `90784b02b568b8c7bb6a1ec20588d801541d047779333bd2b2b8e63749dc0fe3` | Historical checksum supplied for reference. The page viewer did not expose the PDF bytes for verification. |
