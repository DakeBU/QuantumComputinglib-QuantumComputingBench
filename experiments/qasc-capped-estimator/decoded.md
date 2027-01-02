# Capped estimator

## Inputs (SHA-256, paths relative to experiments/)

```
54a133e85279485b2b2c97e77070a5353b67e8a62e43fc9ce0f9df282b531def  qasc-capped-estimator/INTERFACES.md
91b0c0d702c5c1c758c536bf30be68049d62edff53aafdc32d09bea9616e22d0  qasc-amplified-output/OutputLayout.lean
853dd8e5a122bdb2b2880bcea2a2c590c22a20bf3c6d55a2235950e9a5267d9e  qasc-amplified-readout/ReadoutLayout.lean
031007f4a1bc0f5df07788d51c5ab2e79421b748bfa3e15695e5afa9b906cc99  qasc-random-window/WindowLayout.lean
2d422aeef6aa6168a18c4c063250e971602e3b6a96a7051850303d02225ec013  quantum-foundations/trace-distance/TestLayout.lean
4d1ba9c3e0ed22483225915f91f28f9bab2e972ee7692b7d0b08b84b39cf3802  quantum-foundations/channels/ChannelLayout.lean
```

## Count model

`countMean` starts at count zero and recursively weights no increment by $1-p$ and one increment by $p$. For every natural $n$ and real $p,a$, total weight is one and the weighted mean of $(K-np+a)^2$ is $np(1-p)+a^2$. For $p\in[0,1]$ this models independent Bernoulli trials. If $n>0$, $|p-t|\le b$ and $\eta>0$, the indicator mean for $|K/n-t|\ge b+\eta$ lies in $[0,1/(4n\eta^2)]$.

## First report

Each attempt averages uniformly over $0\le k<M$ for $M>0$. It reports $o_k$ with weight $h_k$ and retries with weight $1-h_k$, returning zero at exhaustion. For arbitrary real sequences satisfying $h_ko_k=h_kq$ for every natural $k$, the result after at most $N\ge0$ attempts is $(1-(1-\bar h)^N)q$, where $\bar h$ is the window average.

For unitary $U$ on $sd$ complex coordinates, ancilla index $a$ and unit vector $b$ of dimension $d$, let $z_k$ be the $a$-slice of `run` on `cleanInput` with that slice marked. Take $h_k=\|z_k\|_2^2$, $o_k=G(z_k)$ and $q=G(\mathrm{cleanOutput}(U,a,b))$, where
$$G(x)=\operatorname{Re}\operatorname{tr}(E\Phi(xx^*/\|x\|_2^2)).$$
The input matrix has unit trace for nonzero vectors and is zero at zero. The weighted equality above holds for any complex-linear matrix process $\Phi:d\to f$ and any output matrix $E$. The supplied layouts leave the underlying run and clean output implicit.

## Joint guarantee

Additionally require complete positivity under every finite auxiliary extension, trace preservation and $0\le E\le I$. For complex square $A$ of dimension $d$ and designated signal block $B$ of $U$, assume
$$\alpha>0,\quad\|A-\alpha B\|_{2\to2}\le\varepsilon<r\le\|Ab\|_2.$$
Set $M=\lceil\alpha/(r-\varepsilon)\rceil$, $p=G(Ab)$ and $\beta=\varepsilon/r+(3/4)^N$. The first-report value $\theta=(1-(1-\bar h)^N)q$ belongs to $[0,1]$ and satisfies $|\theta-p|\le\beta$. For $n>0$ and $\eta>0$, the count model gives
$$0\le\Pr_{K\sim\mathrm{Bin}(n,\theta)}(|K/n-p|\ge\beta+\eta)\le 1/(4n\eta^2).$$
Independence is built into this model. Charging $2k+1$ per attempted draw gives $C_0=0$ and $C_{j+1}=\operatorname{mean}_{k<M}(2k+1+(1-h_k)C_j)$. The bound $nC_N\le4nM$ concerns expected calls. It supplies no worst-case runtime guarantee.
