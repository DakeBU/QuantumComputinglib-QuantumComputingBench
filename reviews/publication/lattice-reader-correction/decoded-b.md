# Packet B — exact preparation from rational increments and primitive counts

Independent decoder: `/root/two_module_blind_decoder`. I read both named packets in full and computed SHA-256 over their raw bytes. I did not consult a repository, implementation, proof transcript, paper, prior review, other chat, or web source.

`packet-b.md`: 2,202 bytes; SHA-256 `04bf94bb57edd8d03f8ba674a76f0fa46a17d8f8b211e0a7bee21d1eb69ba1dc`. Printed module identifier: `a1d8e9069b09a9a58e25155b6dda0024d64afe7ecb300e9f54663c441a078be5`. Opaque receiving binding supplied for archiving: `343d4988b9c9b1a6d69ceb9f3e0422fa13de71114523945a2510e88a340ccd51`. Neither the printed module identifier nor the supplied binding is an independently computed module or tree hash.

`idx` interprets wire 0 as the least significant bit: \(\mathrm{idx}(x)=\sum_{i<g}2^i x(i)\), with value zero at width zero. `rev` reverses the order of wire indices. A dyadic interval has rational increment \(I(F,d,r)=F((r+1)2^d)-F(r2^d)\). At prefix \(x\) of depth \(b\), the table takes \(d=g-(b+1)\) with natural, saturating subtraction and \(r=\mathrm{idx}(\mathrm{rev}\,x)\). Its \(p=I(F,d,2r+1)/I(F,d+1,r)\) is the **right-child** increment divided by the whole parent increment. Division is rational and is zero for zero denominator. The exact real angle is \(2\arcsin\sqrt p\), after coercion to real. For a monotone \(F\), positive-parent ratios lie in \([0,1]\); a zero parent has two zero increments and selects angle zero. A zero right child gives angle zero on a positive parent, and a right child carrying all positive parent mass gives angle \(\pi\).

`T` is empty at width zero. Each new level executes the lifted earlier list, then its exact prefix-controlled standard \(R_y\), whose target-zero column is \((\cos(t/2),\sin(t/2))\). `C(g,F)` renames **every wire operand of every instruction** in that list by the width-\(g\) reversal permutation. This is a static relabeling, not a reversed list, an appended SWAP network, or an extra output register. The reversed prefix used in the table and the physical wire relabeling are distinct operations.

The displayed interfaces give these outputs:

1. For **every** \(g\in\mathbb N\) and \(F:\mathbb N\to\mathbb Q\), assuming \(F\) is monotone on the naturals and \(F(0)<F(2^g)\), every output row \(x\), in column \(0^g\), has exact real nonnegative amplitude
   \[
   \sqrt{\frac{F(j+1)-F(j)}{F(2^g)-F(0)}},\qquad j=\mathrm{idx}(x).
   \]
   The fraction is formed in the rationals, then coerced to real for the square root, then to complex. Thus measurement probabilities are the normalized **increments**, not the values of \(F\). The denominator is the endpoint difference; \(F(0)\) need not be zero and the endpoint difference need not be one. Flat individual intervals are allowed; a flat whole range is excluded by strict endpoint growth. At \(g=0\) the empty circuit gives amplitude one under the stated \(F(0)<F(1)\) hypothesis. The assertion is for the zero-input column, not the action on other inputs.
2. For **every** \(g,F\), without monotonicity or growth hypotheses, the chronological list has exactly \(2^g-1\) RY instructions and \(2(2^g-1-g)\) CX instructions, with natural subtraction. These are syntactic tag counts, even for zero angles. A \(b\)-control block contributes \(2^b\) RYs and \(2(2^b-1)\) CXs: the base emits one RY and no CX; each successor duplicates the lower-control block counts and adds two CXs. Summing the blocks at \(b=0,\ldots,g-1\) gives the stated totals. Lifting and renaming preserve tags. At \(g=0\) both totals are zero; at \(g=1\) they are one and zero.

The formal circuit has exactly \(g\) wires and no extra circuit fields. Neither interface delivers a method or complexity bound for evaluating \(F\), finite-precision synthesis of the real angles, an approximation guarantee, circuit depth, optimality, or a continuous-distribution loading theorem.
