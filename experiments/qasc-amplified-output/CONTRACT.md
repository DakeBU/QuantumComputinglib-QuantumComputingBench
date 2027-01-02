# Amplifying an approximate clean block at a certified margin

Original Part IV question, frozen 2027-01-02. Use the [selected signal
convention](../qasc-block-error/LeanContract.md) and the [uniform choice of
round count](../qasc-random-window/CONTRACT.md). Suppose $U$ is unitary,
$a$ is any chosen signal value and $b$ is a known unit input. Write $C$
for the selected square block and $z_k$ for the selected output vector
after $k$ coherent rounds. The initial selected vector is $Cb$.

1. For any positive window length $M$ and real sequence $h_k$ with
   uniform mean $P$ between $1/4$ and one, analyze the recurrence
   $E_0=0$ and $E_{N+1}=\operatorname{mean}_{k<M}
   (2k+1+(1-h_k)E_N)$. Prove $E_N=M(1-(1-P)^N)/P\le4M$.
   The algebra requires only the mean bounds. For the cost interpretation
   the sequence consists of success probabilities, each retry is fresh
   and independent, and we stop at a hit or after $N$ attempts.
2. Whenever $z_k\ne0$ it is a nonzero **real** scalar multiple of $Cb$.
   Do not assume $Cb$ nonzero or discard a possible sign.

Take $\alpha>0$ and assume $\|A-\alpha C\|_2\le\epsilon$ in induced
Euclidean operator norm.

3. If $\epsilon<\|Ab\|$ and $z_k\ne0$, prove its squared normalized
   overlap with $Ab$ equals that of $\alpha Cb$ with $Ab$ and its
   infidelity is at most $\epsilon^2/\|Ab\|^2$.
4. Given a certified scalar $\epsilon<r\le\|Ab\|$, put
   $M=\lceil\alpha/(r-\epsilon)\rceil$ and $h_k=\|z_k\|^2$.
   Show $M>0$, $1/4\le P\le1$, $(1-P)^N\le(3/4)^N$ and both
   cost assertions of the first part for every natural cap $N$.

The chosen label and dimensions are structural. The target error and
margin are problem data. The formulas for the realized branch, fidelity
and capped cost are literal. Count uses of $U$ and $U^\dagger$ only.
Preparing $b$, supplying its coherent reflection, selecting $k$ and
obtaining the certificate $r$ are outside this cost model.
