# Five existing cores after course v7

This is the [next coverage review requested by v7](../COURSE_V7.md).
It contains solution information for maintainers. Keep it out of task
inputs, training exports and model sessions. All five targets already
have canonical natural-language identities. They have four split groups.
Preserve every core, family and split. No new course version, formal
admission, training assignment or measured score follows from this review.

| Core | Current split | Proposed use | Evidence still needed for a formal companion |
| --- | --- | --- | --- |
| LA008 | Dev | Short bridge and quantifier warm-up | Bundle the amplitude identity **and** the equivalence with the same branch. Record the direct library shortcut. |
| LA009 | Train | First construction priority | Separate the dimension argument from the placement argument. Include the equality case. |
| LA010 | Dev | Second construction priority | Exhibit both physical bits, prove active mass preservation and refute the full row claim on the same matrix. |
| LA015 | Public test | Exposed operator-norm control | Require the scalar identity, its bound and spectator invariance. Disclose the exact existing theorem. |
| LA016 | Public test | Joint phase diagnostic with LA015 | Require an observable interference consequence and isolated probability equality as well as the norm. |

The priorities favor obligations that the currently cited theorems leave
open. They do not reassign the dev or public-test items to training.
In particular the LA009 training view must not embed the dev LA010
witness. Nothing here establishes unseen-family transfer.

## Reproduce the comparison

Use a full Git checkout, Python 3.11+ and the current benchmark dependencies.
Run from the repository root.

~~~sh
D=benchmarks/quantumcomputingbench/tracks/lean/next-coverage
python -B "$D/checkpoint.py"
python -B "$D/checkpoint.py" --focus qcb-core-la-010
python -B "$D/checkpoint.py" --json
python -B -m unittest discover -s "$D" -v
~~~

The [audit](checkpoint.py) loads the qualified `qcb-current-lean433-v1`
reader. It binds the five full public item digests and contract hashes,
the 198 active and 15 withheld core inventory through the catalog, and
the v7 course. All 29 task hashes change between the historical course
and the qualified runtime projection. Both plans are pinned. Replacing
only those hashes reproduces the projection. No such substitution is
allowed for a mathematical contract.

For each distinct target or support declaration, the program locates the
graph line in revision `86b9e677` and the declaration by name in the
checkout. It checks the entire current module against runtime revision
`32a5cc29`, compares historical and current declaration headers literally
and binds both source digests. Six of 14 declaration starts moved by
three lines, one in `RealIsometryCompletion` and five in
`TensorTrainCanonical`. A file or line mismatch alone would be an
unreliable test for a changed mathematical statement. This limited
header reader handles the reviewed declarations only. It cannot verify
dependencies, elaborate types or replay proofs.

The exposure scan uses all 15 public Lean proposals, all 58 public
non-Lean proposals (including same-core views), public workbook transfer
records, public learning probes and the public v2/v3 assessment indexes.
The sparse assessment only exposes a source group and training profile
for this check. It supplies no exact public parent index here. The public
metadata yield **no exact parent among these five**. No sealed payload was
inspected. A shared declaration is a reason to compare, never sufficient
evidence of equivalence. Two curated LA016 connections (W1 and the BE112 pair) are
marked separately as mechanism matches in the audit. A changed
inbox or course requires a fresh review before updating the digest.

## LA008 · projection and action

Use a fixed clean signal $s$, system dimension $d$ and
$f(s,j)=sd+j$. With $e$ the ordinary basis, the entry at clean output
$i$ is

$$
(Ue_{f(s,j)})_{f(s,i)}=\sum_x U_{f(s,i),x}\,[x=f(s,j)]
=U_{f(s,i),f(s,j)}.
$$

This is the projected block entry. Substitution in either direction for
every $i,j$ proves the iff. Neither an adjoint nor a normalized rejected
component is needed. Lean assumes `[NonAssocSemiring α]`. For zero system dimension
the entry requirements are vacuous. The clean signal need not be zero.

**Formal boundary.** [ConcreteSemantics.applyVec_basisKet](../../../../../QuantumBlockEncoding/ConcreteSemantics.lean) is the
selection step. The exact bridge and `pointwiseProjection_iff_cleanBasisAction`
already exist. Requiring just the iff can hide the requested intermediate
identity. Test against a nonzero signal and a nonsymmetric block so that
transposition, wire reversal and reading only the first column can fail.

**Exposure.** BE005 states this bridge and adds extension by linearity.
The nl-v12 registry marks it duplicate with reviewer alias LA008 and the
queue records a rejection despite the pending queue label. It is outside
both the active and withheld populations. BE003, BE010 and LA007 share
anchors. Earlier v7 LA004 and LA007 expose the indexing and column
arguments. The BE109 v2 pair starting `181e217a` exposes the bridge in
public metadata. The approximate-block proposal `bf862ffc` shares an
anchor while addressing another output guarantee.

## LA009 · two sources of dimension information

First quantify over $N,r$ and real $V$ **without any placement**.
If $V^\top V=I_r$, then $Vx=0$ implies $x=V^\top Vx=0$.
Thus $\mathrm{rank}(V)=r\le N$. Equivalently use orthonormal-column
independence. Next quantify separately over injections
$e:\mathrm{Fin}(r)\hookrightarrow\mathrm{Fin}(N)$. The image has
cardinality $r$, hence the complement has size $N-r$. It is nonempty
exactly for $r<N$. When $r=N$, including zero, every such injection
is surjective. When $r=0<N$, every position is available.

