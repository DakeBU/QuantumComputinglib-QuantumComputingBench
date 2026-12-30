# Independent reading of the fixed interfaces

Agent **decode28**. Scope limited to the supplied declarations and indexing conventions. This is a reconstruction of the statements only. Proofs and imported definitions were outside scope.

Packet SHA256 `3856707caae6838c4961ac7d489b0f475ecbd808d47e120b7c75865cb5f433c5`

Dimensions are natural numbers, indices start at zero, and matrices have complex entries. Write \(K_M(s,t)_{ij}=M_{tn+i,sn+j}\) for a block with data dimension \(n\). The first sector selects input columns and the second selects output rows. A supplied index forces its dimension to be positive.

## parallel_scaled

Take arbitrary square matrices \(U,V\) of sizes \(ld,re\), sectors \(a<l,b<r\), and real numbers \(\alpha,\beta\). The wiring sends \((ad+i,be+k)\) to \((ar+b)de+ie+k\) on both axes of \(U\otimes V\). With \(s=ar+b\), the conclusion for all \(i,j<d\) and \(k,h<e\) is

\[
 (\alpha\beta)K_{\mathrm{parallel}(U,V)}(s,s)_{ie+k,je+h}
 = (\alpha U_{ad+i,ad+j})(\beta V_{be+k,be+h}).
\]

The real factors act as complex scalars. The right side uses the flattened tensor product in the order \(U,V\). The statement covers zero and negative scales and requires no unitarity. It specifies only equal input and output sectors, so it cannot detect a reversal of the sector arguments. Either data dimension may be zero, giving an empty matrix equality.

## sandwich_block

Take arbitrary \(dr\)-square matrices \(P,Q\) indexed by pairs and any pairs \(z,w\) in the same index set. Write \(s(i,t)=ir+t\). The address of \(((i,t),j)\) is \(s(i,t)d+j\). The operator applies \(Q\) to the first pair, exchanges the two \(d\)-coordinates while retaining \(t\), then applies \(P^\dagger\) to the first pair. For all \(i,j<d\),

\[
 K_{\mathrm{sandwich}(P,Q)}(s(z),s(w))_{ij}
 =\sum_{t=0}^{r-1}Q_{(i,t),z}\,\overline{P_{(j,t),w}}.
\]

Thus the partial trace contracts equal second coordinates of the outer product of column \(z\) of \(Q\) with the adjoint of column \(w\) of \(P\). The input data index \(j\) enters the conjugated factor. Unequal sectors are allowed. The exchange is its own inverse, so this example alone cannot distinguish inverse permutation conventions. No normalization, Hermiticity or positivity is asserted for a general cross term.

## density_encoding

Take unitary \(P\) on the pair indices, any such index \(z\), and a \(d\)-square matrix \(\rho\). Assume
\(\rho_{ij}=\sum_{t<r}P_{(i,t),z}\overline{P_{(j,t),z}}\).
The four simultaneous conclusions are that the full \(d r d\)-dimensional sandwich with both preparations equal to \(P\) is unitary, its block from \(s(z)\) to \(s(z)\) equals \(\rho\) exactly, \(\rho\) is positive semidefinite, and its trace is one. The last two properties are conclusions. The marginal identity is a hypothesis. Existence of a preparation for an arbitrary prescribed density matrix is outside the claim.
