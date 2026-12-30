# Independent comparison of SignalProduct with arXiv:1806.01838v1

AI reviewer `/root/compare27` checked the interface against the decoding and inspected rendered pages 41 and 46–48 of Gilyén, Su, Low and Wiebe, including footnote 25. A full-text scan for standing norm hypotheses included the preliminaries and the introduction to §4.1. Input SHA-256 digests follow.

```text
8025b06e2ddf28d9ae68c6011ba8e12d22df5a9651175f68a9e15a3950f6c6ed  INTERFACES.md
8116cd087a9d8417dd987c389919148b962402eeb7f46227750090b23b0b1e62  decoded.md
0326a3de56b10c9805074031a827b1ac4c5ee526c5ad362096adfbacc261c60d  primary.pdf
```

## Conventions and dimensions

The decoding matches all four interface statements. With \(J_p x=|p\rangle\otimes x\), the block \(J_q^*T J_p\) has row \(qd+i\) and column \(pd+j\). The first argument denotes input. Definition 43 (p. 41) takes \(p=q=0\) and measures operator-norm error after scaling. For source qubit counts \(s,a,b\), set \(d=2^s,\ell=2^a,r=2^b\), or use shared sector count \(2^a\). Decoded sector indices are basis labels, distinct from source qubit counts. Arbitrary diagonal sectors follow by relabeling. General finite sizes, including empty dimensions where well typed, extend the qubit setting. The source uses \(\mathbb R_+\) and gives exact cases on p. 41. The interface requires positive scales and the hypotheses force nonnegative errors, with no upper cutoff.

## Separate registers, §4.4 and Lemma 53

In left, right, data order the joint index is \((pr+q)d+i\). Footnote 25 requires each lift to preserve the other ancilla. Thus \(V\) acts first, then \(U\), on common data. The left lift needs a register permutation to write it with a leading identity. Both lifts preserve unitarity. In the joint diagonal block their two identity factors fix both intermediate sectors, leaving exactly \(K_U(p)K_V(q)\) even for arbitrary matrices. These are the structural claims of separate_unitary and separate_block.

**The separate_error estimate differs from Lemma 53.** Put \(X=\alpha K_U(p)\), \(Y=\beta K_V(q)\). The proof on p. 47 bounds \((A-X)B+X(B-Y)\) using \(\|B\|\le\beta\). I found no such standing hypothesis. The exact illustration on p. 40 imposes no extra condition on approximate encodings. The observation after Definition 43 gives only \(\|B\|\le\beta+\varepsilon\). Since \(\|X\|\le\alpha\), this yields
\[
\|AB-XY\|\le\delta(\beta+\varepsilon)+\alpha\varepsilon.
\]
The decoded bound includes the mixed term omitted in print. For identity encoders and \(A=(\alpha+\delta)I,\ B=(\beta+\varepsilon)I\) on one data qubit, both input errors are attained and the output error equals this bound. Positive errors therefore violate the printed estimate. Adding \(\|B\|\le\beta\) suffices for the printed bound.

## Shared register, Lemma 54

The shared_error estimate agrees with pp. 47–48 for unitary targets and encoders, unit scales and one common sector. Unitarity of \(UV\) and \(AB\) follows separately by closure. Write \(J=J_p\), \(Q=I-JJ^*\). Inserting \(JJ^*+Q\) splits the compression into the product of blocks, within \(\delta+\varepsilon\) of \(AB\), and \((QU^*J)^*(QVJ)\). The left leakage vector on p. 48 needs \(U^*\) where the display uses \(U\). For a unit vector, the retained component has norm at least \(\max(0,1-t)\) by comparison with the target adjoint on the left or target on the right. Squaring requires this truncation when \(t>1\). Hence the squared leakage is at most \(1-\max(0,1-t)^2\le2t\) for each error \(t\). Their norm product contributes at most \(2\sqrt{\delta\varepsilon}\), as decoded.
