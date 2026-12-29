# When a prescribed output extends to a whole block

This is the inverse problem for the [approximate consumer](README.md).
All spaces are finite complex Hilbert spaces. The scale $\alpha$ is
positive, $\epsilon\ge0$, and all operator bounds use the induced
Euclidean norm. No assumption $\|A\|\le\alpha$ is needed.

## The extension criterion

Prescribe $C$ on a subspace $S$. Use the orthogonal domain split
$S\oplus S^\perp$ and write

$$
A=[X,D],\qquad C=[Y,L],\qquad Z=X-Y,\qquad
P=\alpha^2 I-YY^\dagger,\quad Q=\epsilon^2 I-ZZ^\dagger.
$$

A completion with $\|C\|\le\alpha$ and $\|A-C\|\le\epsilon$ exists
**if and only if**

$$
F_D(t)=(1-t)P+tQ-t(1-t)DD^\dagger\succeq0
\quad\text{for every }0\le t\le1.
$$

For the one-input problem $S=\operatorname{span}(b)$ with unit $b$,
$X=Ab=x$ and $Y=y$ are columns. Since every contraction embeds as
the clean block of a unitary with one signal qubit, this tests physical
existence in the register model of the [contract](contract.md). With no
signal qubit the block must itself be unitary and this criterion alone
can be insufficient.

Indeed, multiplying each row operator by its adjoint shows that the
problem is exactly to split $D=L+M$ with
$LL^\dagger\preceq P$ and $MM^\dagger\preceq Q$. The two endpoint
tests require $P,Q\succeq0$. For a unit output vector $u$ set
$p=\sqrt{u^\dagger Pu}$ and $q=\sqrt{u^\dagger Qu}$. Necessarily

$$
\|D^\dagger u\|\le p+q .
$$

This directional condition is equivalent to all the interior tests.
Divide $u^\dagger F_D(t)u$ by $t(1-t)$ and use
$\inf_{0<t<1}(p^2/t+q^2/(1-t))=(p+q)^2$, taking limits at zero
components. The key point is that all directions must admit **one
common split**.

### Constructing a common split

Induct on the domain dimension of $D$. For $D=0$ take both parts zero.
Otherwise $D^\dagger$ vanishes on $\ker P\cap\ker Q$ by the directional
condition. On the unit sphere of its orthogonal complement, maximize
$\|D^\dagger u\|/(p+q)$. The denominator is strictly positive on this
compact sphere. The maximum lies in $(0,1]$. Let $\lambda$ be its
reciprocal and set $H=\lambda D$. Then $F_H(t)\succeq0$ for all $t$,
since projecting away the common kernel changes neither side of the
homogeneous directional inequality.

At a maximizing $u$ put $w=H^\dagger u/(p+q)$, a unit vector. We want
two columns $a,c$ summing to $Hw$. Use $a=Pu/p$ when $p>0$ and
$c=Qu/q$ when $q>0$. Set $t_0=p/(p+q)$. If both are positive,
this gives $u^\dagger F_H(t_0)u=0$. Positivity forces
$F_H(t_0)u=0$, which gives $a+c=Hw$ by substitution. If one denominator
is zero, define that column by subtraction from $Hw$. In either case
$Pu=pa$, $Qu=qc$ and $u^\dagger a=p$, $u^\dagger c=q$.
For example, at $p=0$ the last identities follow from
$u^\dagger Hw=q$ and $u^\dagger c=q$.

Remove the direction $w$ and put
$H'=H|_{w^\perp}$, $P'=P-aa^\dagger$, $Q'=Q-cc^\dagger$.
With $v=(1-t)a-tc$ and $\gamma=(1-t)p-tq$ we get

$$
\begin{aligned}
(1-t)P'+tQ'-t(1-t)H'H'^\dagger &= F_H(t)-vv^\dagger,\\
F_H(t)u&=\gamma v,\qquad u^\dagger F_H(t)u=\gamma^2.
\end{aligned}
$$

The first equality uses $H'H'^\dagger=HH^\dagger-(a+c)(a+c)^\dagger$.
For $\gamma\ne0$, Cauchy–Schwarz in the positive form $F_H(t)$
implies $F_H(t)\succeq vv^\dagger$. By continuity this also holds
at $t_0$, including either endpoint. The reduced pencil is therefore
positive, including $P',Q'\succeq0$. Split $H'$ by induction and
append $a,c$ on the removed input direction. This yields two maps
summing to $H$ with the original row bounds. Divide both by
$\lambda\ge1$ to split $D$. The proof also covers zero-dimensional
complements and singular slacks.

For a fixed $Y$ with $\|Y\|\le\alpha$ this gives the **least squared
error** over all completions with the scale bound. Rearranging the
directional inequality yields

$$
\max_{\|u\|=1}\left[
\|Z^\dagger u\|^2+
\left(\|D^\dagger u\|-\sqrt{\alpha^2-\|Y^\dagger u\|^2}\right)_+^2
\right].
$$

The first term measures the error on the prescribed inputs. The
second is the cost of keeping the other columns within the remaining
row norm. The proof constructs a split using exact maximizers. The
executable below only decides feasibility, without solving for those
maximizers.

## Exact decision for a single column

