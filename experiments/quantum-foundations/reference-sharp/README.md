# When is a full reference necessary?

A reference of dimension $d$ [always suffices](../reference-value/README.md)
for distinguishing two channels on a $d$-dimensional input in one use.
For **every** $d\ge 2$ there is a single pair for which this bound is
attained at **every** prior $0<p<1$. At dimension $r$ with $1\le r<d$
the greatest probability of a correct decision is strictly below one.
At $r\ge d$ the channels can be distinguished perfectly.

## The pair

Compare the identity with a channel $\mathcal D$ that sums $LXL^\dagger$
over the following list. For every **ordered** pair $i,j$, include

$$
L_{ij,0}=\frac{\mathbf 1_{i\ne j} E_{ij}}{\sqrt{3(d-1)}},
\qquad
L_{ij,1}=\frac{E_{ii}-E_{jj}}{\sqrt{3(d-1)}}.
$$

Here $E_{ij}$ are matrix units. For a fixed $j$, each of the $d-1$ nonzero
off-diagonal terms contributes $E_{jj}$ before scaling to $\sum L^\dagger L$.
Each diagonal difference at distinct indices contributes $E_{ii}+E_{jj}$.
The unscaled sum is therefore $3(d-1)I$. This proves normalization.
The Kraus sum gives complete positivity.

## Why the reference has to be that large

The [reference criterion](../channel-testing/ReferenceBudget.lean) reduces
the existence of a perfect test, even allowing mixed joint inputs, to the
existence of a system density matrix $\rho$ of rank at most $r$ satisfying
$\operatorname{tr}(L\rho)=0$ for every $L$ in the list. Off-diagonal
units read out $\rho_{ji}$. Diagonal differences equate every pair of
diagonal entries. Trace one now forces $\rho=I/d$, which satisfies all
the equations and has rank $d$. The algebraic uniqueness step works
for any trace-one complex matrix.

For example, at $d=3$ a two-dimensional reference cannot purify the
required marginal. With a three-dimensional reference the vector
$\sum_{i=1}^3 |i\rangle|i\rangle/\sqrt{3}$ does the job. The overlap
between that vector and each error branch is $\operatorname{tr}(L)/3=0$.

A test attaining one at an interior prior must be correct on both
outputs. At a deterministic prior one may always guess the certain
hypothesis. The [one-use maximum](../one-use/README.md) is attained,
so failure of perfect discrimination at smaller positive budgets
implies a strict gap. This argument gives no numerical size for the
gap. At $r=0$ there is no joint state of trace one. Only the balanced
feasibility criterion includes that boundary.

## Review and replay

This is an experimental Part III proof. See the [question](CONTRACT.md),
[formal statements](INTERFACES.md), [blind reading](decoded.md),
[comparison](comparison.md), and [proof map](topology.md).
With the pinned Lean version, Mathlib imports available and LF checkout,
run from the repository root.

~~~sh
lake env python3 -B experiments/quantum-foundations/reference-sharp/replay.py
~~~

The [replay program](replay.py) checks the [input hashes](binding.json)
and statement text, recompiles the entire experimental chain with warnings
as errors in an empty directory, then checks the [compiled dependencies](SharpGraph.lean)
and allowed axioms. These checks detect drift relative to the recorded
packet. They do not authenticate its authors or admit it to the course.
