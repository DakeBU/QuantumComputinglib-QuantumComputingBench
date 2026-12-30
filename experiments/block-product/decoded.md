# Independent decoding of SignalProduct

Decoded by AI agent /root/decode27 from INTERFACES.md alone.
Input SHA-256 is 8025b06e2ddf28d9ae68c6011ba8e12d22df5a9651175f68a9e15a3950f6c6ed.

All dimensions are natural numbers, with indices starting at zero. Matrices are complex and act on columns, so the right factor acts first. All norms are Euclidean operator norms. For an \(sd\times sd\) matrix \(T\), write
\[
K_T(p,q)_{ij}=T_{qd+i,pd+j},\qquad 0\le p,q<s,\quad 0\le i,j<d.
\]
The first sector \(p\) is the input and the second \(q\) is the output. Write \(K_T(p)=K_T(p,p)\).

## Separate sector registers

Take \(U\) of size \(\ell d\times\ell d\) and \(V\) of size \(rd\times rd\). Pack the left sector \(a\), right sector \(b\), and data index \(i\) as \((ar+b)d+i\), where \(a<\ell,\ b<r,\ i<d\). In these coordinates the lifts are
\[
L_{abi,a'b'j}=\mathbf1_{b=b'}U_{ad+i,a'd+j},\qquad
R_{abi,a'b'j}=\mathbf1_{a=a'}V_{bd+i,b'd+j}.
\]
Thus \(W=\mathrm{separate}(U,V)=LR\) applies \(V\) on the right sector and data, then \(U\) on the left sector and the same data.

1. **separate_unitary.** If \(U,V\) are unitary, then \(W\) is unitary.
2. **separate_block.** For arbitrary \(U,V\) and every \(a,b\), the joint diagonal block is exactly \(K_W(ar+b)=K_U(a)K_V(b)\). This identity requires no unitarity.
3. **separate_error.** Suppose \(U,V\) are unitary. For any \(a,b\), any \(d\times d\) targets \(A,B\), positive real \(\alpha,\beta\), and real \(\delta,\varepsilon\), assume
   \[
   \|A-\alpha K_U(a)\|\le\delta,\qquad
   \|B-\beta K_V(b)\|\le\varepsilon.
   \]
   Then
   \[
   \|AB-\alpha\beta K_W(ar+b)\|
   \le\alpha\varepsilon+\beta\delta+\delta\varepsilon.
   \]
   Real scales act as complex scalars. The errors measure distances after scaling the blocks. The targets need not be unitary.

## Shared sector register

**shared_error.** For any \(a<s\), let \(U,V\) be unitary \(sd\times sd\) matrices and \(A,B\) unitary \(d\times d\) matrices. Both input blocks use sector \(a\) and scale one. For real \(\delta,\varepsilon\), if
\[
\|A-K_U(a)\|\le\delta,\qquad \|B-K_V(a)\|\le\varepsilon,
\]
then the ordinary product on the same register satisfies
\[
\|AB-K_{UV}(a)\|\le\delta+\varepsilon+2\sqrt{\delta\varepsilon}.
\]
This bound makes no general assertion that \(K_{UV}(a)=K_U(a)K_V(a)\).

In both bounds the hypotheses imply nonnegative errors, with no stated upper cutoff. The bounds are finite-dimensional and require no limiting process. Both give exact recovery at zero errors and vanish as both errors tend to zero for fixed scales. There are no explicit positivity assumptions on dimensions, though choosing a sector requires its range to be nonempty.
