# Independent review: runtime inputs 002

Verdict: **ACCEPT, bounded input integrity only**. Reviewer identity: `agent-task:runtime-inputs-review`. Date:2026-12-01. The exact001 rejection is preserved and is not refreshed by this review.

The authoring HEAD observed before/after was `1695d075ad245c038abe3a35142db5dbd257f594`. Runtime execution context remains `32a5cc29db08839cd2429e0d60ad3a386c4223d7`, not the authoring HEAD or the pinned attribute-policy commit `4e83c962dfeb1a3202e0cfcee487876bf9bdba8b`. No current reference/proof success, semantic/source association, benchmark pass, full QA or main admission is granted here.

## Independent evidence

I read the actual new source/CLI/tests and the exact diff against archived001 code, not the author's verdict as evidence. I reran the original blocking experiment using an in-memory copy of the actual historical helper with its target assignment replaced by `True`, together with a matching re-sealed candidate. No author source or candidate file was edited.

The repair enforces two independently exercised relations:

- `_preparation`, `benchmarks/quantumcomputingbench/src/qcb_runtime_inputs.py:226`, recomputes all1267 pinned historical artifacts and compares their entire map with the fixed preparation002 map. Changed helper bytes plus a matching candidate now fail the real recorded accessor with `protected historical artifact changed`.
- `validate_learning_seals`, same module:395, checks the protected actual historical reference cohort and all16 ordered unique rows. Even with genuine observed helper-file bytes, an altered imported constructor plus a matching candidate fails with `does not match its sealed historical reference row`. Full task/probe/target digests, polarity, and historical submitted/finish/root status are bound; historical success is explicitly labelled historical identity, never current proof success.

Candidate JSON alone still fails real recomputation. Twelve independent pure-relation negatives reject changed task hash, probe digest, target digest, polarity, submitted status, finish status, root-status type, row order, missing row, duplicate row, historical passed flag and cohort content. Changed observed reference-file bytes also reject through the corpus pin. This is not a test that replaces the builder or verifier with its expected result: the actual builder, accessor, comparator, digest and task validation functions run in the adversarial checks.

Raw LF-to-CRLF transport mutation of the actual `-text/-eol` historical delivery fixture rejects. Changed current Lean-source bytes reject the207 raw/LF source/configuration check. Existing pinned attribute resolution remains source-based rather than inferred from observed newlines; missing Git objects are not fetched as a fallback. Parent traversal, POSIX absolute, drive-absolute and backslash path probes reject through the reused path guard.

## Content preservation and privacy

Comparing actual002 with immutable001 found every scope equal after removing only the new learning identity-seal/provenance fields. Thus all45 full original/runtime tasks, proofs, allowlists, controls and negative controls are identical; native views/seven snippets and fixed pack/three warmups are identical. Every task pair independently validates and differs only in `library_revision`. All16 actual learning originals match their actual sealed historical rows. No compatibility proof candidate is imported or approved.

Actual historical projection validation checked198 items, all nine contract fields, the fixed2610-row inventory, and private in-memory reconstruction of original whole-item digests. Exactly one original/projection digest differs. The actual reconstructed private metadata value is absent from both public projection and current input packet. Semantic redaction drift, changed private-source bytes and a new absolute metadata payload reject without rendering the private value. Import-time receipt/redaction code is unchanged from001; I did not rerun import from the private original export. This is a fixed known-snapshot projection, not a claim of a universal cross-platform secret scrubber.

## Executed checks and boundary

All17 default tests passed. Real `validate-recorded`, learning-case API, native API, fixed-pack API and independent recorded adversarial checks ran with an audit hook refusing every file open containing a `.lake` or `_out` path component:21170 guarded opens, zero forbidden-open attempts. All outputs retain pending status and false admission/pass flags.

Real `validate` separately succeeded, opening204 distinct actual provider files and the one actual gate file; a missing-provider probe failed. It compared the existing context and did not run Lean, replay a reference, or rerun the repository gate. Recorded checking is explicitly not live execution evidence. The17-test suite now includes actual public-checkout/Git-object regression checks: it needs those data, Git and its pinned attribute/object support, but no private export, Lean installation, gate or providers. It is compiler/provider-free, not repository/Git-independent synthetic testing.

The first reviewer-driver attempt stopped on a mistaken fixture locator. Only the owned driver was corrected; the full subsequent run passed. No product test failure was concealed. The portable helper here takes an explicit repository root; it neither copies nor imports the old private absolute-path helper.

Before/after, all1474 raw source/control files were unchanged; their raw-hash-map digest was `940c6252d373392d329ec1f0cda6477df25310ba068a595eea90e01f57b79726`. The1267 protected map digest was `484bcc02fbc6967b12407478769fd9f15e1616d4f926c7127bff3d90e7b8bca9`. All22 explicitly recorded input/control files, including archived001 code,001 packet/handoff/verification/projection, preparation002 and old helpers/reference report, were also unchanged. No Git writes, author-file edits, Lean/build/model/reference execution or admission changes occurred.

Reproduce from the repository root, without heavy builds:

```text
python -B reviews/lean-433-integration-20261201/runtime-inputs-002/review_checks.py --root .
```

## Exact byte bindings

All listed new files have raw bytes equal to their CRLF-to-LF-normalized bytes. Git blob IDs below are computed from LF bytes, not claims that objects were written.

| Repository-relative input | Raw/LF SHA256 | Computed LF Git blob |
|---|---|---|
| `benchmarks/quantumcomputingbench/src/qcb_runtime_inputs.py` | `b56c055f3b5884e805ff9377df987635156c1abc177e357c3344d1fa2654d59c` | `80956f7d4b4a53a2f4792fea85ddc0e9dce27536` |
| `benchmarks/quantumcomputingbench/scripts/runtime_inputs.py` | `74c3fecd64b2378aa9a358c967f3a3e7ba8774ebb3fac091b9643e6df1d12958` | `134975e5b9aa0f074b957979c959a39736b66e40` |
| `benchmarks/quantumcomputingbench/tests/test_runtime_inputs.py` | `144023991c4e7d66d92f19477bb995cee58dfe5df84177965a94a37f31fc53d9` | `6d2c383e6259e6166b76f3efdc82f00fd946d4a0` |
| `benchmarks/quantumcomputingbench/manifests/runtime-lean433-v1/inputs/reference-inputs-002.json` | `6f6439188acb8d07d9f764b3f8908588c7d483edf5868fb6187ac1adcc11a15f` | `a1c3a5669b5934ee265d03cb6ec18a3b805aebae` |

Input002 canonical digest: `dfb72782525b58552eeefa98c2dd6b9dde4f01f86a096cfd9baca73d39bc49bd`; previous001: `497a3542d32b81b262381b4d80e01a69cdc6da378d32371b036c29ca06255a80`. Preparation002: `9a8adf5128f43574ff202d4c7bf8279f36616b045827f2d89370d3d10d3f7a82`. Source catalog: `5269b9f2521e3bf14db293fea34895f6e44a387c2479c164407b4d16dd9a2247`. Historical projection: `4914dbb124d47364de2363d6c5c7cfa1a17d537d8533888216cf87661fc35576`.

Owned `observations.json` SHA256: `b526cac7d7c360feafdfa719161e9e2bc3352d013c5bf0c0cd9c6657a1517ecc`; portable `review_checks.py`: `4a2f475b32aa4b98ae3cadcf30bd6a0f8d0983a7ce1f7d186bcc9bf3f9b131a9`. The receipt binds this review and every exact input/output. No blocking finding remains in this bounded package; separate reference-compatibility failures and proposed repairs remain outside acceptance.
