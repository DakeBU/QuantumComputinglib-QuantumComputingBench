# One Hermite axis with rational coefficients

For the [literal samples](README.md#literal-target-and-access), call
`certified_axis(m, k, length, bits)` in [grid_certificate.py](grid_certificate.py).
Take integers $m\ge1$, $k\ge0$, $p=\texttt{bits}\ge0$ and an exact positive
rational length $L$. The result is a list of rational cores and a rational
allowance $\epsilon$. For each $0\le j<2^m$, multiply the slices
`cores[site][bit]` from the most significant bit of $j$ to the least.
The scalar product value $v_j$ satisfies

$$
\left|v_j-H_k\left(\pi L(j/2^{m-1}-1)\right)\right|
\le \epsilon\le 2^{-p}.
$$

The largest internal dimension is at most $2k+5$, and $v_{2^{m-1}}=1$.
The proof below covers the **unnormalized** samples. Feed the allowance to
[the normalization bound](README.md#uniform-errors-including-the-normalizer)
subject to its stated check. This experimental derivation and its Python
implementation have no new Lean certification.

## Error budget

Write $M=2^{m-1}$, $d=2k+1$ and
$c_r=\sum_{s=0}^r\binom{k+r-s}{k}/s!$ for $0\le r\le k$.
Put $A=\sum_r c_r\ge1$. Each $t^r(1-t)^{k+1}$ on $[0,1]$
is a product of at most $d$ factors in $[0,1]$ of Lipschitz constant one.
Telescoping gives a Lipschitz constant $d$ for each product, hence $dA$
for $B_k$. The splice has Lipschitz constant $2dA$ on the middle interval
and one on each tail. At the two boundaries the values agree because
$B_k(0)=1$ and $B_k(1)=0$. Splitting a segment at those points therefore
gives the **global** constant $2dA$, including for $k=0$.

Use $C=2dA+\max(m,A)$, $b=p+\lceil\log_2 C\rceil$, $\delta=2^{-b}$.
Replace $\pi L$ by a positive dyadic $R$ within $\delta$. The grid moves
by at most $\delta$, so every exact sample changes by at most $2dA\delta$.
In particular, the rounded grid can select a different branch at $-1$.
No test of the sign of a transcendental difference is needed.

On this rational grid, use rational approximations $E(x)\in[0,1]$ to
$e^{-x}$ with absolute error at most $\delta$ for $x\ge0$. On the
middle interval the only such replacement is $e^{-1}$, costing at
most $A\delta$. On either exponential tail a sample is a product of at
most $m$ factors, so telescoping costs at most $m\delta$. All other
operations are exact. Return $\epsilon=C\delta$.

## Rational primitives

* **Radius.** Machin's identity is
  $\pi=16\arctan(1/5)-4\arctan(1/239)$. Indeed doubling
  $\arctan(1/5)$ twice gives tangents $5/12$ and $120/119$.
  Subtracting $\arctan(1/239)$ gives tangent one at an acute angle.
  The alternating series with $n$ terms in each arctangent has combined
  error at most $20/5^{2n+1}\le 4/16^n$. For
  $q=b+1+\operatorname{bitlength}(\lceil L\rceil)$ set
  $n=\lceil(q+2)/4\rceil$. Multiplication by $L$ leaves at most
  $\delta/2$ error, and rounding up to a multiple of $\delta/2$ adds
  at most $\delta/2$.
* **Exponential.** Return zero for $x\ge b$ since $e>2$, and one
  for $x\le\delta$ since $1-e^{-x}\le x$. Otherwise take
  $s=\lceil\log_2 b\rceil$, $y=x/2^s\in[0,1]$, $t=b+s+2$.
  The odd Taylor partial sum of $e^{-y}$ of smallest odd degree
  $h\ge t$ lies in $[0,1]$ by alternating pairs, and its error is at
  most $1/(h+1)!\le2^{-t}$. Round down to a multiple of $2^{-t}$,
  then square $s$ times rounding down after each square. Squaring on
  $[0,1]$ multiplies absolute errors by at most two. The final error
  is at most $(2\cdot2^s+2^s-1)2^{-t}<\delta$.

## What the bond stores

Set $a=R/M$. For a leading one, read the ordinary suffix $w=j-M$.
The right tail starts at one. On each suffix bit of weight $h$ multiply
by $E(ha)$ if the bit is one. This factors $e^{-aw}$ up to the charged
errors and gives the exact central value.

For a leading zero, read the **complemented** suffix $z=M-1-j$.
The argument is $-u$ with $u=a(1+z)$. The middle piece is selected
precisely for $z<c=\min(M,\lfloor1/a\rfloor)$. Each prefix determines
a dyadic interval $[\ell,\ell+w)$ of possible $z$ values, initially
$[0,M)$. Classify it as follows.

1. If $\ell\ge c$, enter the left tail with weight $E(a(1+\ell))$.
   For each remaining complemented one of weight $h$, multiply by
   $E(ha)$. Since the initial weight counts once, there are at most
   $m$ factors.
2. If $\ell+w\le c$, enter a row of powers $(1,u_0,\ldots,u_0^d)$
   at $u_0=a(1+\ell)$. For a remaining complemented one of weight
   $h$, multiply by the triangular matrix whose $(r,t)$ entry for
   $r\le t$ is $\binom{t}{r}(ha)^{t-r}$. A zero uses the identity.
   The binomial theorem advances the row to the powers of $u$.
   Contract with the coefficients of
   $E(1)u^{k+1}\sum_r c_r(1-u)^r+(1-u)^{k+1}\sum_r c_r u^r$,
   obtained by exact binomial expansion. This is the specified
   middle polynomial with its single charged coefficient replacement.
3. Otherwise keep one pending state with unit weight. Its prefix is
   known from the level alone, since $\ell=w\lfloor c/w\rfloor$.
   The next bit chooses the lower or upper half and the same
   classification applies again. No integer cutoff can straddle a
   singleton.

This gives $d+1$ powers, two tail states and one pending state.
The first core selects by the leading bit. The last folds in the
polynomial coefficients and unit tail weights, including when both
cores coincide. Omitting unused labels leaves every contraction unchanged.

## Finite-bit cost and scope

Charge work polynomially in **values** $m,k,p$ and the binary encoding
length $B$ of the rational $L$. In particular this uses no bound on the
value of $L$. Since $A\le(k+1)^2 4^k$, we have
$b=O(p+k+\log(m+1)+1)$. The arctangent sums have $O(b+B)$ terms of
$O(b+B)$ bits each. Even the product of all their denominators has
polynomial bit length. The rounded radius and step use $O(B+b+m)$ bits.
The cutoff and each prefix need $O(m)$ bits.

Forming the weights and polynomial takes $O((k+1)^2)$ summands using
factorials and binomials of polynomial bit length. Their denominators
divide $k!$ times a dyadic scale. There are $O(m)$ exponential calls.
Each nontrivial Taylor sum has $O(b)$ terms whose common denominator
divides $h!$ times the denominator of $y$ raised to $h$. Subsequent
squares use $O(b+\log b)$ bits. Each core uses $O((k+1)^2)$ entries,
with powers of order at most $d$ of dyadics of polynomial bit length.
This also bounds the final weighted sums. Integer and reduced rational
arithmetic thus take polynomial bit time and space, including coefficient
generation and storage. The construction never iterates over all $2^m$
samples. These costs cover the supplier alone. They exclude normalization,
circuit compilation and synthesis.

Run `python3 -B -m unittest discover -s experiments/spw-structured -p test_grid_certificate.py -v`
at the repository root. The tests use a different arctangent identity,
positive exponential series and direct interval products for selected
grid values. They include two cutoff crossings, a 192-bit grid and
tails with exponents beyond ordinary floating-point range.
