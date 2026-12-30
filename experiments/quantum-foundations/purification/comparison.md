# Independent semantic comparison

**Actor** `/root/qitcompare26`

**Verdict** The decoding accurately represents the interface. The three declarations recover the cited finite-dimensional statements in orthonormal coordinates, with stronger quantification in several places. This review concerns mathematical meaning only. It does not certify Lean proofs or compilation.

I inspected rendered pages 6 and 10 of Felix Leditzky, [*Representation-theoretic methods in quantum information theory*](https://www.felixleditzky.info/teaching/FT25/math595-repth-qit.pdf), 10 April 2026. I independently hashed the downloaded PDF and confirmed the supplied historical digest.

| Input | Verified SHA-256 |
| --- | --- |
| `INTERFACES.md` | `49789a109dce6b6f02df8ec6d15c4700d2093b54065ac6ef2ab93339bcb0673a` |
| `decoding.md` | `2c9ad70d166107e6030df44ce59a8a4180c290edac9b1788720848886dfb32ad` |
| PDF | `90784b02b568b8c7bb6a1ec20588d801541d047779333bd2b2b8e63749dc0fe3` |

## Partial trace, page 6, equations (2.14) and (2.15)

The second-factor contraction in (2.15) gives exactly `traceRight` in the standard basis. Its entries sum \(X_{(i,k),(j,k)}\) over \(k\). The interface does not separately assert invariance under changes of orthonormal basis. In `characterize`, every complex test \(M\) acts on the first factor as in (2.14), with no adjoint or trace normalization. Taking \(M=E_{ji}\) recovers entry \(ij\), accounting for uniqueness and the converse. The equivalence covers arbitrary complex matrices, extending the state formulation consistently with the linear map described on page 6.

## Purification, page 10, Definition 2.10 and Proposition 2.11(i)

The unit vector represents a pure state via its outer product. For amplitude matrix \(C_{ik}=\psi(i,k)\), its marginal is \(CC^*\), and its squared norm is the marginal trace. This agrees with Definition 2.10. The notes assume a mixed state. The positive semidefinite trace-one hypothesis in `purification_iff` includes pure states too.

Part (i) states existence with an ancillary dimension at least the rank. Its proof constructs a witness at the rank using the positive spectrum. Zero padding gives every larger prescribed dimension. The interface also asserts necessity for every prescribed dimension \(r\), since \(\operatorname{rank}(CC^*)\leq\operatorname{rank} C\leq r\). The printed proof does not supply this converse.

## Isometry, page 10, Proposition 2.11(ii)

Applying one complex-linear isometry \(V\) to every row viewed as an ancilla column is precisely \(\phi=(I_A\otimes V)\psi\). The direction \(r\leq s\) and the whole-domain requirement agree. Surjectivity follows for equal dimensions only. The source refers to Schmidt decomposition and Exercise 2.5 for the proof. The interface extends the claim to all equal marginals of vector outer products, including unnormalized and zero vectors. Equality gives identical row Gram matrices, so the span isometry extends by orthonormal completion when \(r\leq s\).

The decoding's empty-index cases are consistent extensions. In particular, dimension zero admits no trace-one state, and a zero-dimensional ancilla cannot purify one.
