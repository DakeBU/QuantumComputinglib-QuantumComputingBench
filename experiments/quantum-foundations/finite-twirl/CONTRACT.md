# Finite unitary averaging and the size of an irreducible action

Experimental Part III question, frozen 2027-01-02. Take a finite group
$G$ and a multiplicative representation $U$ by square complex matrices
of size $d$. It preserves the identity. Assume $U_g^\dagger U_g=I$
for every group element. Use the uniform conjugation average

$$
T(X)=|G|^{-1}\sum_{g\in G} U_g X U_g^\dagger.
$$

Prove the following claims with the [finite-channel conventions](../channels/CONTRACT.md).

1. The average is completely positive and trace preserving, and has a
   Kraus family with one slot for every group element.
2. It is idempotent. A matrix is fixed exactly when it commutes with
   every representing matrix. In particular this describes the image.

For the remaining claims take $d>0$.

3. The average sends every matrix $X$ to $\operatorname{tr}(X)I/d$
   exactly when the orbit of every nonzero complex vector spans the
   whole space.
4. For any complex-linear map acting by that trace formula, determine
   all possible Kraus list lengths. They must be exactly the integers
   $r\ge d^2$, allowing zero padding.
5. Deduce $|G|\ge d^2$ when every nonzero vector has spanning orbit.

The dimension and finite index types are structural. The group,
homomorphism and unitarity are problem data. No faithfulness, prior
decomposition, normalization witness, Schur lemma, channel evidence,
rank bound or positivity assumption on the test matrix is supplied.
The trace formula and orbit span are literal predicates. This question
does not include projective representations, Haar integration or a
claim that the group bound is the best possible for ordinary groups.
