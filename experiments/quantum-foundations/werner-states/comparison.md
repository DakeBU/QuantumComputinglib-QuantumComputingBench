# Contract comparison

I read the frozen contract first, then compared the five interfaces and the independent decoding against it. I checked the definitions in `ChannelLayout.lean`, `DoubleLayout.lean` and `WernerLayout.lean`. Their SHA-256 digests match those in `decoded.md`. This AI review covers statement fidelity only. I did not inspect proof bodies or run Lean.

**Result.** All five statements agree with the contract and the decoding. I found no missing or extra hypotheses.

1. The swap and tensor square use the same ordering of basis pairs on both axes of complex $d^2\times d^2$ matrices. Swap self-adjointness and the expectation bound cover all natural $d$. The expectation requires only positive semidefiniteness and unnormalized trace one. It assumes no commutation with the swap. At $d=0$ trace one is impossible.
2. For $d>1$, the identity and swap coefficients have numerators $dt-s$ and $ds-t$ respectively, both over $d(d^2-1)$. Ordinary and swap traces recover arbitrary complex $t,s$ in that order. Positivity at $t=1$ is equivalent to $s$ being the complex image of a real in $[-1,1]$, including both endpoints. Hermiticity is never a separate premise.
3. Only the classification adds a finite group, a unitary representation and a fourth character moment of two averaged over the group. It retains $d>1$. For arbitrary $X$, the equivalence includes both density conditions and commutation with every simultaneous tensor square. Uniqueness quantifies over real parameters satisfying both interval membership and the matrix equality.

## SHA-256

```text
5321b7a666d8cab5329878dd3bf4864614f153bdb102cc6951308507ae5f572d  CONTRACT.md
f0804cc6662ff31327a63407bfd2194ba87cd47f6bd75020f4aaa95b22b20e37  INTERFACES.md
473a9fe93b066a012eaa8570a3475999868715c9e72827301c74ba2a3d9ff1c5  decoded.md
```
