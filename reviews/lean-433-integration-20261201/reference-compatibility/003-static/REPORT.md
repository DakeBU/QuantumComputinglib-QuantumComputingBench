# Complete successor candidate 002: bounded static review

Reviewer: `agent-task:lean433-publication-audit`. Date: 2026-12-01.

Disposition: **PARTIAL REJECT: SP114 standalone constructed control is incompletely repaired.** The other ten proof successors have bounded static acceptance, including the six unchanged successors reviewed earlier. No aggregate compile/protocol/benchmark acceptance is issued. This is an implementation defect, not a mathematical refutation or a reason to change any task.

## Frozen inputs and independent equality checks

`work:lean433-learning-repair-20261201/complete-successors-002/repairs.json` raw SHA256 is `fa305b921e316bc9147013c0ee53327bfce4388f786a1ed6829266a141aa2fca`; `candidate-inputs.json` raw SHA256 is `5af8be39e9fe31a7cf495581fabc827c0cbc38ee506aa0abb013dbcf3f971cee`. Its distinct candidate canonical digest is `701d257015cd8d3ef4c128389a0240050ef73e8b5309ebf641ccbe9b5da55d67`. Preparation helper read for this review had raw hash `fd11a0b8f7f9b61d5c945b16d29e7fdc5e9962daf9160c8a6b82bbd591d0459e`; search-ledger helper had raw hash `f3a118d610c2fe9ffa799af249610b27a396d87e07fcfb26a2340e4461bbb6c2`.

I independently reconstructed the entire changed candidate from the frozen original reference-input copy, canonical `497a3542d32b81b262381b4d80e01a69cdc6da378d32371b036c29ca06255a80`, raw `284a37a6b0cddc17e84913a1f3c441718e47a4bed6b1cfd83c171cf2375a59b3`. The equality check allows exactly eleven original proof-string replacements and replacement of exactly the same existing string in its existing per-node allowed-proofs slot, plus the explicitly separate candidate envelope. It checks the whole resulting object, so every task, all other cases, controls, negative controls, ordering, list lengths, imports, universe parameters, dependencies, targets, contract fields, prose, assumptions, split and metadata remain unchanged except those listed substitutions/envelope fields. There is no allowlist expansion or verifier modification.

The original course-v1/v2/v4 fixture bytes are equal at historical `b5373332e9cdc8e1b4cfe997ccd8966d95fcaed5` and runtime `32a5cc29db08839cd2429e0d60ad3a386c4223d7`. Their exact original references, controls and original allowlist construction match the frozen copy. Affected tasks match those original sealed tasks with only the previously frozen library revision substitution. This does not trust a newly claimed input-generator integrity result. Current relevant production definitions were also matched against runtime 32 Git blobs.

The first six repair records equal the earlier accepted six exactly, apart from adding explicit `category=references` and `key=node_id`. The earlier independent receipt `25bec75bd2457918f0d4d0cd39730c727c7f6d3ec04dac157c8a96eca8a360a7` and every file bound by it still match. Its limited scope is retained: ordinary focused compile is not per-task protocol admission. The SP120 search-ledger record is exactly the separately retained candidate plus its explicit category/key, not a different proof.

## Five newly inspected proofs (four extras plus SP120 search ledger)

