# From cumulative weights to quantum amplitudes

Suppose a table tells us how much mass lies **before** each index. Two
table lookups and a subtraction then tell us the mass of any interval.
To prepare a quantum state, first split the full interval in half, then
split each half, until a branch represents a single index. A rotation
must split *probability*, not amplitude: a branch of mass $w$ should
finish with amplitude $\sqrt{w/T}$, where $T$ is the total mass.

## What does the circuit guarantee?

Let $g\geq0$ be the number of data wires, $N=2^g$, and
$F \colon \mathbb N\to\mathbb Q$ a nondecreasing cumulative weight. The only
positivity assumption is $T=F(N)-F(0)>0$. The circuit starts in
$|0^g\rangle$ and uses no ancilla or postselection. Number the public
basis states by $j=\sum_{i=0}^{g-1}2^i x_i$. For every $0\le j<N$,
the entry in its **first column** is exactly

$$
\langle j|U_F|0^g\rangle=\sqrt{\frac{F(j+1)-F(j)}{T}}.
$$

This fixes the complex amplitudes: they are real and nonnegative, with
no adjustment of their phases. It does not specify the other columns.
At width zero the only amplitude is one. Adding a constant to $F$ changes
neither the increments nor the denominator.

## One split, including an empty branch

The window starting at $r2^d$ with length $2^d$ has mass
$F((r+1)2^d)-F(r2^d)$. Suppose a parent window of mass $P$ splits into
children of masses $L,R$. Monotonicity gives $L,R\ge0$; endpoint
subtraction gives $P=L+R$. For $P>0$ use the standard rotation angle
$\theta=2\arcsin\sqrt{R/P}$. Acting on a new wire initialized to zero
multiplies the parent amplitude by $\cos(\theta/2)$ on the left and
$\sin(\theta/2)$ on the right. Thus $\sqrt{P/T}$ becomes
$\sqrt{L/T}$ and $\sqrt{R/T}$. If $P=0$, both children have zero mass.
The reference code assigns angle zero there (rational division is total
in Lean). The weighted identities still hold; the proof never cancels
a zero parent. Iterating the split from the root amplitude one proves the
formula at the single-index leaves.

**Why wire order matters.** The first split is between contiguous halves,
so it decides the most significant public bit, not wire zero. At each
later split the previously decided wires are controls, a new wire is the
target, and all remaining wires are spectators. The existing compiler
builds its tree in low-wire-first order. The adapter reverses the prefix
when computing its integer address (appending bit $t$ sends $r$ to $2r+t$),
then places the *actual primitive gates* on reversed wire labels.
This is a compile-time choice of operands, not a free final SWAP network.
The induced reindexing acts on both row and column; the zero input is fixed.

For instance $F(0),\ldots,F(4)=(5,5,5,6,9)$ gives masses $(0,0,1,3)$.
The first split is $0:4$, not the even/odd split $1:3$. The amplitudes in
public order are $(0,0,1/2,\sqrt{3}/2)$. This one example distinguishes
the layouts; the induction, not the example, proves the all-width claim.

## Why this reference is not efficient

At depth $b$ the compiler emits $2^b$ RY gates and $2(2^b-1)$ CNOTs
for the multiplexed rotation, including identity rotations. Summing for
$0\le b<g$ gives exactly

$$
\#R_y=2^g-1,\qquad \#\mathrm{CNOT}=2(2^g-1-g).
$$

Wire relabeling changes neither count. These equalities hold for **any**
rational function $F$, even when its increments do not define a state:
they describe the shape of the emitted list. They are not lower bounds
for other implementations. An efficient design would have to evaluate
the needed rotation coherently on a superposition of prefixes, charge
finite precision and uncomputation, and avoid listing every prefix.

## Check the mathematics

- [Lean definitions and proofs](../../QuantumBlockEncoding/LatticeCDF.lean):
  `intervalMass`, `angles`, and `circuit` specify the construction;
  `ideal_firstColumn` proves its amplitude formula; `reference_gate_counts`
  counts its actual primitive list.
- [Compiled callers and edge cases](../../ABEISTests/LatticeCDF.lean) use
  both statements at their full types, including the empty-list and
  zero-parent cases. The [three-wire tests](../../experiments/anthropic-lattices/cdf-ideal/executable/README.md)
  explain why comparing only measurement probabilities could miss an error.
- [Pinned upstream ideal-column argument](https://github.com/anthropics/formal-math/blob/487d55985d80f85f6b749248c513ec43eae38336/lattices/proof/QL/Quantum/Built/Prepare/Grover.lean#L338-L354):
  the local primitive model realizes the ideal column; it does not import
  the upstream finite-precision implementation, clean-spare error bound
  or staged word-RAM evaluator. The gate-count derivation above is local.
  See the [reuse notices](../../LICENSES/THIRD-PARTY-NOTICES.md).
