# LA009 · When is a column position free?

Let $V\in\mathbb R^{N\times r}$ satisfy $V^\top V=I_r$. For every
$x\in\mathbb R^r$,
$$
V^\top(Vx)=x.
$$
Thus $Vx=0$ forces $x=0$. The linear map $x\mapsto Vx$ is injective,
so its image has dimension $r$ inside $\mathbb R^N$. This proves
$r\le N$ without assuming a placement of the columns.

Now let $e$ assign $r$ labels to distinct positions among $N$. Its image
has exactly $r$ elements by injectivity. The occupied and unused positions
partition the $N$ positions, so exactly $N-r$ positions are unused.
Consequently,
$$
(\exists j\ \forall i,\ e(i)\ne j)
\quad\Longleftrightarrow\quad
N-r>0
\quad\Longleftrightarrow\quad
r<N.
$$
When $r=N$, every position is occupied and $e$ is surjective. This
includes the empty assignment for $r=N=0$. When $r=0<N$, all $N$
positions are free.

## Explanation rubric

* Derive the dimension bound from the Gram identity alone. A rank or
  linear independence argument also suffices.
* Count the distinct occupied positions and justify both directions of
  the strict inequality criterion. Equivalent finite counting proofs
  are valid.
* Explain why equal sizes imply surjectivity, including the empty case.
  Showing only that strict inequality leaves a spare position is partial.