| Proof | Static disposition and reason |
| --- | --- |
| SP120 `references.search_ledger`, `fe61df...` to `da4108028d72f14ec1207573487abb9fedcc6eb18d754a117e619bf871cc3d31` | ACCEPT static only. Replaces tactic `split` by cases on the literal production guard `lower + span / 2 < -1`. Each branch executes exactly one division, one addition and one comparison, then one recursive call. The base case still makes one comparison. Thus `2*remaining` field operations and `remaining+1` comparisons are unchanged, and producer initialization still adds two field operations. No positivity premise for arbitrary lower/span is introduced into this ledger theorem. Exact-real comparisons/field operations remain the cost model; natural-index arithmetic, bit complexity, runtime, precision, gates, ancillae and cleanup remain outside this certificate. This is the same explicit guard used by current production `search_cost`. |
| SP114 `controls.constructed_whole_root`, `af0689...` to `12149ab08d9dd2b4297dba28b783cbceffd76c7550fced9173096143286e1152` | REJECT incomplete implementation. The newly explicit pointwise witness correctly matches current `FactorsThrough`, and retains the same Taylor A/B factors and width `d+1`. However its earlier `hF` proof still uses the exact failing `simpa only [Matrix.mul_apply, A, B] using (he x y)`. Original actual standalone diagnostics report both the hF failure and the final tuple mismatch. Only the latter was repaired. The same hF error is now visible at preflight-003 line 276. |
| SP120 `controls.constructed_whole_root`, `197a60...` to `b32e9a85d7f447e829995b960f4d38fe3a5576624c3d961ac8ad74e10e3db266` | ACCEPT static only. Only the embedded search-ledger proof changes to the same explicit guard cases above. Interval invariants, cutoff index correctness, `L>0`, initialization, endpoint and n=0 treatment, four exact field/comparison counts, and their omission boundaries are literally retained. The whole-root control remains a standalone local proof, not a sibling-DAG dependency substitute. |
| BE104 `references.be104_compiler`, `a1bbc9...` to `cf328add938613fe7cb6d59da804ce4dc30cc3ffb89cf23e3555061329070bc1` | ACCEPT static only. The original nil-case diagnostic has literally identical `if row=column then 1 else 0` expressions. Appended `rfl` closes exactly that definitional equality. Gate/list induction, chronological multiplication order, and full phase-aware denotation remain unchanged. In production, the nil program has empty circuit and zero stored phase; this does not erase nonzero phases for nonempty programs. |
| BE104 `controls.constructed_whole_root`, `6efd24...` to `eec71f35a45a7555c02b7c68c32fad92f6c3e0f0459659b486f3ce6df47a9969` | ACCEPT static only. Adds only the same `rfl` to the nested compiler nil case. All remaining local proofs are byte-identical: full denotation `D=exp(i phi) C`, phase `45*pi/8`, inverse-phase bare-circuit formula, nontrivial phase and the concrete bare-circuit inequality. No quotient by physical phase or strengthened cost/cleanup conclusion is introduced. |

For SP114, a smallest candidate repair is to keep the pointwise tuple change, and separately expose the product in `hF` using the already accepted bridge pattern:

```lean
  have hF : (fun x y => p.eval (row x + col y) : Matrix α β ℝ) = A * B := by
    ext x y
    rw [Matrix.mul_apply]
    exact he x y
```

Here A and B reduce to the existing coefficient and monomial factors; the type, assumptions and witness are unchanged. This suggestion is NOT compiled or approved as a successor proof string by this report. It needs its own frozen candidate/hash and actual execution. Do not overwrite candidate 002 or relabel its failure.

## Failure and envelope evidence

The exact standalone SP114 failure packet/harness and current course-failure-context-003 SP120/BE104 packets/harnesses were read and checked against task/proof/source pins and actual exit 1 metadata. Full hashes are in `observations.json`. SP120 and BE104 constructed controls were additionally matched to original sealed strings and the source-bounded preflight failure declarations; they are not claimed to have separate successful strict executions.

Preflight-002 source `d236657e28ab85bcdb419a717e32617548acf585f7038df4388f3848e3b607d6` covers 45 tasks/203 positive declarations. Its retained log has twelve error locations mapping to eleven distinct original proof hashes; two locations belong to SP114's one constructed control. I independently mapped each error line to the exact manifest declaration interval. This is discovery evidence only: union imports, sibling DAG scope, standalone-control namespaces and omitted negative controls do not qualify per-task success.

Corrected preflight-003 source `a8bf90041d4da96a6919b2eeae7b86fb06c893021dcecd5867e03abda37c5bfa` covers the same counts but has the remaining SP114 hF error. The read log hash is recorded as an observation, not an inferred terminal process status. One observed compiler error already prevents accepting aggregate success; absence of additional errors in a partial/running output would not prove success.

The earlier complete-successors-001 changed-copy envelope retained the old `input_bundle_digest` after proof changes. I recomputed it: the old claimed digest is invalid for that changed copy. Candidate 001 and its `INTEGRITY-NOTE.json` remain preserved; the note and parent report that this copy was never executed/consumed. Nonexecution is recorded provenance, not established by a file hash alone. Candidate 002's separate schema, `source_input_bundle_digest`, and recomputed candidate digest repair only that envelope problem; they neither reseal original inputs nor fix the remaining SP114 proof defect. The source task objects and literal candidate proof changes are distinguishable from envelope integrity.

## Next boundary

Proceed with a new narrowly frozen SP114 hF repair if desired, retaining all failed attempts. No whole-bundle acceptance until that defect is resolved and actual screen evidence is bound. Even a passing aggregate screen would still require the existing strict per-task authored submission/final/control replays with exact imports, universes and dependency closure/order, followed by independent evidence review and a separately versioned current-reference packet.

This reviewer launched no Lean/build, changed no old source/proof/allowlist/verifier/Git state, and makes no current QA/benchmark, fresh source-blind decoder, mathematical novelty, ROOT or PURIFIED claim. `repo:`, `work:` and `runtime:` paths are portable content-root aliases, not published machine paths.
