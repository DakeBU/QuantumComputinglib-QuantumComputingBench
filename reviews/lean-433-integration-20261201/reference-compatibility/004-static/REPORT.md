# Complete successor candidate 003: scoped static follow-up

Reviewer: `agent-task:lean433-publication-audit`. Date: 2026-12-01.

Disposition: **ACCEPT all eleven proof successors for bounded static compatibility; actual execution and strict protocol admission remain pending.** No production source, original reference task, old receipt or verifier was changed by this reviewer. No Lean/build was launched.

## Exact candidate and preserved rejection

This is a new review of `work:lean433-learning-repair-20261201/complete-successors-003/`, not an amendment to the failed candidate 002. Repairs raw SHA256: `de9fd27e9eaa17d6a98f40b389677893a81ea4999ad55a4e4debb4670e690763`. Candidate-inputs raw SHA256: `4019c2616ba98b4f4de443070e0a37c21b654b5c9a561ed422d81b3896489de0`. Candidate canonical digest: `0347e432d1252b9cd91b45e2612d98d66a84339bdac6e926dcb7c2a6de5cdf70`. Preparation helper raw SHA256: `00f355e7f059dc4bf26916e1d996c815e6af45d93d5d4d117505c2ef1757eff3`.

The preceding independent partial-rejection receipt remains `10fbadc8f60e604f6983d26adc5a80864a9ce1db9a496570ca81e4d2f1e90e16`, under `../003-static/`. Its bound report, observations and checker are unchanged. Candidate 002 SP114 constructed proof `12149ab08d9dd2b4297dba28b783cbceffd76c7550fced9173096143286e1152` remains rejected. Parent subsequently reported completed preflight-003 exit 1, about 72.598 seconds, with only the independently observed hF error; this is not converted to success.

## The one new mathematical compatibility judgment

Candidate 003 changes only SP114 `controls.constructed_whole_root` proof at its previously failed `hF` bridge:

```lean
  have hF : (fun x y => p.eval (row x + col y) : Matrix α β ℝ) = A * B := by
    ext x y
    rw [Matrix.mul_apply]
    exact he x y
```

After extensionality, rewriting `Matrix.mul_apply` exposes precisely the finite coefficient/monomial sum supplied by `he x y`; the existing local A/B definitions reduce to the same functions. This is the same bridge shape already inspected in the accepted rank-bridge repair and in production `FactorsThrough.rank_le`. The explicit pointwise FactorsThrough witness separately supplies the same `he`; the matrix equality remains available for the unchanged rank-product/cardinality argument. No new premise, width, finiteness requirement, Taylor identity, witness, output, quantum claim or resource assertion is introduced. The new complete constructed proof hash is `43a5e767a7758d89eb677687452887120afa65eb84211534d9c053d3662e7e55`.

I checked exact complete-object equality, not merely the displayed diff. The repairs manifest differs from 002 only in this candidate proof/string hash and preparation-helper hash. The helper differs only by the guarded exact-original-line replacement for hF. The entire candidate-input object differs only in the same proof field, its one existing root allowlist slot, and the recomputed candidate digest. All eleven original tasks/proofs, every other case and negative control, list extent/order, universe/import/dependency fields, source/graph contract, prose, assumptions and splits are identical. No new authority is inferred from the candidate's digest.

## Retained ten judgments and authority

The other ten successors retain the exact previous bounded static dispositions: six original learning/SP114 repairs unchanged from independent review 002; SP120 search-ledger and embedded constructed ledger use the literal guard with unchanged exact-real operation accounting; BE104 compiler and embedded compiler add only nil-case definitional reflexivity. SP120 still excludes natural-index/bit costs, precision/runtime and quantum resource conclusions. BE104 still distinguishes full phase-aware denotation from the inherited bare circuit, retains stored phase `45*pi/8`, the inverse-phase bare formula, nontrivial phase and bare-circuit inequality; no global-phase quotient was substituted. Full mathematical reasons and original sealed source/control bindings remain in `../003-static/REPORT.md` and `observations.json`.

Source authority remains the unchanged sealed original fixtures and frozen source-input bundle `497a3542d32b81b262381b4d80e01a69cdc6da378d32371b036c29ca06255a80`, not a new input-generator claim. Runtime mathematical source remains `32a5cc29db08839cd2429e0d60ad3a386c4223d7`, proof-input digest `88a2b07ab6ca13e7c19c4e84ef80660f724d20d438ca7b27770298c5c5cf305e`. The earlier invalid changed-copy envelope 001 and rejected proof candidate 002 remain historical failures; source tasks were not re-signed to authorize them.

## Execution boundary

Parent's separate preflight-004 candidate source is announced as `4284d335445c8dc073d52d790ff1eb473014010533a7eca2d7ce0f9565d0a338`: 45 tasks/203 positives, union imports and separate DAG/control namespaces. This static receipt does not assert its execution result, test-source correctness, fresh providers, isolation or protocol qualification. A passing aggregate screen would still not replace exact per-task authored submissions, final replays, dependency closure/order, frozen imports/universes and negative/control checks through the unchanged workflow.

This review approves validation of a separately versioned compatibility candidate, not publication/current QA or benchmark success. No source-blind decode, novel mathematical root, model performance, ROOT or PURIFIED status is claimed. Portable paths use `repo:`, `work:` and `runtime:` content-root aliases.
