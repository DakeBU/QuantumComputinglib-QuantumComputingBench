# Coherent amplification for one selected signal sector

Original experimental Part IV problem, frozen 2027-01-02. Reuse the
[finite column action](../../QuantumBlockEncoding/ConcreteSemantics.lean)
and [clean input and output](../qasc-ch9/ExactConsumer.lean). Take an
$n$-dimensional unitary $U$, a known unit vector $x$, and a subset $S$
of the output coordinates. Write $P$ for the coordinate projection,
$v=Ux$, $p=\|Pv\|^2$ and $\theta=\arcsin\sqrt{p}$. Start from $v$.
Each round flips the sign on $S$, applies $U^\dagger$, reflects about
the line through $x$ by $z\mapsto 2x(x^\dagger z)-z$ and applies $U$.
Assume coherent access to these operations. No intermediate measurements.

1. Show that conjugating the line reflection gives the corresponding
   formula at $Ux$. This algebraic identity does not need normalization.
2. At every nonnegative integer $k$, the output amplitude at each
   accepted coordinate times $\sin\theta$ is the original amplitude at
   that coordinate times $\sin((2k+1)\theta)$. On the complement use
   cosines instead. Prove these signed identities without dividing by
   an amplitude.
3. Prove preservation of total weight on the trajectory and the exact
   accepted weight $\sin^2((2k+1)\theta)$, including $p=0,1$.
4. For known $p>0$ use $k=\lceil\pi/(4\theta)\rceil-1$. Show success at
   least $1-p$ and $2k+1\le 1+\pi/(2\sqrt p)$. The expression $2k+1$
   counts calls to $U$ and its inverse in the literal schedule.
5. Specialize the exact formula to a clean input of arbitrary selected
   signal value and normalized system vector. Identify $p$ with the
   squared norm of the actual clean output.

Finite indices, nonnegative integer rounds, tensor order and matrix
dimensions are structural. The weight and recursions are literal. The
algorithm uses a line reflection about the entire known input, with
its implementation cost separate. No error oracle, exact block target,
input preparation circuit, estimate of an unknown $p$, or condition
on other signal sectors is supplied or claimed.
