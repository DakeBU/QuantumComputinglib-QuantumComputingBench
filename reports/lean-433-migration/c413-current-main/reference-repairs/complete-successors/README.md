# Eleven bounded Lean 4.33 reference-proof successors

This is an additive compatibility checkpoint, not benchmark admission or a new
quantum construction. The six earlier repairs remain in the parent directory.
Five additional proof slots repair an exact-real search recurrence, its
standalone control, the phase-ledger compiler's empty-list case and its control,
and the standalone polynomial-rank control. No task target, import, supplied
dependency, question, split, score or production verifier is changed.

`003/repairs.json` is the selected eleven-slot candidate. Its SHA-256 is
`de9fd27e9eaa17d6a98f40b389677893a81ea4999ad55a4e4debb4670e690763`.
`003/candidate-inputs.json` is an explicitly separate candidate projection
(`4019c2616ba98b4f4de443070e0a37c21b654b5c9a561ed422d81b3896489de0`).
The creation-time pending/not-compiled fields are retained unchanged. The
generator is `complete_successor_candidates.py`
(`00f355e7f059dc4bf26916e1d996c815e6af45d93d5d4d117505c2ef1757eff3`).

These candidates were prepared against the original input001 task corpus.
Input001 was subsequently rejected for an API helper-binding defect, not for
different task contents. Any later admission must independently match every
selected task/proof against the accepted input002; the old input001 digest is
not an admission authority and has not been silently replaced.

Preserved predecessors:

- `001`: unexecuted prototype with incorrectly inherited bundle metadata,
  rejected in its exact `INTEGRITY-NOTE.json`; never used as a runtime packet.
- `002`: separately versioned candidate with one incomplete matrix-product
  control. The distinct static review did not accept that slot.
- `003`: the corrected pointwise-to-matrix control; all eleven proof-only
  changes received a [bounded independent static review](../../../../../reviews/lean-433-integration-20261201/reference-compatibility/004-static/).

`preflight-002`, `003`, and `004` retain exact generated screening sources and
creation-time manifests. The parent observed native Lean exit codes 1, 1, and
0, respectively. The last screen took about 76.52 seconds and included 203
positive obligations/standalone controls from 45 tasks. It used union imports
and is **not** per-task protocol qualification, axiom admission, a cold-start
benchmark, or evidence of model/search performance. Raw compiler logs remain
private because they contain local source locations; their hashes remain in
the retained run evidence. Full per-task execution and fresh-root/control
receipts must be supplied separately before accepting these versions.

All historical failed runs, original references/allowlists and earlier reviews
remain unchanged. Nothing here closes the Hermite finite-bit resource ROOT or
changes main's publication status.
