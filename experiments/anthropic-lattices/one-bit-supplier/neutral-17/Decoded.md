# Q17 — English reconstruction

Reader ID: q17_decoder
SHA-256 of the entire input packet: `7b2e33c8f06cf6dec434019f15545227004aa0233562b86b766f7e64a5e0b15a`

Each of the four statements below is universally quantified over the natural width \(g\), including zero. They are targets, not supplied proofs. The circuit and the rational function are both fixed by \(g\); there is no arbitrary input distribution, accuracy parameter, or choice of circuit.

## Windows and their probability law

Write \(W_b(r)=(L_b(r),U_b(r))\) for a pair of natural numbers, defined for **every** natural index \(r\). At width zero it is \((0,1)\) for \(r=0\) and \((1,1)\) otherwise. For a child index \(j\) at width \(b+1\), let \(r=\lfloor j/2\rfloor\) and \((L,U)=W_b(r)\). Set \(M=L+U\) if the **parent** \(r\) is even and \(M=2U\) if it is odd. The even child \(2r\) has endpoints \((2L,M)\), and the odd child \(2r+1\) has endpoints \((M,2U)\).

Define the rational function \(F_g(r)=L_g(r)/2^g\), called cdf. On the integer grid it gives the mass **strictly below** index \(r\). The mass at a valid index \(0\le j<2^g\) is
\[
p_g(j)=F_g(j+1)-F_g(j)=\frac{U_g(j)-L_g(j)}{2^g}.
\]
The recursion leaves every index \(r\ge 2^g\) at \((2^g,2^g)\), hence \(F_g(r)=1\) there.

Equivalently, build the binary string from most to least significant bit, keeping leading zeros. An even prefix index (including the empty prefix) splits its mass equally between appending 0 and 1. An odd prefix gives all its mass to appending 0. Thus the first bit, when present, is fair; after 0 the next bit is fair, and after 1 it is forced to 0. A zero-mass parent gives two zero-mass children. Exactly the strings with no adjacent ones have positive mass, generally unequal: each fair choice contributes a factor \(1/2\), each forced step a factor 1.

Examples in ascending integer order, with the indicated divisor applying to the whole row of numerators:

| \(g\) | Mass numerators | Divisor | RY / CX / total gates |
|---:|---|---:|---:|
| 0 | 1 (empty string) | 1 | 0 / 0 / 0 |
| 1 | 1, 1 | 2 | 1 / 0 / 1 |
| 2 | 1, 1, 2, 0 | 4 | 3 / 2 / 5 |
| 3 | 1, 1, 2, 0, 2, 2, 0, 0 | 8 | 5 / 4 / 9 |

For instance, \(F_2\) at indices 0 through 4 is \(0,1/4,1/2,1,1\); the width-two string \(10\) has probability \(1/2\), whereas \(11\) has zero.

## Gates, wire order, and comparison circuit

A basis label \(x\) assigns a bit to each wire \(i=0,\ldots,g-1\). Its public integer is \(j=\sum_i x(i)2^i\), so wire 0 is least significant. The matrix entry \(A[x,y]\) has output row \(x\) and input column \(y\). Gates act in list order, with the earliest gate rightmost in a matrix product on column vectors. The empty list is the identity. For \(c=\cos(t/2)\), \(s=\sin(t/2)\), \(RY(t)\) has rows \((c,-s)\) and \((s,c)\). A rational angle label \(q\) means \(t=\pi q\). CX flips its target exactly for control 1.

The internal chronological list starts empty at width 0. To extend width \(b\) to \(b+1\), keep every old wire number and append stage \(b\):

- Stage 0 applies \(RY(\pi/2)\) to wire 0.
- For \(b\ge1\), the sole control is wire \(b-1\), and the target is the new wire \(b\). The selected rotation is \(RY(\pi/2)\) for control 0 and \(RY(0)\) for control 1. Its primitive list is, in time order, \(RY(\pi/4)\) on the target, CX, \(RY(\pi/4)\) on the target, CX, both CXs using that same control and target.

The public circuit \(C_g\) renames every internal wire \(i\) to \(g-1-i\), without reversing the gate list or adding swaps. Thus it starts on the public most significant wire when \(g>0\); each later target is controlled by its immediately more significant neighbor. It acts on exactly \(g\) wires.

The comparison circuit \(B_g\) is B0 instantiated with **this same** \(F_g\). It also proceeds most significant bit first with the same final relabeling. For each prefix it uses all earlier bits as controls. If the prefix covers the integer interval \([a,d)\) with midpoint \(m\), its parent mass is \(P=F_g(d)-F_g(a)\) and right mass is \(R=F_g(d)-F_g(m)\). It uses \(RY(2\arcsin\sqrt{q})\), where \(q=R/P\) when \(P>0\), and \(q=0\) when \(P=0\). At a positive-mass prefix the ratio is \(1/2\) or 0 according to prefix parity. On unreachable prefixes this zero-parent convention need not agree with the local neighbor rule.

## The four targets

1. **Ordered, adjoining windows.** For every natural \(r\), including indices beyond the basis range, \(L_g(r)\le U_g(r)\le 2^g\) and \(U_g(r)=L_g(r+1)\). Equality of endpoints is allowed.

2. **Normalized cumulative function.** For all natural \(r\le s\), \(F_g(r)\le F_g(s)\), and \(F_g(0)=0\), \(F_g(2^g)=1\). Monotonicity is non-strict.

3. **Exact all-zero input column.** For every \(g\)-wire basis label \(x\), using its public integer \(j\) and the all-zero label \(0^g\), both equalities hold:
   \[
   C_g[x,0^g]=\sqrt{F_g(j+1)-F_g(j)},\qquad
   C_g[x,0^g]=B_g[x,0^g].
   \]
   The difference is taken in the rationals, embedded in the reals, square-rooted with the nonnegative real root, then embedded in the complex numbers. This fixes amplitudes exactly, including zero amplitudes and phase, so computational-basis measurement gives probabilities \(p_g(j)\). At \(g=0\) the unique label is empty and its amplitude is 1. No equality of other columns, full unitaries, or primitive lists is asserted.

4. **Resources of \(C_g\) only.** With \(h=\max(g-1,0)\) (natural subtraction), the RY count is exactly \(g+h\), the CX count exactly \(2h\), and list length exactly \(g+3h\). Depth is **at most** \(g+3h\) under scheduling each gate one layer after the largest previous depth on its touched wires. Oracle calls are exactly zero. At width zero the list is empty and depth is zero; for positive widths the length is \(4g-3\). The target does not claim an exact positive-width depth, optimality, a cost for B0, or bounds on classical computation.