**Formal boundary.** If the first implication is given $e$, a proof
can ignore the Gram hypothesis entirely. Likewise the target anchor
[RealIsometryCompletion.exists_specialOrthogonal_completion](../../../../../QuantumBlockEncoding/RealIsometryCompletion.lean) already
assumes $r<N$, and even the orthogonal completion support assumes $e$.
Neither is the first implication. The unused-column argument appears
inside the former proof. Determinant repair is a downstream use. The
absence of a spare does not preclude a special orthogonal completion
for a particular full basis. At $N=r=1$, $[1]$ admits such a
completion and $[-1]$ forbids one.

**Exposure.** The train LA006 reference `la006_unused` supplies the
strict counting step. LA006 and LA011 share the split group with LA009.
LA005 shares an anchor. Preserve the dimension argument and the reverse
implication as distinct checks. A proof of nonsurjectivity assuming
strictness alone misses both.

## LA010 · keeping the bit and the two matrix orientations

Start with real $A$ of shape $\ell\times(2r)$, $AA^\top=I_\ell$.
Use $\ell,r\le B$. Write $E$ for the inclusion of $\ell$ active columns
in $B$, and $P$ for the embedding of $(x,b)$ into the bit and bond
register of size $2B$, preserving the bit $x$. The complex clean-column
matrix is $C=P A^\top E^\dagger$ after complexification.
Consequently $(CE)^\dagger CE=I_\ell$ and $C^\dagger C=EE^\dagger$.
For a row boundary $v$, the output $vAP^\dagger$ has the same squared
norm because $P^\dagger P=I$ and $AA^\top=I$. Only active inputs are
needed. Padding the columns of the original row layout itself preserves
that layout's row identity. It is $CC^\dagger$ on the physical outputs
that generally fails to be identity.

For $\ell=r=1,B=2$ and $A=(1,0)$ the four rows in order
$(0,0),(0,1),(1,0),(1,1)$ are $(1,0),(0,0),(0,0),(0,0)$.
The two Grams are $\mathrm{diag}(1,0)$ on inputs and
$\mathrm{diag}(1,0,0,0)$ on outputs. The scalar fixed-bit example in
the public answer is a useful slice. Keeping both bits avoids confusing
a slice with the whole isometry. For example $A=(3/5,4/5)$ needs both
bits to reach unit mass.

**Formal boundary.** [TensorTrainCanonical.paddedCore_active_isometry](../../../../../QuantumBlockEncoding/TensorTrainCanonical.lean)
has both size hypotheses. `paddedCore_inactive_output` is a zero-entry
claim requiring only the out-of-rank bond condition. Supply the active
restriction, general mass calculation and explicit counterexample
together. A completed unitary has free columns. Requiring it to agree
on the inactive zero columns would invalidate the task.

**Exposure.** SP009 train uses `sp009_isometry` to supply
`complexCore_isometry` before padding. Five public learning probes share
that mechanism. The dev assessment should distinguish this step from
the padded output counterexample.

## LA015 and LA016 · one norm theorem, two requests

With the stated half-angle convention put $D=R(a)-R(b)$. Expansion
gives $D^\dagger D=2I-R(a-b)-R(b-a)=4\sin^2((a-b)/4)I$.
Alternatively factor $D=2\sin((a-b)/4)R((a+b)/2+\pi)$.
Both routes give $2|\sin((a-b)/4)|\le |a-b|/2$ for the induced
Euclidean norm. Tensoring the Gram identity with the spectator identity
and applying the common basis permutation leaves its scalar unchanged.
A dimension-dependent Frobenius estimate misses the exact conclusion.

For LA016 both half-angle functions negate under $\theta\mapsto
\theta+2\pi$. The exact distance is two, whereas multiplication by
$-1$ changes no isolated output density matrix. The distance modulo
global phase is zero. Controlling the two gates on the same branch
makes the sign relative. Prepare $|+\rangle|\psi\rangle$ and undo the
common controlled $R(\theta)$ after the test. The control is then
$|+\rangle$ or $|-\rangle$, perfectly distinguishable in the X basis.
A $4\pi$ shift restores literal equality.

**Formal boundary.** Both cite [PrimitiveRyPerturbation.liftedRy_distance](../../../../../QuantumBlockEncoding/PrimitiveRyPerturbation.lean).
LA015 also has `liftedRy_distance_le`. The norm theorem alone cannot
establish the operational phase comparison. A formal companion for LA016
must preserve coherent use even though the short public rubric does
not separately weight control interference. A witness at $\theta=0$
already refutes interchangeability under control. Retain the universal
sign and norm identities.

**Exposure.** These public tests share a split group. Workbook A4
(`59d6331b`) is an LA015 exposition, and B3 supplies the conclusions
in its prompt. Repeated-wire proposals `c88858fe` and `e4edfa4c`
share anchors. R1 and B2 together expose the LA016 sign and interference
argument. G2s gives the $2\pi$ special case. W1 (`b0b720f7`, train)
also exposes interference between opposite signs on different contexts. The BE112 v2 pair starting `e05d7423`
shares the coherent-control distinction. Do not treat the two tests
as independent discoveries of the norm formula.

## Review provenance and open gates

Agent `qfirst16` independently solved a question-only projection of
the five public contracts. Agent `bench_decode16` decoded the source
declarations from catalog anchors and local modules. Agent `scope_audit16`
reviewed public overlaps and prior work. The integrating agent inspected
public answers and rubrics, reconciled the two orientations in LA010
and added the executable comparison and controls. Catalog labels can
expose conclusions. These are agent reviews without a human sign-off
or a sealed-blindness claim.

A formal release still needs exact typed roots with imports, separate
semantic comparison against those roots, authored reference proofs,
fresh kernel replay, negative controls and the normal release gates.
The finite examples here cannot close those gates or score a learner.
