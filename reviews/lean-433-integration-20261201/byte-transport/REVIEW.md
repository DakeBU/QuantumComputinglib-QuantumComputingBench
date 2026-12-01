# Independent review: publication byte-transport regression patch

Identity: `agent-task:lean433-byte-transport-review`.

Verdict: **bounded ACCEPT** for the frozen, test-only diff. No actionable integrity or correctness finding was identified. This is not a full-QA, Lean migration, publication-policy reapproval, mathematical source review, or main-readiness verdict.

## Exact reviewed change

Baseline HEAD was `32a5cc29db08839cd2429e0d60ad3a386c4223d7` before and after the review. The only tracked working diff was `website/scripts/test_publication_byte_transport.py`, 60 insertions and 5 deletions. An unrelated, pre-existing untracked `reports/lean-433-migration/c413-current-main/` directory was left alone.

- Frozen working-file raw SHA-256: `2cc56016abd829d801caab8b762233e66cb0edfc3eee82bebaba2454178aafd3`.
- Working file: 16,160 bytes, 270 CRLF pairs and no lone CR.
- CRLF-to-LF-only content SHA-256: `3cf009699437d7920ef522d2099c34976f7052a2a35b8f06f88157e42f59c2c3`; 15,890 bytes; corresponding computed Git blob OID `91cbf0bf5de6baa12fe1229b2eb5bc95099b3430`.
- Baseline test blob: `b756aafe3a96e48c72b1f3363b51e1a893c82bf1`, content SHA-256 `c1e645a2d2729d493e5a482a561bf7c338f8f57ee7f69b9371cf8582ca9e9034`.
- Exact reviewed diff, produced with `git diff --no-ext-diff --no-renames --abbrev=40 -- website/scripts/test_publication_byte_transport.py`: 6,712 bytes, SHA-256 `33ce4af8b5d86899521f19e421945a4cf4f785a5c96bf54004772dba5d88e63e`.

The LF hash identifies the prospective Git content of the test patch; it is not substituted into any historical raw-byte receipt. The raw working-file freeze remained unchanged throughout the checks.

## Evidence and independence

I read the actual uncommitted diff and complete test file, the current production checker and maintenance validator, the current maintenance section of `docs/theorem-publication-protocol.md`, `.gitattributes`, the immutable C25 input receipt and its original raw-transport follow-up. The earlier design note was read as historical design context, not as the active policy. The current executable validator and protocol govern this review.

The patch author is distinct (`lean433_publication_audit`). I did not read or rely on that author's REPORT or verdict. The conclusions below are based on the actual code, pinned Git objects, original receipt and independently executed checks.

All Git object reads used `GIT_NO_LAZY_FETCH=1`; the review also disabled optional live-repository locks and Python bytecode writes. No production/repository file or live Git state was edited. The permitted transport tests create, commit, clone and delete their own temporary fixture repositories; those temporary operations are not edits to the reviewed worktree.

## Historical C25 transport is kept historical

The original C25 receipt at `reviews/publication/finite-real-tensor-train/final-review-inputs-c25.json` is a 41-input inventory, not an admission verdict. Its raw SHA-256 remains `385c6fda9f188e2b6b283e1ed895b1b9f22e40d37416e1ce2132282cbb5992b5`, and its working bytes exactly equal the baseline Git blob.

The changed historical test still transports only the same three selected runtime/context files. It now retrieves the old checker from its genuine Git epoch instead of falsely requiring the current successor dispatcher to be the C25 checker:

| Selected C25 input | Original sealed and replayed raw SHA-256 |
| --- | --- |
| `lakefile.lean` | `f6637c3a2467fdeee6b2de72505d0581c4a49793388197bd8e9e7df3f5817fc1` |
| `website/scripts/check_research_publications.py` | `f8f6d7232376b5bc19a480b7e0ef549a5fafa8d66017e07482f7e6999962f8ad` |
| `reports/lean-433-migration/c25-cf77-context.md` | `247786522c905fc8dca0ea22f2b7224cd988354bfd9b697aff3b3e63bcfc9b33` |

The old checker is read from commit `9445dd2f19f10f6026fc16947248a3ccc772c43b`, exact blob `fa590755db7a97e3c882cbfcb0792189aa47fdcc`. Its 11,239 bytes contain the original 183 CRLF pairs. Both its Git object identity and exact raw SHA-256 are asserted, and that raw hash equals the immutable C25 receipt. There is no normalization, new hash, rewritten report or refreshed historical verdict. The current checker is required to differ, explicitly acknowledging its later maintenance dispatcher.

The projection retains current `.gitattributes`, copies the two unchanged live runtime/context files and the exact historical checker bytes into a temporary repository, then compares exact checkout bytes under `core.autocrlf=true`, `false` and `input`. Original live inputs are checked again afterwards.

This is an honest transport replay of three recorded runtime inputs. It does not execute the old checker, replay all 41 C25 inputs, assert that C25 reviewed the later dispatcher, or grant old reviews a broader scope. Its renamed test and comments make that distinction explicit. The separate Robin maintenance policy has its own original eleven scoped inputs; C25 is not silently repurposed as Robin review evidence.

## Current ordinary and maintenance admission really run

