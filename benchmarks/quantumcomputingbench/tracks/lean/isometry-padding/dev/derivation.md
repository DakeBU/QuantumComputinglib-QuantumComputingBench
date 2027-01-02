# LA010 · Which Gram identity survives physical padding?

Let $A\in\mathbb R^{\ell\times 2r}$ satisfy $AA^\top=I_\ell$. Its
columns carry a bit $x\in\{0,1\}$ and an outgoing bond $b<r$. Take
$B\ge\max(\ell,r)$. Let $E$ embed the incoming coordinates into the
first $\ell$ positions of $\mathbb C^B$, and let $F$ embed each
$(x,b)$ into the same pair in the $2B$ output positions. Both embeddings
fill all other coordinates with zeros.

In the original row layout, inserting zero columns gives $AF^\dagger$,
whose row Gram is still $AA^\top$. In the physical layout the outputs
index **rows**. The full matrix $P$ and its active columns $Q$ are
$$
P=FA^\top E^\dagger\in\mathbb C^{2B\times B},
\qquad Q=PE=FA^\top.
$$
Since $F^\dagger F=I_{2r}$ and $A$ is real,
$$
Q^\dagger Q=AF^\dagger FA^\top=I_\ell.
$$
For any complex boundary $v\in\mathbb C^\ell$, the padded input is $Ev$.
Only active columns contribute, so
$$
\|P(Ev)\|_2^2=v^\dagger Q^\dagger Qv=\|v\|_2^2.
$$
For real $v$, transposing the output gives the row contraction
$v^\top AF^\dagger$. Neither calculation uses $PP^\dagger=I_{2B}$.

## Witness in the Lean proof

Take $\ell=r=1$, $B=2$ and $A=(3/5,\ 4/5)$. The two bit values
contribute $9/25+16/25=1$ to the row norm squared. Order the output
rows as $(0,0),(0,1),(1,0),(1,1)$. Then
$$
P=\begin{pmatrix}
3/5&0\\
0&0\\
4/5&0\\
0&0
\end{pmatrix},
\qquad
P^\dagger P=\operatorname{diag}(1,0).
$$
The first column is the only active column and has norm one. The row
$(0,1)$ vanishes, so the corresponding diagonal of $PP^\dagger$ is
zero. The full output row identity fails.

## How padding alone can break the row identity

This additional example is given in prose only. Take $\ell=B=2$,
$r=1$ and $A=I_2$. Before padding, $A^\top$ has orthonormal rows.
In the same output order, the physical matrix after padding is
$$
P=\begin{pmatrix}1&0\\0&0\\0&1\\0&0\end{pmatrix}.
$$
Both inputs are active. We have $P^\dagger P=I_2$, while the two new
zero rows give $PP^\dagger=\operatorname{diag}(1,0,1,0)$.

## Explanation rubric

* Identify the row and column indices in both layouts. Distinguish
  the active column Gram from either full Gram.
* Derive mass preservation on padded inputs, accounting for both bit
  values. An entrywise calculation is equally valid.
* Give an explicit right-canonical example and identify a failed output
  row identity on that same matrix. Other valid sizes are acceptable
  for the prose question. Explain why this failure does not affect the
  boundary calculation.
