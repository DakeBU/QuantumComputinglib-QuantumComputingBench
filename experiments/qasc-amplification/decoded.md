# Independent reading of CoherentSignal

AI decoder `/root/decode43` read `INTERFACES.md` and the linked definitions of `applyVec`, `cleanInput` and `cleanOutput`.

The packet SHA-256 is `affbad9145061bcbba0ec7306d4e528113db4235421842f8fd99143168182dae`.

## State and iteration

States are finite complex columns. Applying a matrix means multiplying the column on the left. The weight of a set $S$ in a vector $v$ is the sum of $|v_i|^2$ over its indices. The flip $F_S$ negates exactly the entries in $S$. The mirror $M_x$ sends $z$ to $2\langle x,z\rangle x-z$, with conjugation on $x$. For unit $x$ it fixes the line spanned by $x$ and negates its orthogonal complement.

Write $v=Ux$ and $r_k$ for the result of `run` at round $k$. The preparation $r_0=v$ already applies $U$ once. Each further round first flips the marked coordinates, then applies $U^\dagger$, then the mirror about $x$, then $U$. Thus $r_{k+1}=U M_x U^\dagger F_S r_k$.

## Claims

1. **`reflection`**. For every square unitary $U$ and arbitrary complex columns $x,z$ of matching size, $U M_x(U^\dagger z)=M_{Ux}(z)$. Neither vector needs to have unit norm.

For the next three statements $U$ is unitary, $x$ has total weight one and $S$ is any subset of the coordinates. Put $p=\sum_{i\in S}|v_i|^2$, $\theta=\arcsin\sqrt p$ and $t_k=(2k+1)\theta$.

2. **`signed_amplitudes`**. For every natural $k$ and every marked coordinate $i$, $\sin(\theta)(r_k)_i=\sin(t_k)v_i$. For every unmarked coordinate $i$, $\cos(\theta)(r_k)_i=\cos(t_k)v_i$. These equalities retain the signs of the real multipliers and compare complex amplitudes directly.
3. **`amplified_weight`**. For every natural $k$, the total weight of $r_k$ remains one and its marked weight is exactly $\sin^2(t_k)$.
4. **`known_weight`**. If $p>0$, take $k=\lceil\pi/(4\theta)\rceil-1$, using natural subtraction. The marked weight is then at least $1-p$. The count $2k+1$ is at most $\pi/(2\sqrt p)+1$. The recurrence uses $k+1$ applications of $U$ and $k$ of $U^\dagger$ in this count.
5. **`clean_sector`**. Choose any label $a$ among $s$ labels and a normalized complex column $b$ of length $d$. Embed $b$ as the sum of the basis columns indexed by $(a,j)$ with coefficients $b_j$, using `productIndex`. Let $S$ contain precisely the indices $(a,i)$ for all system coordinates $i$. For any unitary $U$ of size $sd$, apply it once to the embedded column and read its entries in $S$ as `cleanOutput`. Let $p$ be the sum of their squared magnitudes. Starting from that embedded input, the weight in the same sector after any $k$ rounds is exactly $\sin^2((2k+1)\arcsin\sqrt p)$. This conclusion specifies the sector weight without requiring a particular normalized output inside the sector.

## Boundary cases

At $k=0$ the marked weight is $p$. For $p=0$ the marked amplitude equation reduces to $0=0$, and the weight formula forces every marked entry to vanish. The unmarked entries remain those of $v$. Lean defines division by zero to yield zero, so the natural ceiling and truncated subtraction give `rounds 0 = 0`. The known-weight guarantee excludes this case. For $p=1$ the unmarked equation reduces to $0=0$, all unmarked entries vanish and $r_k=(-1)^k v$. These cases include the empty and full marked sets. No division by a vanishing amplitude is needed.

For $1/2\le p\le1$ the prescribed round count is zero, including the tie at $p=1/2$. For the clean sector, the existence of $a$ entails $s>0$ and normalization of $b$ entails $d>0$. Neither endpoint of the sector weight is excluded.
