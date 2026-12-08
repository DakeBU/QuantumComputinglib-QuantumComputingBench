# Candidate evidence: the CDF reference circuit

**Checked subject:** [`faf019f6`](https://github.com/DakeBU/QuantumComputinglib-QuantumComputingBench/commit/faf019f634bb3c4d5d46afd1f0b3b2fadacb543b). This is a pre-merge record. The [lesson](../../../../docs/lessons/lattice-cdf.md) and its independent [semantic review](../../../../reviews/publication/lattice-cdf/reviewer-artifact.md) distinguish the exact ideal column from the cost of implementing it.

| Check | Observed result |
| --- | --- |
| [Native Lean gate](lean-gate.json) | Lean 4.33.0 on Windows. The library, tests and all 206 explicit module targets passed, using an existing dependency cache. |
| [Primitive replay](../../../../experiments/anthropic-lattices/cdf-ideal/executable/library-observed.json) | Two three-wire lists were bound by Lean to the library circuit and replayed against signed amplitudes. Mutating an unoccupied branch passes the amplitude test but fails the kernel gate-list equality check. It is not evidence of uniform finite-bit synthesis. |
| [Paired QA and graph](pair.json) | The frozen 4.33 edition ran 104 tests, the live edition 102. Each ran its own validation and smoke commands ([frozen](qa-frozen.json), [live](qa-live.json)). All 472 protected node references and all old edges with multiplicity survived. No new gold answer, question, or model run. |
| Reader output | The candidate research and QA pages were generated from its native Lean gate. The methods page and the StatePreparationWiki each contained exactly one worked-example link to the lesson **at the checked commit**. All five CDF declarations linked to the correct source file at that same commit. The QA site check covered 355 pages. |
| [Research reader in Edge](research-browser.json) | 42 route, screen-width and theme combinations passed. This invocation did not request Blueprint search or manual visual review; the receipt explicitly records both boundaries. |
| [QA reader in Edge](qcb-browser.json) | 294 route, viewport and theme combinations and 198 core mobile pages, zero failures. The report binds the reader to `faf019f6`. This was a real browser run on the local candidate site, not manual visual review or evidence of public deployment. |
| Upstream identity | Re-enumerating the pinned upstream commit reproduced the tracked manifest byte for byte (SHA-256 `df167a55347689f575158694037b8287bb3e2b0a2834a52211d946b312e5659e`); ten inventory regression tests passed. This is not an upstream Lean replay. |

To reproduce, check out the candidate commit and have the repository's pinned Lean toolchain, dependencies and Python environment installed. The paired QA command takes a **separate clean checkout** at `c9f132c40f6f534b77ff1488980bff3269d89d46` and a new output directory outside both checkouts.

```sh
python -B website/scripts/run_lean_gate.py
python -B scripts/generate-aspbe-catalog.py --check
python -B website/scripts/check_research_publications.py --base e70891228d8e0b620ad10ca07c966c6fcd013ef1
python -B experiments/anthropic-lattices/cdf-ideal/executable/check_library_trace.py
python -B -m website.scripts.qcb_epoch_pair --frozen FROZEN_CHECKOUT --output FRESH_OUTPUT
```

The publication base above is the exact prerequisite rotation-tree revision, not permission to merge into an older base. This packet does not certify a local full Blueprint render, hosted deployment or post-merge purification. There is no polynomial gate claim: the listed circuit still emits exactly $2^g-1$ RY instructions.

**Preserved base-mismatch result.** The [first candidate push check](https://github.com/DakeBU/QuantumComputinglib-QuantumComputingBench/actions/runs/48024097220/job/147332251996)
failed the publication binding against then-current main (`c9f132c4`). That diff
contains both the rotation-tree module and the new CDF module. The older
rotation-tree review does not bind the enlarged ambient proof tree. Against
the actual prerequisite (`e7089122`) only CDF changed, and its own whole-module
binding passed. Integrate the prerequisite first, then recheck the real merge
base. Do not reseal the old review, suppress the failure, or count the
prerequisite-relative pass as authorization for a two-module merge.
