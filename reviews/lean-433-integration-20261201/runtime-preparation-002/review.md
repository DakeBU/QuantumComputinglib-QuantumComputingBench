# Independent exact-byte review: runtime preparation revision 002

Identity: `agent-task:runtime-preparation-independent-review`.

Verdict: **ACCEPT for the exact non-admitting preparation integrity scope below**. No blocking finding remains from 001, and no additional blocking finding was identified in this bounded review. The package remains `PREPARATION_ONLY_PENDING`, `admitted:false`, `current_benchmark_pass:false`. This is not runtime/benchmark admission, source-pair or mathematical approval, current QA acceptance, a new Lean gate, or main-readiness certification.

## Exact input binding and revision boundary

| Frozen input | Raw and LF-content SHA-256 |
| --- | --- |
| `benchmarks/quantumcomputingbench/src/qcb_runtime_association.py` | `87480fd34faeb2bd96a68838a8dc2028cc8af241a97fe8cccb6ce4fa528f3317` |
| `benchmarks/quantumcomputingbench/scripts/runtime_association.py` | `2eba670d515049760e64477eee5da77ad02c5432f8588380d16e2bd1f9024e82` |
| `benchmarks/quantumcomputingbench/tests/test_runtime_association.py` | `d93471779d1dc22e7692c0d83ec16f168daaa01e756f5f3d5a4b635f4c0760e6` |
| `benchmarks/quantumcomputingbench/manifests/runtime-lean433-v1/preparation-002.json` | `f0376eb8355e17884e8a38fda2371f1ccf55650821c17baebc050f05a6a7f48e` |

These four files contain no CRLF pairs, so their raw and LF-content digests coincide. The canonical preparation digest is `9a8adf5128f43574ff202d4c7bf8279f36616b045827f2d89370d3d10d3f7a82`, with explicit `preparation_revision:2` and predecessor digest `8364f8546a7d3caf7fc493c7be459301c095eeb556d865b2112afde2c0326f43`.

The runtime/full gate is still pinned to `32a5cc29db08839cd2429e0d60ad3a386c4223d7`, proof-input digest `88a2b07ab6ca13e7c19c4e84ef80660f724d20d438ca7b27770298c5c5cf305e`. The distinct authoring/attribute-policy base is `4e83c962dfeb1a3202e0cfcee487876bf9bdba8b`. The checkout HEAD observed before and after independent execution was the later `2f9015183baf2eecc8194be1729231fb94180be7`. Neither later commit is relabelled as execution of the recorded gate.

I read the actual complete revision-002 module, CLI and tests, the new packet structure and revision README, and compared the fix with the archived rejected code. Author verification metadata was used only to identify frozen inputs/history, not as evidence that its tests or conclusions were true. The executions and verdict below are independent. No new blind decoder or scientific source review is claimed.

## 001 failure is corrected and preserved, not refreshed

Revision 001 chose raw policy from the observed presence of CRLF. That accepted raw LF-to-CRLF mutation of an explicitly raw-preserved review artifact without changing the protected inventory or original candidate digest. Its rejection remains valid for those original bytes.

Revision 002 instead resolves attributes with `git check-attr --source=4e83c962...`, verifies the root attribute context against that pinned commit, disables user/system attribute sources, and refuses active `info/attributes` overrides. `_hash_policy` selects raw preservation for explicit `-text` or `-eol`, even when the original raw object contains only LF; PDFs are conservatively raw. The same policy is applied to pinned current-source checks. Actual pinned attributes are included in each protected-artifact record, and the packet binds the attribute-policy commit and root LF digest.

I reproduced both raw-byte mutation directions through the **actual full `validate_preparation` recomputation**, without modifying any artifact:

| In-memory observation | Independent result |
| --- | --- |
| `reports/nonlean-intake-20261104/delivery-first.json`: original raw `0049c7df...80b90`, LF-to-CRLF `57e72451...6f3d2` | Pinned `text:unset,eol:unset`, policy `raw`; refused with `protected historical artifact changed` |
| `reports/lean-course-v4/diagnostics/analytic-full-decoder-input.json`: original raw `dcf54b4c...d6a1b`, CRLF-to-LF `ea49d661...dba2d` | Pinned `text:unset,eol:unset`, policy `raw`; refused with the same protection error |

The receipt retains the complete hashes and error strings. Both real artifact files remained unchanged. This directly closes the 001 counterexample rather than relying solely on a synthetic metadata test.

The archived 001 source, CLI and tests match their original rejected hashes byte-for-byte. Original `preparation.json`, `verification.json`, README, earlier preparation and failure history remain unchanged. The copied 001 rejection report, observations and receipt also match the reviewer's original hashes exactly. `README-002.md` explicitly identifies the old result as rejected and distinguishes the new candidate. No old pass or rejection has been retroactively turned into an acceptance of 002.

## Independent execution

