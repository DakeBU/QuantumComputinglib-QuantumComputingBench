# How accurate must the angles of a state-preparation tree be?

To prepare a state one bit at a time, each occupied branch splits its amplitude
between two children. A table for $n$ qubits has exponentially many such
splits. Must we demand exponentially accurate angles? **No.** What matters for
state accuracy is how much amplitude reaches a split. Each level shares one
unit of squared amplitude among *all* its branches. This improves the precision
budget; it does not make the table cheap to load.

## Which circuit and which error?

Start with $n$ data wires in $|0^n\rangle$, with no ancillary register. At
level $j$, the existing low wires $0,\ldots,j-1$ form a control label $x$.
Apply a rotation $R_y(\theta_j(x))$ to the new, initially zero wire $j$. The
controls are preserved and no outcomes are measured. The circuit constructor
extends the lower-wire circuit, then appends the library's exact uniformly
controlled $R_y$ decomposition. A label is a wire assignment, not a promise
about how a classical integer is serialized.

Let $\psi_\theta$ and $\psi_\varphi$ be the two actual output columns for the
all-zero input. For **every** $j<n$ and **every** label $x$ on those $j$ wires,
suppose the two logical angles differ by at most $\delta$ radians. Then

$$
\sum_y |\psi_\theta(y)-\psi_\varphi(y)|^2 \leq n\delta^2/4 .
$$

This is $L^2$ **squared** distance between complex amplitude vectors in the
same basis and phase convention. It is not infidelity, measurement error, an
operator norm, or a claim about all input states. For $n>0$, to keep vector
distance at most $\varepsilon\geq0$, a sufficient logical-angle tolerance is
$2\varepsilon/\sqrt n$. At $n=0$ both empty circuits give the same column;
no division by $\sqrt n$ is needed.

## Why the number of branches drops out

Fix one prefix. Let $A,B$ be its real amplitudes in the two trees, and put
$a=\theta_j(x)/2$, $b=\varphi_j(x)/2$. These halves matter: the first
column of a standard $R_y(\theta)$ is $(\cos(\theta/2),\sin(\theta/2))$.
The existing compiler correctness and wire-lift lemmas give exactly those
child entries in the emitted primitive circuit. In particular, the first
column really is real; no imaginary part has been discarded.

1. **Pair the children before bounding.** Their combined squared difference is

   $$
   (A\cos a-B\cos b)^2+(A\sin a-B\sin b)^2
   =(A-B)^2+2AB(1-\cos(a-b)).
   $$

2. **Allow either sign.** The old difference $(A-B)^2$ is carried forward
   once. Since $1-\cos(a-b)\geq0$, replace $2AB$ by the upper bound
   $A^2+B^2$ first. Now use $1-\cos(a-b)\leq(a-b)^2/2\leq\delta^2/8$.
   Applying this second inequality directly to a negative $AB$ would give
   the wrong inequality direction.

3. **Sum one level.** Each tree's sum of squared prefix amplitudes is one:
   each split preserves it by $\cos^2 a+\sin^2 a=1$. Thus the added error
   is at most $(1+1)\delta^2/8=\delta^2/4$, not that bound times the
   number of prefixes. Both trees start at amplitude one, so summing over
   $n$ levels proves the claim.

For a quick check, one qubit with angles $0$ and $\delta$ has squared error
$2(1-\cos(\delta/2))=4\sin^2(\delta/4)\leq\delta^2/4$. Using the full angle
in the sine/cosine column would miss the factor of four.

## From two circuits to a specified target

Let $f$ be a nonnegative table on the $n$-bit labels and
$Z=\sum_y f(y)^2>0$. Here $f$ contains **amplitudes**, not probabilities:
the mass of a subtree is the sum of its squared entries. Work up the tree,
replacing siblings of amplitudes $u,v$ by their parent $\sqrt{u^2+v^2}$.
Going down again, the ideal split angle sends the parent to exactly these
two children. When both children are zero, the table routine chooses angle
zero. Used levels can have other legitimate zero angles too. The uniform
error premise still includes all labels, including zero-mass subtrees.

The table angles give *the identical gate list* as the existing real-amplitude
preparer. Its first column is $f/\sqrt Z$. Substituting this identity for
$\psi_\theta$ in the preceding theorem bounds the error of an approximate
logical table against that normalized target. No probability-to-amplitude
conversion or second state-preparation API is assumed. Equality of gate lists
holds even for a signed or all-zero table; the normalized-target statement
does not have that generality.

## Reuse map: the bound is one ingredient

| If you have… | Use… | What remains |
| --- | --- | --- |
| Two logical-angle tables on the same controls | `firstColumn_error_sq_le` | Prove the uniform angle bound for your tables. |
| A nonnegative table of positive squared norm | `rotationTree_tableAngles`, then `normalized_target_error_sq_le` | Compute the approximating angles; normalization is not an angle oracle. |
| A promise of cheap individual weights | Neither result computes subtree sums | Supply a costed, coherent mass evaluator for this bit order, including zero branches and cleanup. |

The reference table circuit already has $2^n-1$ RY gates and
$2(2^n-1-n)$ CX gates (`prepareCircuit_ryCount`, `prepareCircuit_cxCount`).
The robustness bound compares logical angles **before** exact decomposition;
it does not bound independent errors on the physical emitted gates. To claim
efficient preparation, one must also implement the rotations without enumerating
every control label, charge preprocessing/storage and reversible evaluation,
and bound gate synthesis, error and workspace. A cumulative distribution for
high-bit intervals does not automatically give masses for low-bit prefixes.
Neither a coherent lattice Gaussian loader nor a Hermite resource bound follows.

**Read the proof.** In the [Lean module](../../QuantumBlockEncoding/LatticeRotationTree.lean),
`entry_succ` and `entry_real` connect the emitted circuit to real amplitudes;
`split_error` and `column_mass` justify the level bound. The
[table preparer](../../QuantumBlockEncoding/RealAmplitudePreparation.lean)
supplies the circuit-to-target identity and primitive counts. The
[consumer tests](../../ABEISTests/LatticeRotationTree.lean) exercise the
zero-width and exact-angle cases.

**Source and scope.** The paired-child argument adapts Anthropic's
[low-bit amplitude estimate](https://github.com/anthropics/formal-math/blob/487d55985d80f85f6b749248c513ec43eae38336/lattices/proof/QL/Quantum/Built/Prepare/Grover.lean#L28-L72);
compare its [matrix-to-amplitudes bridge](https://github.com/anthropics/formal-math/blob/487d55985d80f85f6b749248c513ec43eae38336/lattices/proof/QL/Quantum/Built/Prepare/Grover.lean#L169-L176).
The source uses the angle *inside* the sine and cosine; the local adaptation
uses standard RY angles and the project's primitive-circuit compiler. See the
[source audit](../../reviews/external-intake/anthropic-lattices/source-audit.md)
and [reuse and license boundary](../../experiments/anthropic-lattices/README.md).
