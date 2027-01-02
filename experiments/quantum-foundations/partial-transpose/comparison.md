# Right partial transpose review

AI-only statement review. The contract, independent reading and seven literal theorem statements agree. I checked the referenced interface definitions and verified all four hashes in the reading. I inspected no proofs.

1. The product order agrees with `jointInput` and `exchange`. The index rule swaps only the second coordinates, giving the ordinary transpose of the second factor.
2. `ProductMixture` uses finite real nonnegative weights summing to one and positive semidefinite local factors of trace one. Every such mixture is PPT.
3. The diagonal indicator gives the unnormalized $\Omega$. Exchange maps to its outer product.
4. Partial transpose passes between the two arguments of the bilinear trace pairing for arbitrary complex matrices.
5. The quadratic form on $\Omega$ gives the full complex trace of exchange times the input.
6. A strictly negative real part excludes both PPT and product mixtures. No state assumptions enter. Statements 1–6 allow dimensions zero and one.
7. For $d>1$ and real $s\in[-1,1]$, `werner_ppt_iff` gives both directions with threshold $s\ge 0$. The decoded formula follows by setting the first Werner parameter to one. The Werner trace and exchange trace follow from the definition and exchange laws. The squared norm and outer product trace both equal $d$ by the diagonal indicator definition.

The PPT criterion has no group, design or separability premise. The imported separability equivalence has additional hypotheses. No general PPT converse is claimed.

## SHA-256

- CONTRACT.md `d33c71f1a5381e55e69113da5d6f51be74afaa7a7ca7e58c1f64bb1e5d0d1925`
- INTERFACES.md `69f7879b166a79b67b31174961d26422466c6af134c0964bf43e7a55d24af6ec`
- decoded.md `fbfeb2fe9cbe1ceac3d5d85909efac244f460b681188b3b8a7e8d3cd53a7d927`
