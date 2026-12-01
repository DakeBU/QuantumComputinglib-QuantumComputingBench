# Current-reference compatibility repair 002: bounded independent review

Reviewer: `agent-task:lean433-publication-audit`. Date: 2026-12-01.

Disposition: **ACCEPT for proof-only compatibility successors and focused screening; NOT admitted as current benchmark/protocol success.** This distinct review permits beginning the existing strict per-task authored replays. It does not approve a new input-generation tool, change an old allowlist, or certify fresh mathematical novelty/source decoding.

## Exact authority and boundaries

Runtime source is `32a5cc29db08839cd2429e0d60ad3a386c4223d7`, proof-input digest `88a2b07ab6ca13e7c19c4e84ef80660f724d20d438ca7b27770298c5c5cf305e`. Candidate 002 source is `fcbc5c535b5b9fcf75f166c6da0683916cf33fdb910f57bea6ca006de6a5bc55`; candidates manifest raw hash `a2a49407042946d86ea5c90008a8866e8744a66bc22b58816e2a637d3ef7a4cd`; preparation helper raw hash `92ed143e96c7abff9797eab4bd21539b861a53323e2818f0bcc3af4b3c241638`.

The frozen reference-input copy has canonical digest `497a3542d32b81b262381b4d80e01a69cdc6da378d32371b036c29ca06255a80` and raw hash `284a37a6b0cddc17e84913a1f3c441718e47a4bed6b1cfd83c171cf2375a59b3`. It is a comparison copy here, not trusted merely because its generator claims integrity. A separate reviewer rejected a newer input-tool attempt; that rejection is not bypassed by this review.

I independently read the unchanged original `challenge_task` construction and reconstructed all four learning tasks directly from `tracks/lean/learning-validity/v1/cohort.json` (raw `d49eac5bcc4e146a740801de7da016851d0ca57340aa9ebf1b22f29d6d4a129a`). SP114 comes directly from `tracks/lean/fixtures/graph-course-v1.json` (raw `983c1d0737d57392056f6c291ae2d1bf616b2a8e9c22a955b5f22cfcb8ff93b6`). Both and the original task/reference helpers plus historical receipts have identical Git bytes at old `b5373332e9cdc8e1b4cfe997ccd8966d95fcaed5` and runtime 32. Worktree bytes match after explicitly labeled LF normalization; raw and Git hashes are separately retained. Learning task hashes additionally match the old retained reference receipt.

Every original task equals its frozen failure-context task. The sole original-to-runtime task-field delta is the already-recorded `library_revision` from `f2cba045611a0d11c5995c29607569726bf1d6c5` to runtime 32. Every candidate task then equals that exact runtime task in all fields: targets, question, assumptions, conventions, polarity-derived root, contract, imports, universes, interfaces, graph dependencies/order, split, family, snapshot and status boundaries. All original proof strings equal the sealed original proofs; no old proof hash was refreshed. Complete hashes and literal diffs are in `../001-pre-review/observations-002.json`.

## Six individual semantic judgments

| Repair | Independent reason and preserved boundary |
| --- | --- |
| `b0c5d76c` finite Gram witness | Core 1 1 has row `(1,0)`, hence Gram 1. Boundary 2 produces mass 4, contradicting the unchanged claim of mass 1 for every boundary. `change` exposes the same finite sum and `Fin.sum_univ_one` evaluates the singleton. No normalization premise was silently added; polarity coverage remains decision-only. |
| `c947872c` finite Gram witness | Core 1 2 has its sole nonzero entry at output `(1,0)`. Gram is 1, while at literal output `(0,1)` the swapped formula is 1 and the actual `complexCore` is 0. Same witness, labels, rectangular dimensions and embedding; only finite-sum elaboration changed. |
| `d883d091` finite Gram witness | The same Core 1 1 gives a two-output/one-input map. `UU†` has diagonal `(1,0)`, so entry `(1,0),(1,0)` is 0, not 1. This does not deny the valid `U†U=1` input-space isometry. Same witness and complex conjugate orientation. |
| `badaa09e` inverse SELECT | `controlledSystemEquiv` preserves coefficient/selector and applies the selector's system permutation. Composing its inverse cancels the system exactly. The original failed final goal had literally identical conditional expressions on both sides; appended `rfl` closes only that definitional equality. Both product orders and arbitrary finite types, including empty cases, remain unchanged. No phase, nonempty, ancilla or resource premise added. |
| SP114 `rank_bridge` | Current `FactorsThrough` stores `∀ x y, F x y = ∑ i, A x i * B i y`, not a literal `F=A*B` field. Extensionality plus `Matrix.mul_apply` gives exactly that matrix equality, then the original rank-product/cardinality argument applies. This is the same bridge present in production `FactorsThrough.rank_le`. No finiteness assumption on rows or positive-degree premise added. |
| SP114 `factorization` | Same Taylor-coefficient factor A and monomial factor B with width `d+1`. The current witness goal is pointwise: `intro x y; exact qcb_step_expansion ... x y` has exactly the existing expansion dependency. Replacing `ext`/product simplification changes representation handling, not the polynomial identity, width, index sets or task graph. |