1. The complete **18-test** suite passed with read guards installed on `Path.read_bytes` and `Path.read_text`. The guards refuse actual `_out/lean433/lean-gate.json` or `.olean` access. There were **zero actual gate/provider read attempts**. This verifies the limited default-unit claim: the suite uses explicitly synthetic gate/provider observations while exercising real read-only source/Git/graph protection. It still requires repository source, Python and the relevant Git history; it is not a standalone empty-checkout test.
2. The real, unmocked CLI `validate` exited zero and returned the exact canonical `9a8adf...f7a82` digest, `PREPARATION_ONLY_PENDING`, both false admission/pass flags, 58 pending source-pair reviews, 339 pending use-sites and 12 pending reference scopes. This reread the real local gate and providers; it did not execute Lean or any reference runner.
3. An in-memory change to one real observed provider's bytes was refused by the real validator as preparation context drift. No `.olean` was changed or executed.
4. A simulated active repository info-attribute observation was refused as `ENV_BLOCKED`, before accepting an override. Unpinned root-attribute drift was also refused. The info-attribute probe did not create or edit any Git metadata file.
5. Observing the actual attribute-resolution subprocess confirmed the explicit authoring `--source` pin, `GIT_NO_LAZY_FETCH=1`, disabled system attributes/config, null global config and null user attributes file. The subprocess still ran normally; its result was not stubbed.
6. Real CLI controls refused an unknown version and an outside output path with exit code one, before any write. No `admit` command exists.

All 1,267 old tracked QCB artifacts were raw-hashed before and after: identical aggregate digest `17395af1bd24770581294a08bf176c620f1aebd0697ea12122520d4f9454928f`. All 412 proof-source/gate/provider files were also unchanged: aggregate digest `3659d4a4fe88b70f29a6990251477537beb324d17a42c3de94d358f0d6230f00`. All 21 individually snapshotted code/packet/archive/pipeline/attribute controls matched before and after. The checkout HEAD and Git status were unchanged during execution.

No author file, frozen artifact, provider, loader, scorer, target, split, CI file or CURRENT pointer was edited. No live Git write/fetch, Lean run or heavy build was performed. Only this explicitly requested review/receipt is added under the review directory after reaching the bounded acceptance verdict.

## Trust, path, graph and native-context boundaries

The read-side path helper rejects noncanonical or external paths, missing files, symlinks and reparse-point ancestry. Git tree entries must be ordinary tracked blobs. The fixed-revision CLI permits only its exact `preparation-002.json` output and refuses an existing preparation rather than overwriting it. The outside-path control was independently exercised. This is a review of fixed-version operation in the supplied repository, not a general guarantee against a hostile concurrent host-filesystem writer.

The packet binds the explicit version/revision, old/current source-pair inventory, current proof inputs, exact recorded gate fields and observed provider bytes. Its scope correctly says those providers are observations after a recorded gate—not authentication of compiler execution or transitive package provenance. The legacy gate record remains historical; code/pipeline hashes bind the new preparation implementation separately.

The graph crosswalk keeps every frozen node identity and old edge, and compares complete AND-hyperedge data without splitting or dropping tails. Added nodes have an empty admission list. Native relocation compares seven literal excerpts and the complete canonical blinded packet against the historical decoder packet; it does not declare a new blind run or promote the historical verdict to a current association judgment. Concrete tests exercise changed AND tails, missing frozen identities and incorrect old line locators. Independent graph/anchor/native/warmup/source-pair review remains separately pending; this code review does not supply it.

`validate_preparation` recomputes the complete expected pending packet and rejects edited/resealed content instead of accepting author-provided success flags. The synthetic unit fixture is visibly not production evidence. Source-catalog identity is kept separate from runtime-association identity. No legacy loader/site/CI path was found to import or select this new module, and no tracked old benchmark implementation change was present.

## Exact disposition

Accept revision 002 only as an integrity-reviewed **preparation**, bound to the four exact files and digest above. The 001 rejection is not transferred or erased. Do not edit the candidate's pending fields to claim admission from this report.

Still excluded: mathematical equivalence of the 58 source pairs; acceptance of the 339 associations; fresh native/warmup comparisons; execution of the 12 current reference scopes and real controls; loader/site/CI/CURRENT activation; benchmark pass; scientific proof; full QA; deployment; and main readiness. A later admission/dispatch mechanism and any changed preparation bytes require separately bound work and review.

The accompanying `receipt.json` includes the exact inputs, complete independent observations and output binding. The owned reviewer driver has SHA-256 `882bd5f701a1e7d5f3e3de49b34e2c4ffcc1bbefcb93167e5ea6de23cdc5d22b`; its captured observation payload has SHA-256 `0953e95106329d8ab0de52b62ea5c0f7bf662cada13a04efabd8a8b172055d8c`. No author success report is used as a substitute for these independent observations.
