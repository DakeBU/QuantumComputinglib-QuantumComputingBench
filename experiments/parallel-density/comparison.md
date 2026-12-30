# Source comparison

Agent **compare28** checked the independent decoding against the fixed
interfaces, contract, both cards and the local Gilyén–Su–Low–Wiebe v1
PDF, printed pp. 41–42. All three statements agree with the decoding.
This review covers statements only.

## Verified SHA-256 digests

* INTERFACES.md matches the packet recorded by decode28
  3856707caae6838c4961ac7d489b0f475ecbd808d47e120b7c75865cb5f433c5
* decoded.md
  97536c8dc98546d7acdd2481a9bea88e659df113c311fac1f1cc7f0202d4c2e1
* Primary PDF matches the contract
  0326a3de56b10c9805074031a827b1ac4c5ee526c5ad362096adfbacc261c60d

## Tensor card

Both axes send \((a,i,b,k)\) to \((a,b,i,k)\), with flat index
\((ar+b)de+ie+k\). This preserves the order of the data factors.
For unitary inputs with positive scales and zero sectors, the decoded
product gives the card's exact block with scale \(\alpha\beta\).
Signal sizes \(2^u,2^v\) give \(u+v\) signal qubits. This indexing is a
local derivation. The identity allows arbitrary matrices, real scales
and empty data spaces. Diagonal sectors cannot test input versus output
order. Full tensor unitarity and a witness against omitted wiring require
separate evidence.

## Density card and Lemma 45

Definition 43 selects the all-zero block of a unitary. Lemma 45 on p. 41
uses forward \(G\) on the right and \(G^\dagger\) on the left. The first
proof display on p. 42 prints a second adjoint on the right, inconsistent
with the prepared ket in the next line. The interface follows the statement.

Let \(F\) exchange environment and prepared system. Set \(P=FGF^{-1}\),
\(d=2^s,\ r=2^a\), with \(r\) the environment dimension, independent of
Schmidt rank. The local exchange sends \(((i,t),j)\) to \(((j,t),i)\).
The decoded entry \(\sum_t Q_{(i,t),z}\overline{P_{(j,t),w}}\) has input
sector \(z\), output sector \(w\), and contracts the untouched environment.
The exchange is self-inverse, so it cannot test permutation direction.

Taking \(Q=P\) unitary and \(z=w=(0,0)\) recovers the card's marginal
and the lemma's \((1,a+s,0)\) encoding. The local statement assumes the
marginal identity and concludes unitarity, exact block equality, positive
semidefiniteness and trace one. It allows finite nonempty dimensions and a common
selected sector. General cross terms carry no density guarantee. Preparation
existence, implementation costs, approximate errors and the contract's
negative tests fall outside this statement review.
