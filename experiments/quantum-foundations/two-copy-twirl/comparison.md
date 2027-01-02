# Two-copy twirl comparison

**Verdict.** The six statements and their blind decoding match all four
numbered requirements. The decoder records the correct interface hash.

This independent AI review compared the three files below and checked
definitions in `ChannelLayout.lean`, `TwirlLayout.lean` and
`CharacterLayout.lean`. It did not inspect implementation proofs or run Lean.

## Correspondence

Every group statement uses an ordinary unitary representation. The average
conjugates by $U_g$ on the left and $U_g^\dagger$ on the right. Both moments
use the unnormalized trace and divide once by $|G|$, counting each element
even when images coincide. The contract mentions the inherited orbit
condition in its introduction. None of its four requests requires an orbit
hypothesis or a new orbit equivalence, and the statements impose neither.

1. `dimension_average` equates $m_2$ to the complex dimension of the image,
   cast to a real number. For $d>0$, `gap_or_uniform` gives the stated
   disjunction. Uniformity means $T(X)=(\operatorname{tr}X/d)I$ for every
   matrix. Its image then has dimension one, so the alternatives are disjoint.
2. `pair_representation` supplies a unitary homomorphism $V$ with
   $m_2(V)=m_4(U)$. Inverting `finProdFinEquiv` on both axes gives the
   entry $(U_g)_{ik}(U_g)_{j\ell}$ at row $(i,j)$ and column $(k,\ell)$.
   Both factors use the same group element without conjugation.
3. The decoder's $S$ is the contract's $F$. Column $(i,j)$ has its one
   at row $(j,i)$. `exchange_commutes` applies to every complex matrix
   $A$, and `pair_dimension` gives $\dim_{\mathbb C}\operatorname{span}\{I,F\}=2$
   for $d>1$.
4. For $d>1$, `fourth_moment_test` gives $m_4\ge 2$. The outer equivalence
   identifies equality with the whole commutant being the span. The inner
   equivalence tests both inclusions for every complex matrix. Failure of
   equality gives $m_4\ge 3$.

At $d=0$ both moments vanish and only the image identity, tensor construction
and exchange identity apply. At $d=1$ both moments equal one, $F=I$ and the
average is uniform. The trivial group is allowed in every group statement.

## Reviewed inputs

| File | SHA-256 |
| --- | --- |
| `CONTRACT.md` | `f22f2436c7d191b7553a0306a4fc8f837b73b5cb3bf761d3d0bd464b087a6c9b` |
| `INTERFACES.md` | `f8ac84be3a121e4852f2afb4b030079eb16a4571f1123a76fcfba9d0a0f80bcc` |
| `decoded.md` | `06bed6b75de46493c3f1c7d120bee7a081bc024c6a0ee79b7451bfd80ee14c73` |
