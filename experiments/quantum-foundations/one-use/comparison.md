# Semantic comparison of the one-use problem

**Verdict.** The three statements in [the packet](INTERFACES.md) and
[the independent decoding](decoded.md) agree with [the contract](CONTRACT.md).
The algebraic extension keeps the two hypothesis weights complementary,
even outside the probability interval. I found no change in the hypotheses,
quantifiers or conclusions.

## Common setup

Both processes are complex-linear maps from square matrices of size $d$
to square matrices of size $f$. Complete positivity ranges over all finite
reference types. Trace preservation applies to every input matrix.
The strategy uses one fixed reference dimension $r$. The unused declaration
of $s$ introduces no parameter in the claims.

The same positive semidefinite input of trace one feeds either map.
System indices come first. Amplification applies the map to each system
block while keeping the reference indices fixed. Both readouts flatten
both output indices by the same product equivalence. A single effect $E$
of size $fr$ and its complement $I-E$ must both be positive semidefinite.
Acceptance selects the first map with weight $p$, and rejection selects
the second with weight $1-p$. Each term uses the real trace of the effect
times the corresponding output. The outcome set ranges over all such
inputs and effects.

For a unit vector $v$ on the joint input, the projector $vv^\dagger$
is unchanged by a global phase. Writing $\rho$ and $\sigma$ for its
two readouts, the score is $(1+\|p\rho-(1-p)\sigma\|_1)/2$.
The packet's `mass` takes the real trace of the matrix absolute value.
The factor of one half is applied once to the entire numerator.

## Claims and boundary cases

1. **Upper bounds.** Both maps must be completely positive and trace
   preserving, and $0\le p\le1$. For each real $b$, bounding every
   outcome by $b$ is equivalent to bounding the displayed score for
   every unit vector by $b$. If $d=0$ or $r=0$, both universal tests
   hold vacuously. Neither requires a maximum of an empty set.
2. **Attainment.** Under the same assumptions, only $d>0$ and $r>0$
   are added. There is no separate restriction on $f$. A single unit
   vector and idempotent effect attain that vector's score. Positivity
   makes the idempotent effect an orthogonal projection. The greatest
   element assertion includes membership and comparison with every
   mixed or pure input and every effect. Both physical claims include
   $p=0$ and $p=1$. At these endpoints the effects $0$ and $I$,
   respectively, always choose the certain hypothesis.
3. **Ensemble equality.** The ceiling $b$ bounds the entire outcome set.
   The two maps need only be complex-linear, and $p$ is any real number.
   For an arbitrary finite family, weights are nonnegative and sum to
   one. Every vector must be unit, including those of weight zero.
   The mixture attains $b$ exactly when every positive-weight component
   attains $b$ with the very same effect. This agrees with linearity
   in the input, since the mixture's shortfall is the weighted sum of
   nonnegative component shortfalls. There is no assumption that the
   ceiling is attained, the effect is projective or the vectors are
   orthogonal.

## Review record

`/root` wrote the source and formalized it. `/root/decode37` decoded the
packet, and `/root/compare37` compared the three texts. All three roles
used AI agents from the same model family. This review covers statement
meaning and the three linked definitions only. It does not assess proof
bodies, compilation or independent human verification.

| Input | SHA-256 |
| --- | --- |
| `CONTRACT.md` | `5a62d1a4dd3464f033dbcbd24f0ebc604581f6a3804060908c3ff3dba66c556f` |
| `INTERFACES.md` | `31ca65db7defdfa1d796ede3399aa5f24b6736e630f4ee20517684dbc2a73987` |
| `decoded.md` | `570ff23dc8f819cdeb5e6f2c3e72ddfc638fb573f3562432f6108828b06d0939` |
| `../channels/ChannelLayout.lean` | `4d1ba9c3e0ed22483225915f91f28f9bab2e972ee7692b7d0b08b84b39cf3802` |
| `../trace-distance/TestLayout.lean` | `2d422aeef6aa6168a18c4c063250e971602e3b6a96a7051850303d02225ec013` |
| `../channel-testing/TestChannelLayout.lean` | `be88e644e9a5f05a0f94b81990dc3420815568cc2b2b803e31babb5a6caa040d` |
