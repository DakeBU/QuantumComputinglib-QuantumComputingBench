# Finite twirl semantic comparison

**Verdict.** All five decoded statements match the contract and the public interfaces. The average uses the uniform weight, the stated conjugation order and an identity-preserving representation. Unitarity is the given left Gram equation.

1. **Channel — match.** Complete positivity covers every finite reference space. Trace preservation holds on all complex matrices. A family indexed by `Fin |G|` gives one slot per group element by reindexing. The claim specifies the length and action, without prescribing individual operators.
2. **Projection — match.** Idempotence and the fixed-point equivalence imply the image description. Every output is fixed, and each fixed matrix is its own preimage. Both this and the channel claim include dimension zero.
3. **Orbit criterion — match.** For positive dimension the equivalence uses the ordinary trace divided by $d$ on every matrix and the complex span of the orbit of every nonzero vector.
4. **Kraus lengths — match.** For any complex-linear map with that formula in positive dimension, a length $r$ is possible exactly when $r \ge d^2$. The quantifier includes zero and all larger lengths, permits zero padding and requires no group data.
5. **Group order — match.** In positive dimension the spanning condition yields $d^2 \le |G|$ without a faithfulness assumption or a claim of sharpness.

## Scope and provenance

AI `/root` formalized the statements, AI `/root/decode42` decoded them and AI `/root/compare42` compared them. All three agents share one model family. This review compares statement meanings using the linked channel conventions. It provides no proof audit, independent model review or human validation.

## SHA-256 of the reviewed inputs

```text
a1e38b630992cf0d9fdde3dda4f0d7c31a94bcdca78def251b6c6c463621e248  CONTRACT.md
7293bb5514e027f5b3d783958a53cb8a3d56b77feb838594a2fd70432f198049  INTERFACES.md
a8da45de8fe3cd5c1ef6d7739f5be2469bf4583e998702ef9ce648a495e7a9f2  decoded.md
```