The new test compares ASTs of `local_file`, `load`, `changed_modules`, `binding_digest`, and ordinary `validate_record` against the exact C25 checker. All five are identical, excluding source-position attributes. Independently, I checked that `CATEGORIES` and `CLASSES` are unchanged and that `main` has the same AST. The intentional shared-function difference is `check`, whose current body dispatches explicitly to ordinary versus exact maintenance validation. This is not a claim that the entire current checker is byte-identical to C25.

The current policy keeps ordinary source assimilation distinct from the exact Robin compatibility case. Current `validate_record` still rejects unfinished/experimental source before ordinary admission. Maintenance still requires the exact approved module/base/new bytes, toolchains/manifests/diff, complete current proof context, all 395 experimental exports, retained obligations and false scientific claims, raw old-input/seal associations, distinct review roles and source-bound runtime receipts. Nothing in this patch edits those rules.

The new test loads the actual current registry and inventory. It selects the 50 ordinary modules and the one maintenance module by mocking only `changed_modules`. The production `check` body still loads actual evidence and invokes its actual validators. No validation result, binding, evidence file, inventory, policy constant or Git baseline is replaced. The synthetic string used for the selection parameter is not passed as the maintenance case's true Git baseline; that validator reads its own fixed baseline from the unchanged record/policy.

I independently replayed this new test with observation wrappers that immediately call the original validator functions, forwarding arguments, results and exceptions unchanged. The observation was:

- exactly 50 calls to ordinary `validate_record`, with the module set exactly equal to the current ordinary registry;
- exactly one call to the real maintenance validator, for `QuantumBlockEncoding/RobinMatrix.lean`;
- four genuine maintenance Git operations: old module, old toolchain, old manifest and exact base-to-working-module diff.

Thus the passing result is not merely the arithmetic fact that the selected list has 51 entries. All current content-bound validation actually executes. The asserted separate counts remain `50 source-assimilated + 1 maintenance`, and `natural_language_equivalence_proved` remains false. This is still a controlled-selection regression, not a test of actual CLI diff discovery or a full integration gate.

The direct ordinary-Robin negative uses the exact Robin declaration set and actual current experimental inventory. It fails specifically with `unfinished/experimental source cannot enter the source-assimilated lane`; it does not pass merely because an invented record has a stale digest. The test therefore preserves the scientific boundary rather than weakening it to get a green count.

## Independent execution and preservation controls

The complete target module's seven tests passed, with no failures or errors. An additional instrumented execution of the new dispatcher test also passed. This exercised historical and current transport across all three autocrlf settings, the current ThinLQ record, immutable original ThinLQ epoch, missing-file rejection and ambient raw-byte drift rejection.

I also ran five cheap record-only negative controls through the real current functions; none changed repository files:

| Control | Observed rejection |
| --- | --- |
| Robin submitted to ordinary lane | `unfinished/experimental source cannot enter the source-assimilated lane` |
| An ordinary record with stale binding | `publication binding is stale` |
| Maintenance record naming a different case/module | `not the independently approved exact maintenance case` |
| Maintenance claiming source assimilation | `maintenance cannot claim scientific or publication success` |
| Robin simultaneously in both collections | `a module cannot mix source-assimilation and maintenance lanes` |

Before/after raw hashes and byte lengths were identical for all 14 snapshotted controls, including the test, production checker, maintenance checker, protocol, original C25 receipt/follow-up, Lake files/context, registry/source data and declaration inventory. The separate 207-file complete proof/configuration context hash was also unchanged: `f3268f1a23193aa1aded18d478c2fa5bc015a8b51ee9c26ad4ff0a23632e84c4`. HEAD and Git status remained unchanged.

The production checker, maintenance checker, active protocol, C25 receipt/follow-up and runtime/configuration controls also exactly match their baseline Git bytes. Four ordinary text controls (`.gitattributes`, the two registry JSON files and the declaration inventory) have the expected raw CRLF checkout bytes versus LF Git blobs; an additional exact comparison confirmed that CRLF-to-LF only accounts for each difference. Their original raw hashes were retained in the observations and were not normalized for any admission check.

## Findings and remaining boundary

No integrity waiver, retrospective re-review claim, production-checker edit, bypassed validator, fabricated acceptance or tautological-only validation coverage was found in this frozen patch. The narrow test correction is acceptable.

The test intentionally depends on the pinned C25 object being available; absence must fail, not skip or manufacture historical bytes. The inspected relevant full-history workflows already declare `fetch-depth: 0`. The hard-coded current `50+1` cardinalities are a deliberate snapshot regression and will need an honest update if the admitted registry genuinely grows. Neither limitation changes this verdict.

No Lean, heavy build, site/browser gate, complete publication suite, full QA or main-readiness claim is made. This review does not reopen or independently approve the existing maintenance policy's mathematics or every historical actor's honesty. The authoring patch remains separate from production and no repository change was made by this reviewer.

Machine observations: `observations.json`, SHA-256 `b8680ae45f09ca9354379743f891ebfb02828fb29660462ada8fc32caf81fb9a`. Reproducible owned reviewer driver: `review_checks.py`, SHA-256 `9e1544977fb5b5ea7349cefeb11f47199e2df55f42789183a53fd87b4cdf0faf`. The supplemental four-file transport comparison is separately identified in the observations.
