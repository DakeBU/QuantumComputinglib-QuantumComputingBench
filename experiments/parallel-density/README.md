# Parallel block encodings and a density matrix from a purification

There are two distinct wiring problems. For a tensor product, gather the
two signals before reading the selected block. For a density matrix,
leave the environment in place and exchange the two system registers.
Both constructions use the same
[signal convention](../quantum-foundations/measurement-instrument/SignalOperators.lean).
Write $K_M(a,c)$ for the block from input signal $a$ to output signal $c$.
The second coordinate of a pair runs fastest.

## Two independent systems

Take matrices $U,V$ on signal and system pairs of dimensions $(l,d)$
and $(r,e)$, respectively. Their Kronecker product uses the order
$(a,i,b,k)$. The [wire map](ParallelLayout.lean) sends it to
$(a,b,i,k)$ with flat address $(ar+b)de+ie+k$. Reindex both axes by
this permutation to form $W$. Then for any input and output sectors

$$
 K_W(ar+b,cr+f)=K_U(a,c)\otimes K_V(b,f).
$$

Indeed, the row with system address $ie+k$ and column with address
$je+h$ select $U_{cd+i,ad+j}V_{fe+k,be+h}$.
[ParallelTensor.lean](ParallelTensor.lean) proves the arbitrary-sector
identity, the action on any input vector and the scaling identity.
For positive scales $\alpha,\beta$ and selected blocks encoding $A,B$
exactly, $W$ encodes $A\otimes B$ at scale $\alpha\beta$. Tensoring two
unitaries and conjugating by the wire permutation preserves unitarity.

An explicit check takes $l=d=e=2$, $r=3$. The first gate swaps basis
addresses 2 and 3. The second gate is identity. At signal pair $(1,2)$
the selected entry at system row 2 and column 0 should be 1. Reading
the raw tensor in the wrong wire order gives 0. The
[serial product](../block-product/README.md) acts on one shared system
and uses a different placement.

## A swap leaves the environment untouched

The preparation space has dimension $dr$ with system first, environment
second. A second system of dimension $d$ holds the input. Let $S$ send
$((i,t),j)$ to $((j,t),i)$. For two preparation matrices $P,Q$ put

$$
 W=(P^\dagger\otimes I_d)S(Q\otimes I_d).
$$

In the selected block the input preparation label is $z$ and the output
label is $w$, both flattened by the same pair convention. After applying
$Q$ to $z$ and swapping, the untouched environment index $t$ ranges over
all $r$ choices. The last gate contracts against column $w$ of $P$.
[SwapBlock.lean](SwapBlock.lean) proves

$$
 [K_W(z,w)]_{ij}
 =\sum_t Q_{(i,t),z}\overline{P_{(j,t),w}}
 =[\operatorname{Tr}_{\rm env}(|Qz\rangle\langle Pw|)]_{ij}.
$$

Here $Pz$ and $Qz$ mean columns. For $P=Q$ unitary and $z=w$, the column
has unit norm. [Density.lean](Density.lean) uses positivity and trace
preservation of the [partial trace](../quantum-foundations/purification/Marginal.lean)
to obtain a density matrix and proves that the full gate is unitary.

The [source contract](CONTRACT.md) follows the statement of Lemma 45 of
[Gilyén et al., v1](https://arxiv.org/abs/1806.01838v1), with the
preparation registers reordered. The first line of its proof displays
a second adjoint. [SwapChecks.lean](SwapChecks.lean) shows the effect
of that change for $P=iI$. The selected diagonal entry changes from
$1$ to $-1$. A different test exchanges unequal signal labels and
distinguishes a matrix unit from its transpose.

## Which matrices can occur?

For a fixed selected label $z$, [Completion.lean](Completion.lean)
proves the following [local extension](EXTENSION.md).

$$
 \exists\ \text{unitary }P\text{ with } K_{(P^\dagger\otimes I)S(P\otimes I)}(z,z)=\rho
 \quad\Longleftrightarrow\quad
 \rho\succeq 0,\quad\operatorname{tr}\rho=1,\quad\operatorname{rank}\rho\le r.
$$

The [finite purification criterion](../quantum-foundations/purification/Purification.lean)
gives the rank restriction and the converse at the level of a vector.
For the missing preparation matrix, flatten the purification to a unit
vector $v$. Regard $v$ and the selected basis vector as purifications
of the same one-dimensional state. The
[reference isometry](../quantum-foundations/purification/ReferenceIsometry.lean)
takes the latter to the former. Its images of the basis vectors are
orthonormal columns of a square unitary, with exactly $v$ at the
prescribed column. Unflatten both axes to recover $P$.

This characterizes this particular swap construction. It gives no
lower bound on other encodings and no efficient preparation algorithm.

## Evidence and replay

The [fixed interfaces](INTERFACES.md) were [reconstructed](decoded.md)
without the source by one agent and [compared](comparison.md) to the
cards and primary source by a different agent. A further static review
included the local completion proof. No human sign-off, production
admission, benchmark update or circuit cost follows.

The [replay](replay.py) checks the [input digests](binding.json), exact
headers and compiled [dependency graph](ParallelGraph.lean). Its eight
roots reach 31 local declarations including definitions, generated
helpers and 14 public theorems. The checks distinguish type references
from proof references. The graph is evidence of reuse, without a
semantic depth score. From the repository root, build the imports, then
recompile six upstream and eight local modules in a fresh directory.

~~~sh
lake build QuantumBlockEncoding.Robin.ComplexLCU Mathlib.Analysis.Matrix.PosDef \
  Mathlib.LinearAlgebra.Matrix.Kronecker Mathlib.Analysis.InnerProductSpace.PiL2 \
  Mathlib.Analysis.Real.Sqrt Mathlib.Algebra.Order.BigOperators.Group.Finset
lake env python3 -B experiments/parallel-density/replay.py
~~~