The first five repair records are byte-for-byte equal as JSON objects between candidates 001 and 002. Only the sixth factorization proof was added in 002. Expansion and root proofs remain exactly original. The independent check reconstructs the complete eight-theorem source byte-for-byte from the original targets and selected proofs; no concealed target substitution is accepted.

## Actual failure and focused execution

All four original learning failure harnesses and the course rank-bridge failure harness were read and hash-checked against their failure packets. These remain `IMPLEMENTATION_FAILED`, not mathematical refutations. The original course batch stopped at rank_bridge: later obligations were not thereby successful.

Candidate 001 source `37d7bc8981b4973cc943b0c4277ad1e3d6bcd5ca1e62348e4a2ece388d33007a`, archived helper `31e9d736b1011516c23bb4f84d0856bfd9aa214c13f0a3d12954ce7c20736244`, and failed log `946c789f7c1f3164bb7fc729a79fca50d26b2f36fbb36c8c76c3b95c87676e5e` are retained. Its `ext` on a universal pointwise goal failed; factorization and root contain `sorryAx`. Exit 1 remains a failed run, despite six earlier ordinary axiom outputs. The sixth repair addresses this actual failure rather than retroactively relabeling it.

Parent then performed a fresh 002 focused run, recorded by receipt `9856de481bedefd6d3559013313fe37a32c85c77c08e296376279001dd20b2d8`: actual exit 0, about 19.079 seconds. I read its execution helper (`c97af21d3e96e995bb066360bf18163fb9cb504b189831765b37aa1ad1eb948d`) and independently checked the receipt against exact candidate bytes, scrubbed output (`9594f1e19efb76c251470ed5af6fd88f700c096d1415a24665364b17f9e2d0ab`), gate (`1d65c5914f0f48b027a7b8776fae241d58455cd47931cbbabc40f6b22693aaca`), current proof-input digest and the two recorded direct provider byte hashes. Reversing the documented path scrub independently recovers the reported raw-output hash `cc7a84488df46b778e26dbe595ef108d5e11cde6c7af4ac989e3a0e5be6e8a94`.

All eight expected names occur exactly once and each reports exactly `{propext, Classical.choice, Quot.sound}`; no `sorryAx` or error. This is evidence from the supplied actual execution, not a compile launched by this reviewer. Before/after stability is the execution helper's observation; I additionally checked the present matching bytes. Inherited providers, local Verso changes warning and unused-variable warnings are explicit, not evidence of a clean dependency rebuild or isolation. The gate records Lean 4.33.0.

## Required next gate and nonclaims

The focused file uses union imports, shared universe declarations, globally declared course lemmas and inherited provider caches. It is NOT a qualifying per-task authored replay. Require the exact individual task imports/universe parameters, allowed proof successors, declared dependency closure/order, submission, final replay and original controls through the existing strict verifier/session workflow. Do not relax verifiers, scoring, splits or old allowlists. Successors belong only in a separately versioned current-reference packet after that evidence passes independent review.

No production/source/old-evidence changes or Lean invocation were made by this reviewer. There is no claim of current cohort/QA/benchmark success, model performance, learning gain, fresh source-blind decoding, new mathematical root, ROOT or PURIFIED status. Source-association reviews 001/002 remain distinct and unchanged.

Evidence location aliases are portable: `repo:` means the repository, `work:` means the supplied private evidence root, and `runtime:` means the supplied runtime checkout; no absolute private path is published. Static observations are under `repo:reviews/lean-433-integration-20261201/reference-compatibility/001-pre-review/`; focused observations and the review receipt are beside this report. Private candidate/failed-run inputs retain their original `work:lean433-learning-repair-20261201/` and `work:lean433-course-reference-20261201/` relative paths.
