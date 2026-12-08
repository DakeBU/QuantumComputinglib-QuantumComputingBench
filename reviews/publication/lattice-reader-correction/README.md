# A zero angle need not be padding

The [independent post-merge audit](post-merge-3bd14197.md) found a false converse in a docstring and its generated reader entry. No theorem or gate list changed. Unused levels are padded with zero, but used levels take the prescribed split angle, which can also be zero.

The [Lean counterexample](ActiveZero.lean) uses a nonnegative two-wire table of positive total squared norm. If the low bit is one, both children have weight zero: the level is active, yet its angle is literally `ExactAngle.rational 0`. To check the example from the project root:

```sh
lake env lean reviews/publication/lattice-reader-correction/ActiveZero.lean
```

| Module | Anonymous packet → blind decoding | Independent upstream-first comparison |
| --- | --- | --- |
| Rotation tree | [packet A](packet-a.md) → [decoding A](decoded-a.md) | [review A](review-a.md) |
| Ideal CDF reference | [packet B](packet-b.md) → [decoding B](decoded-b.md) | [review B](review-b.md) |

The [source-only reconstruction](source-first.md) was frozen before the reviewer saw either receiving module or blind result. Whole-module bindings cover ambient Lean source bytes, so the unchanged CDF file also received a new independent comparison. The earlier reviews remain historical records. This packet does not assert live deployment, an efficient CDF supplier or a post-merge seal for the corrected tree.