First check $\|y\|\le\alpha$, $\|z\|\le\epsilon$ for $z=x-y$, and
$\|A\|\le\alpha+\epsilon$. They are necessary. The last check is
equivalent to positivity of $(\alpha+\epsilon)^2 I-AA^\dagger$.
Now set $u=(1-t)/t$ for $0<t<1$. Here $u$ denotes a real parameter.
Using $DD^\dagger=AA^\dagger-xx^\dagger$ gives

$$
\begin{aligned}
(1+u)^2 F_D(1/(1+u)) &= H(u)=G(u)-(u y-z)(u y-z)^\dagger,\\
G(u) &= (1+u)(u\alpha^2+\epsilon^2)I-uAA^\dagger\\
&=(u\alpha-\epsilon)^2 I+u\big((\alpha+\epsilon)^2I-AA^\dagger\big).
\end{aligned}
$$

Except possibly at $u=\epsilon/\alpha$, $G(u)$ is positive definite
on the positive half-line. Conjugating $H(u)$ by $G(u)^{-1/2}$ there
gives identity minus a positive matrix of rank at most one. Hence a
nonnegative determinant is necessary and sufficient at those points.
Continuity handles the exceptional point and the two original endpoints.
This argument needs both the global target check and the rank-one
subtraction. It does not apply unchanged to multiple prescribed columns.

In dimension $d$ the real determinant polynomial has degree at most
$2d$. [The matrix routine](completion.cjs) clears the input denominator,
then computes $\det(I+vT)$ for Hermitian integer data $T$ by starting
with $B_0=I$ and iterating
$e_k=\operatorname{Tr}(TB_{k-1})/k$, $B_k=e_k I-TB_{k-1}$.
These are the determinant and adjugate coefficients, as follows by
comparing coefficients in the adjugate identity and differentiating
the determinant in $v$. In particular $e_d=\det T$. A Hermitian $T$
is positive semidefinite exactly when all coefficients are nonnegative.
A negative eigenvalue would give a positive root of a polynomial with
constant term one and nonnegative coefficients.

[The polynomial routine](polynomial.cjs) reconstructs $\det H$ from
the values at $0,1,\ldots,2d$ by forward differences, up to a positive
constant. Testing only the signs at these points can miss a negative
interval. For a nonzero polynomial start with the sign of its lowest
nonzero coefficient.
The sign on the positive half-line can change only at a positive root
of odd multiplicity, and changes at every such root.

For clarity, if $f$ is the polynomial, initialize $c=\gcd(f,f')$,
$w=f/c$. At stage $m$ let $g=\gcd(w,c)$. Then $w/g$ contains each
root of multiplicity exactly $m$ once. Replace $w,c$ by $g,c/g$.
This follows by tracking the exponent of each factor. For odd $m$,
count positive roots of $w/g$ with Sturm's rule, using sign variations
at $0^+$ and $+\infty$. In the signed remainder chain adjacent terms
cannot vanish together for a square-free input. At an interior zero
of an intermediate term the neighbors have opposite signs, leaving
the variation count unchanged. At a root of the first term its
derivative is nonzero, decreasing the count by one from left to right.
Positive content removal preserves all signs. An identically zero
determinant is accepted after the necessary checks above.

The $2d+1$ evaluations use $O(d^5)$ integer arithmetic operations
with the dense recurrence, before polynomial sign testing. Bit growth
and polynomial arithmetic are additional costs. This is a small exact
test and has no polynomial-in-qubits cost guarantee.

## A mixed input

For density matrix $\rho$ use the Hilbert–Schmidt vectors
$A\sqrt\rho,C\sqrt\rho$. The same error and scale bounds follow from
$\|\sqrt\rho\|_2=1$, where the subscript denotes the Hilbert–Schmidt
norm in this paragraph. The normalized overlap of those vectors gives
the fidelity of the chosen purifications after taking its squared modulus.
The reduced states for the successful branches are
$A\rho A^\dagger/r^2$ and $C\rho C^\dagger/s^2$ for positive image
norms $r,s$. Their squared fidelity is
$\|\sqrt\rho A^\dagger C\sqrt\rho\|_1^2/(r^2s^2)$, with trace norm
in the numerator. Indeed polar decompositions of the two image matrices
identify these singular values with those of the product of the positive
square roots of their unnormalized densities. This quantity is at least
the purification fidelity by the trace inequality.

For example take $\rho=I/2$, $A=rI$ on two dimensions,
$0<\epsilon<r$ and $\alpha\ge r$. The singular values of $C$ lie in
$[l,h]=[r-\epsilon,\min(\alpha,r+\epsilon)]$. For positive singular
values $a\le b$ the reduced fidelity is $(a+b)^2/(2(a^2+b^2))$.
This decreases as $b/a$ increases, so its exact minimum is
$(l+h)^2/(2(l^2+h^2))$, attained by $\operatorname{diag}(l,h)$.
It is at least $r^2/(r^2+\epsilon^2)>1-\epsilon^2/r^2$.
Thus optimizing over a fixed mixed input can improve the pure-state
floor.

To prescribe a complete purification image $W=C\sqrt\rho$, require
$W$ to vanish on $\ker\rho$. Use $S=\operatorname{ran}\rho$ and
$Y=W(\sqrt\rho|_S)^{-1}$ on that subspace. The full pencil applies.
Fixing only the reduced state leaves additional freedom in $W$.
