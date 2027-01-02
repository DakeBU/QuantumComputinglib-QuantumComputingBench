# Comparison with the public questions

The independent decoding agrees with both formal roots and their intermediate
claims. The proposed views preserve the public splits. LA010 needs the matrix
orientation stated explicitly to avoid a misleading reading of the question.

| Public core | Split | Original contract hash in `qcb-current-lean433-v1` |
| --- | --- | --- |
| `qcb-core-la-009` | train | `70f6fc38a3ef7adf46d888970c917a21c7ca952710fa868a9045e5072e0bc9bf` |
| `qcb-core-la-010` | dev | `6961857bbd9bce35efff6bde34f2f53f947d50b32aee022526fac75b195c149c` |

## LA009

Part (a) has only the real Gram hypothesis. Giving the injection here would
let counting alone establish the dimension bound. Part (b) applies to every
injection independently of the matrix. The forward and reverse directions
of the spare-position criterion cover the public “exactly when” request.
Equal sizes force surjectivity even for two empty sets. The intermediate
vacancy count $N-r$ supplies the requested counting argument, but a proof
of the root can bypass it. Check for explicit counting in the prose.

## LA010

In the decoding's notation, $A$ has orthonormal rows. Simply appending zero
columns to this row layout preserves $AA^\top$. The reviewer's claim concerns
the **physical** matrix $P$ with output rows indexed by both bit and bond.
That layout transposes the real core and fills unused coordinates with zeros.
The question's phrase “destroys” should be read as failure of a guarantee
on physical output rows. Even before padding, $A^\top$ need not have
orthonormal rows.

For both ranks bounded by $B$, $Q=PE$ keeps the active input columns.
The identity $Q^\dagger Q=I_\ell$ suffices for mass preservation since
$P(Ev)=Qv$. For real $v$, transposing this output gives $v^\top A$ with
zeros inserted at every inactive bond for each bit. Complex boundaries
strengthen that case.
The intermediate embedding equality alone needs only $\ell\le B$.

The witness clause fixes $\ell=r=1$ and $B=2$ and refutes $PP^\dagger=I_4$
for the same padding operation. The universal claims therefore apply to the
witness as well. Real entries make transpose and adjoint agree here. Lean
asks for existence at these sizes. The public response should display an
example, which may use other sizes, and explain why the output row identity
is unnecessary. Root acceptance alone cannot check that explanation or
require displayed entries.

## Review scope

An AI reviewer compared the packets and blind decoding with the public
questions, assumptions and conventions, the local contract, the relevant
core and padding definitions and the prior coverage review. This comparison
was informed by that review. It used no proof bodies or reference answers.
Prior training exposure to strict counting and the unpadded isometry limits
transfer claims. Keep the LA010 witness out of training. This review
provides no Lean replay, human sign-off or admission decision.

| Reviewed file | SHA-256 |
| --- | --- |
| `CONTRACT.md` | `8ffe4e9bdb2763738dfe944cb34eff3bb10915120cd94c02ac6cd48a1d4be036` |
| `train/obligations.json` | `513bc8ba653bcb8f1bad146d0992c9a28bf402dee2de05bad4f2dd3037a0cf9f` |
| `dev/obligations.json` | `d40ab882db6d576f3e9b151213a404dcee90ab6401f8c7bf03e9fc2e8edaa1c5` |
| `decoded.md` | `1214b14cd1361d2cfe804a9869bef8d559d4ff71f060807be4f2620b5cf9b0be` |
