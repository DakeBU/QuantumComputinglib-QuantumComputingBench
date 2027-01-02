# Blind semantic comparison

All five interface statements and their independent readings match the contract.
The decoded $C_M$ is the contract's $P_M$. Both average the marked weight
of the same coherent run uniformly over $0 \le k < M$, starting at $Ux$.

1. **`window_identity` matches.** The angle uses the actual initial weight.
   The sign and factors agree for every positive $M$. At $p=0,1$ the
   identity becomes $0=0$. The decoded endpoint weights follow from the
   upstream coherent action.
2. **`window_cost` matches.** One initial forward call and one inverse and
   forward call per round give $2k+1$. Its mean is $M$ and each count is
   at most $2M-1$. Attainment at $k=M-1$ is a direct arithmetic consequence.
3. **`guaranteed` matches.** For $0<L\le p$, the ceiling depends only on
   $L$. Both strict budget bounds and the closed probability interval
   $[1/4,1]$ apply to this single window, including $p=1$.
4. **`repeated` matches.** The failure power is bounded by $(3/4)^t$
   for all natural $t$, including zero. Fresh independent trials justify
   the probability interpretation.
5. **`clean_guarantee` matches.** The same arbitrary signal label selects
   the clean input and the marked output sector. For any normalized
   system column, a positive lower bound on the actual clean output's
   squared norm suffices for mean success of at least $1/4$.

## Review limits

AI formalizer `/root`, AI decoder `/root/decode44` and AI comparator
`/root/compare44` share a model family. This blind review checked the
three files below and the linked coherent contract and interface.
It did not inspect proofs or verify compilation, sampling, independence
or physical query accounting.

## SHA-256

```text
4ccd2eab26b8dbe13d56013680cf8a798533e27e4975479cd36a3d55f2b4a532  CONTRACT.md
20ba06865430900b02959ad8ce5276c078d58f1b0f4b34f4ea1cb2c8d8930c62  INTERFACES.md
043bb7e553d85e788c7f690d0de42a79dd40d1cc93e7da8a6c57a8ff6d98398b  decoded.md
```
