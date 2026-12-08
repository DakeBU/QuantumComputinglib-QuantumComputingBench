# Website / CI draft: bounded independent pre-review

Reviewer: `agent-task:lean433-publication-audit`. Date: 2026-12-01.

This is a moving-draft pre-review, **not a frozen release acceptance, provider approval, activation or publication success**. The author edited the draft in response during review. `observations.json` preserves an earlier 20-test source checkpoint; `observations-002.json` preserves the later 23-test checkpoint, each with raw/LF hashes of all seventeen owned files and unchanged bytes across that bounded check. Future edits require another exact review/validation. No production draft was edited by this reviewer.

## Concrete findings and author repair follow-up

| Finding | Evidence / disposition at the latest inspected checkpoint |
| --- | --- |
| Contract lane could miss edits to an already dirty or new source file | The first draft compared only `git diff --name-only HEAD`. Same-name content edits could still yield `passed:true`. Author replaced this with raw-byte/size inventory of tracked plus new unignored source files, requires output outside checkout, and added dirty/new-byte regressions. Read and tested. |
| Contract lane could miss Git ref/index changes | Byte equality alone did not preserve exact historical checkout provenance. Author added HEAD, index and porcelain-state before/after binding and regression tests. Read and tested; no Git state was mutated to test it. |
| Historical workbook links were restamped to publication commit | Publisher used publication HEAD for historical workbook provenance checks and contribution/intake links. Author now obtains exact b537333 historical revision from the provider, uses it for provenance/rendering, records it in workbook summary and checks it. This is separate from current live graph navigation. |
| Universal notice mislabeled historical companions, and old CLI guidance was unusable on current checkout | The initial notice called all course checks Lean4.33, despite intentionally old v5–v7/download/training data. Legacy `evaluate_agentic`/`lean_training` commands also remained. Author now distinguishes current paired plan/diagnostics, historical companion/reference/training editions, and bounded native/warmup checks; the same notice tells users to run legacy commands in a separate exact b537333 checkout. Read the revised wording. No actual legacy command success inferred. |
| Required epoch notice could be deleted without page-check rejection | Initial check-site loop checked shell and selected core content only. Author added exact single-notice validation on every QCB route. Independent pure probes reject missing, duplicated and edited notices; route wiring read. Real generated-site tamper replay remains pending. |
| Old commit combined with new declaration line | The first historical companion wrapper pinned b537333 but renderers still used current live-node source coordinates. Six actual v6 declarations moved, e.g. `exists_specialOrthogonal_completion` old107/current110. Author now selects recorded coordinates for historical source URLs while retaining live IDs for graph navigation. Independently tested all six actual shifted anchors; no hashes or old graph records were refreshed. |
| Historical link validator initially accepted wrong owner/repository/http/query | Initial helper checked only host and `/blob/` tail. Author added exact HTTPS/netloc, canonical allowed DakeBU repositories, no query, exact revision/fragment, and missing-link rejection. Independent wrong-owner, wrong-repository, HTTP and query probes all reject at checkpoint002. |

One small link-coverage follow-up was explicitly sent to the author after checkpoint002: `check_historical_reader_links` must include every emitted proof-review path, not only comparison/reference-checks. Specifically v6 emits `exposure-review.json`; v7 emits `source-and-exposure-review.json` and `notation-review.json`. Paths omitted from its expected map are not checked by that helper. This note does not pre-approve a later fix.

The first observations retain the genuine six old/current line differences even after a correct selector is introduced. They are evidence for why epoch-sensitive source selection is necessary, not six remaining failed links after the fix.

## Explicit dispatch and source/epoch assessment

The modified publish/check/browser paths pass an explicit provider; no production monkeypatch, process-global provider replacement or catch-to-historical fallback was observed. No-version retains the old path. The current adapter requires explicit admitted identity/version/runtime and qualification digest, but the actual meaning/authenticity of that identity belongs to the still-unreviewed accepting provider; this pre-review does not authenticate it.

Current course reader, diagnostics, warmups, catalog, registry and readiness are provider calls. Historical assessment/training/workbook final values and companion/download records are distinct provider methods. The companion exposition and question-notation guards still run on current renderer function/question text; these are display guards, not hidden calls to historical proof qualification. Historical loader imports remaining in modules are not by themselves executed loader calls in the explicit provider branch.

The provider author clarified that `registry()` is CURRENT epoch: same historical 235-task roster/IDs/splits and unchanged semantics/scoring, but paired current Lean tasks/hashes and diagnostic proof successors, runtime32 source identity and a recomputed registry hash. The separately frozen historical methods remain b537333/f2 evidence. No false historical-registry allegation is made here. This contract still needs actual frozen implementation/evidence review.

Course/diagnostic proofs rendered as current must be the approved successor strings returned by the actual provider, not original failed reference strings. The current sidecar directory remains separate from historical downloads. This can only be closed with the real provider and exact emitted artifact checks; synthetic identity tests are software contracts, not scientific evidence.

## CI assessment

The reusable workflow visibly has both Ubuntu and Windows matrices for both historical and current lanes. Pages verify depends on the reusable contracts job, so all its matrix outcomes are required. Deployment remains main-only and depends on verify. The existing container student/grader smoke, native library/tests/trust checks, source/declaration guards, Blueprint generation or exact-input inherited-artifact checks, unified-site checks and real browser gates were not removed by the inspected diff.

The historical planner reads the exact Git-pinned b537333 workflow and preserves its commands. Independently inspected plan: 36 Python commands =33 original CLI commands plus3 unittest invocations, including frozen discovery and the additional old website-test union. This is planning evidence only; the reviewer did not execute the historical command lane or claim its success. The current lane plans its exact assigned current unittest modules, explicit `current_bench ... validate`, and smoke. New/unassigned QCB tests fail rather than disappearing.

At the observed draft stage current assignment correctly failed closed because `test_current_admission.py` was not yet present. The real provider parity class was intentionally not run by this reviewer; absence of the uncompleted admission implementation must remain a failure, not a skip/fallback. Final current and historical lane success on both OSes is still required.

## Checks performed and remaining boundary

The two disclosed pure test classes passed first17, then19/20 as source-protection repairs arrived, then23 at checkpoint002. The later checkpoint also independently passed six shifted-anchor selector cases, three notice tamper cases and four URL-form rejection cases. Source hashes remained unchanged over each bounded checkpoint. No model, Lean build, full site generation, browser run or Git write was performed by this reviewer.

Required before activation: freeze/review actual provider and acceptance evidence; rerun the complete current/historical contracts with exact source/Git-state receipts; verify source-link coverage follow-up; execute real same-provider publish/check and artifact parity; check generated course/diagnostic proof identities and all epoch/link tamper regressions; complete existing container/browser/current-publication gates. No release seal, old input/receipt refresh, current-QA completion, ROOT or PURIFIED approval is issued by these notes.
