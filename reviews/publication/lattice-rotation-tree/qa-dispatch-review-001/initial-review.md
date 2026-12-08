# Independent release-QA dispatch review 001 — initial decision: changes required

Subject: PR 132 local candidate, based on c9f132c40f6f534b77ff1488980bff3269d89d46; working HEAD 08a687a1e0742ac3418c8900fea348967fa52e6d. The four dispatch files below were uncommitted. This is not a verdict on a different revision, GitHub CI, deployment, Lean replay, or learner performance. No product code, frozen tests, benchmark inputs or Git refs were edited by this reviewer.

## What was exercised

On Windows/Python 3.11.9, the original four exact unittest IDs ran against both a clean detached c9f132c4 checkout and the live working copy. The recorded tests passed 4/4 (7.604 s). Live failed at the following *earlier* guard in each case (4/4, 1.395 s); no original assertion should be weakened. Method suffixes below belong to the two unchanged runtime test modules identified by the dispatcher.

| Test | Intended mutation failure at original | Earlier rejection on live |
| --- | --- | --- |
| test_actual_source_drift_cannot_create_a_new_same_version_pair | exact pinned integration bytes | frozen source delta differs |
| test_actual_graph_and_tail_or_missing_node_change_refused | AND hyperedge; then graph identity drift | unknown pinned path |
| test_actual_stale_gate_rejected_without_running_lean | stale or incomplete full Lean gate | unknown pinned path |
| test_real_imported_helper_drift_plus_resealed_true_candidate_refused | changed protected helper; then historical reference seal | current source/configuration binding changed |

The new two tests passed (0.505 s). Full live validation, historical CLI replay, native proof builds, Linux runners and deployments are not claimed as independent results here. The benchmark Git tree (1,306 tracked paths) is byte-identical between the two commits (tree 095ec2fdcf498b34245a569deb68c51a0483d4b3); there were no tracked or untracked benchmark working-copy changes. No target, split, score, verifier, learner outcome or admission changed.

The recorded lane invokes the unchanged current runner from the exact clean epoch (all assigned unit tests plus validate and smoke); verbose successes, unique IDs, total and all four names are required. Live reruns every other discovered current method plus both CLI commands, rejects duplicates/missing IDs and explicit skips; prior non-exempt IDs must be a subset of current successes. A future method in an unpinned current module is included by default. Editing either of the two pinned test modules fails closed pending reassignment; an unknown matching top-level module is an assignment error, not a silent exclusion. This is not general enforcement of future changes in pre-existing, historical-only modules, or discovery in arbitrary subdirectories. The separate b5373332 historical contract job is unchanged.

## Release blocker and boundary

The initial live guard does not exercise the live graph exporter. Substituting a raising observer for the actual association.snapshot in memory, the new lattice boundary test still passed with **zero calls**. It checks a few raw atlas/route/declaration fields and an immutable old snapshot; it cannot tell whether the candidate exporter dropped an existing QA node, lost a historical AND premise, or misdirected the new edge. A membership check on an immutable snapshot is not a live projection check. Validate real independent projections and exercise graph node, ordinary edge and hyperedge refusal cases (including new head, proposal/no-proof status and missing tail) before treating this as a release gate.

I independently ran the actual snapshot producers on both roots. Nodes 5,233 → 5,257; ordinary edge records 5,202 → 5,213 (5,197 → 5,208 distinct IDs); AND hyperedges 10 → 11. Multiset subtraction for complete edge and hyperedge records, and for prior nodes modulo line locations, had zero residuals. Every original QA target/support ID remained present. All three named lattice theorem nodes, their actual family references and the new proposed conditional-mass transport to family:state-action with all three required tails exist. These are bounded diagnostics, not a new question, persistent QA coverage, or classifier result.

The initial six-file preflight runs **before** the potentially long recorded suite. Live edits occurring during that interval are not part of the subsequent lane's before/after comparison; the final pair does not rebind the observed pin bytes to the live inventory. Ensure any accepted pair identifies the actual live inputs: either require a clean immutable checkout at dispatch boundaries, or compare beginning/end bindings including the exact live receipt inventory. Revalidate recorded cleanliness if concurrent local work is in scope. Direct benchmark producers are independently checked elsewhere in current admission; some site-exporter inputs are only pinned as historical Git objects there, not as real live producers.

## Event, path and dirty-tree checks

Both Pages and QCB callers use the same reusable workflow; Pages covers PRs without a path filter and main pushes with these changes. QCB covers this PR and main pushes touching the dispatch files. The reusable workflow checks out the event revision (including a PR merge checkout where applicable), not a mutable branch name; recorded checkout uses a literal 40-digit SHA. EPOCH must be an ancestor of live HEAD. The workflow runs both OSes with Python 3.11, sibling checkout paths, and a fresh external evidence path. Historical b5373332, browser, proof and publish jobs remain distinct; a configuration read is not evidence they ran.

Wrong recorded HEAD, aliased/same roots, existing output, and output inside source all failed before starting a lane. A simulated dirty recorded porcelain response failed the exact-checkout check. Resolved paths prevent external source links in lane inventory and nested checkout/output paths; the old inventory does not categorically disallow internal symlinks or ignored content. The preflight pin reader initially follows links. Distinguish raw bytes from LF-canonical Python identity (in particular on Windows); the focused receipt's Lean and seal inputs are raw with explicit Git attributes. No privileges/native Windows symlink-creation experiment or GitHub Windows runner execution is claimed.

## Reviewed start identity (SHA-256: raw / CRLF-to-LF)

| Path | Raw | LF |
| --- | --- | --- |
| .github/workflows/qcb-release-contracts.yml | f66a1ee593bdd6c3d5a3c3b8f774d49c9298e468d59a05ba7266dfe79d16ad40 | 210f8d414472f0c3473ff8d3afb34f079e15c61296bd4e31dc67be7e2e382076 |
| website/scripts/qcb_contract_lanes.py | acd8c680481a894b4c763dee7c4f25244ee78a4a81889063bd8032098f6fcdc1 | 09a4c0d5061c8c33aa036173cea2d44f41ae8ce0c97752f2950339c1efba531b |
| website/scripts/qcb_epoch_pair.py | f93cf05d3faa901afadc1a119ae5d8f5f01a0f9a6b7baf57b98ef9c35f10150c | f93cf05d3faa901afadc1a119ae5d8f5f01a0f9a6b7baf57b98ef9c35f10150c |
| website/scripts/test_qcb_lattice_epoch.py | 797dfc543361cd46f2a687dbd1874f91afd4bbafb4198c9d9c0d16e3c7b4e605 | 797dfc543361cd46f2a687dbd1874f91afd4bbafb4198c9d9c0d16e3c7b4e605 |
