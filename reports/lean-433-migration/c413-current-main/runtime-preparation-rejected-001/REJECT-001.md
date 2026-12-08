# Independent rejection: frozen runtime preparation 001

Identity: `agent-task:runtime-preparation-independent-review`.

Verdict: **REJECT for preparation integrity**, limited to the exact frozen bytes below. This is an implementation/integrity finding, not negative mathematics, not a source-paper verdict, and not main/QA admission. The package itself remains `PREPARATION_ONLY_PENDING`, `admitted:false`, `current_benchmark_pass:false`.

## Frozen inputs

Observed authoring HEAD: `4e83c962dfeb1a3202e0cfcee487876bf9bdba8b`. The claimed runtime/full-gate commit remains the distinct `32a5cc29db08839cd2429e0d60ad3a386c4223d7`; I did not relabel it as an execution at the authoring commit.

| Input | Raw SHA-256 |
| --- | --- |
| `benchmarks/quantumcomputingbench/src/qcb_runtime_association.py` | `7929486466b1ddd30a8141feceb60edb45266cc48ddb9a9ca1798144f4b2f357` |
| `benchmarks/quantumcomputingbench/scripts/runtime_association.py` | `a19a9e77be20e5a54589c0d93769bd53f148a523742b9061ba189a385bcd42fb` |
| `benchmarks/quantumcomputingbench/tests/test_runtime_association.py` | `a6ec9e213b37a507146a10ba40dbc1d42600fba172a7de01023a6bd85c43e7c3` |
| `benchmarks/quantumcomputingbench/manifests/runtime-lean433-v1/preparation.json` | `c604ed8d9728d30e08221ec5b7db7f6fcca46b54ec26a56ddd61e1ab774a449d` |
| `benchmarks/quantumcomputingbench/manifests/runtime-lean433-v1/README.md` | `29081811c78c5f43b5b5c8fe4eb51c76843ac66c727a4d6e137905e6930469bb` |
| `benchmarks/quantumcomputingbench/manifests/runtime-lean433-v1/verification.json` | `11520a7cc25ab7ae5d8f3711a4c4bd5ceb9f82d44c511a910e54b7b0ef4282f2` |
| `benchmarks/quantumcomputingbench/manifests/runtime-lean433-v1/preparation-failures.json` | `17b1c8362e94f6d56937b84415a66ada47e3a0c2aef938a2225fe4d7e95a2495` |
| `benchmarks/quantumcomputingbench/manifests/runtime-lean433-v1/attempts/preparation-001-before-hermetic-tests.json` | `6a987968db4fc9a9c85f7bab6fef0b835511586e6f50da23f00edae6888e1ecd` |

The code/test and current candidate hashes matched the author's byte inventory; the review did not use the author's pass verdict as evidence. I read the actual complete module, CLI and tests, package README and metadata, the existing core read/write helpers and runtime documentation, and the relevant already-read publication/trust protocol.

Current candidate canonical digest: `8364f8546a7d3caf7fc493c7be459301c095eeb556d865b2112afde2c0326f43`. Proof-input digest: `88a2b07ab6ca13e7c19c4e84ef80660f724d20d438ca7b27770298c5c5cf305e`.

## Blocking finding: an LF raw-preserved artifact may drift to CRLF undetected

Location: `benchmarks/quantumcomputingbench/src/qcb_runtime_association.py:141–144`, inside `protected_artifacts`.

The implementation infers raw-byte protection from the *observed newline content*:

```python
raw_pinned = raw != _lf(raw) and _blob_hash(raw) == oid
policy = "raw" if path.endswith(".pdf") or raw_pinned else "sha256-lf-text-v1"
canonical = raw if policy == "raw" else _lf(raw)
```

Consequently, a protected Git blob that was originally LF is always treated as LF-normalized text, even when its path is explicitly a `-text -eol` immutable review artifact. A change to its actual raw bytes from LF to CRLF is normalized away and does not change the preparation's protected-artifact inventory. That contradicts the advertised protection for raw-preserved review artifacts.

Concrete independently reproduced witness:

- Artifact: `benchmarks/quantumcomputingbench/reports/nonlean-intake-20261104/delivery-first.json`.
- `git check-attr text eol -- <artifact>` reports both attributes `unset`, consistent with the repository's explicit raw-preservation rules for this intake.
- Original raw SHA-256: `0049c7dfd4857986ed514f7cd7a6b1bf2ff09a1ceaaf2183d7e0067c69d80b90`.
- In-memory LF-to-CRLF raw SHA-256: `57e7245169cf62d54d2a03c9d416097eba5c253ca0dbcd6c9869f9fa2d46f3d2`.
- The artifact is reported under `hash_policy:"sha256-lf-text-v1"` rather than raw preservation.
- `protected_artifacts()` accepted the changed bytes and returned an entirely identical 1,267-artifact inventory.
- More strongly, the actual `validate_preparation()` recomputed against those in-memory changed raw bytes and still accepted the original, unchanged candidate/digest with `PREPARATION_ONLY_PENDING`.

The probe changed only the return bytes for this one path through a read observation wrapper. It did not edit the artifact, packet, code, attributes or Git data. The actual file's raw SHA-256 remained the original hash afterwards. The full adversarial validator run explicitly checked that the source module remained at the frozen 001 hash before and after execution.

This is not an admission bypass—the result remains non-admitting—but it is a false positive in this package's claimed preparation-integrity protection. Passing unit tests and the ordinary real validation do not resolve it.

Required successor direction: determine raw-versus-LF identity from an independently pinned path/attribute policy, not current newline content. Preserve raw identity even when the original raw object happens to contain LF only. Add a real protection negative for a raw-preserved LF artifact changed to CRLF. Preserve this rejected code/candidate/outcome rather than refreshing its hash or calling the original extraction accepted. Any successor requires its own frozen byte review.

## Other reviewed boundaries and independent observations

The default unit suite passed all 15 tests. I independently installed read guards on `Path.read_bytes` and `Path.read_text` that reject actual access to `_out/lean433/lean-gate.json` or any `.olean` file. All 15 tests passed with **zero actual local gate/provider read attempts**. This supports the documented limited hermetic claim: the synthetic recomputation fixture and stale-gate negative do not require local build outputs. The suite is not independent of repository source and pinned Git history, and its synthetic passing fixture is not real runtime evidence.

The independent real CLI command `runtime_association.py validate` exited zero in approximately ten seconds and returned only preparation status, no admission. It actually recomputes source/proof/gate/provider observations; no Lean or heavy build was launched. The returned pending scope was 58 source-pair reviews, 339 operative use-sites, and 12 current reference runs. The real validation success and the adversarial false positive are separate observations.

The current packet explicitly binds 207 proof/config sources, 202 module names, 204 observed local providers, and a gate record whose commit is `32a5cc29...`; the distinct authoring base `4e83c962...` is retained. The provider scope correctly disclaims authentication of build execution or transitive package provenance. The code checks explicit version, full command/module/proof-input associations and 4.33.0 version text; this review does not authenticate the recorded build or compiler execution.

The seven relocated native excerpts are compared literally with the historical packet, and the old decoder is not labelled a new blind run or promoted current verdict. The graph crosswalk retains the frozen node identities, all old edges and exact AND-hyperedge data; added nodes have no new admissions. The respective code paths include concrete negative tests for moved/wrong locators, removed frozen identities and altered AND tails. The packet leaves graph/anchor/native/warmup and source-pair semantic association reviews pending; these are not fulfilled by this code review.

Reader-side `_path` rejects noncanonical, external, symlink/reparse and missing-file paths. The CLI has no `admit` command and ordinarily refuses an existing `preparation.json`. The fixed output path, legacy writer and reader-side path checks should not be represented as a general adversarial concurrent-filesystem security proof; a temporary symlink-output probe could not run because Windows denied symlink creation. That environment limitation is not the blocking evidence and is not a claim that a destructive exploit occurred.

No old loader/scorer/target/split/CI/CURRENT implementation change was found in the actual tracked diff; the new module is not imported by the searched old loader/site/CI paths. Protected artifacts, author files and live Git data were not edited during the review. The only temporary write probe used its own temporary sentinel, failed at symlink creation, and was cleaned up without modifying any repository file.

## Disposition

Do not accept frozen 001 as an integrity-reviewed preparation. Retain its `PREPARATION_ONLY_PENDING`/false admission flags and the rejected attempt, then independently review a newly sealed successor after the raw-policy correction. No source-pair, graph, native, reference execution, current QA, scientific proof, publication or main-readiness approval is granted here.

Failure classification: `IMPLEMENTATION_FAILED`. There is no mathematical counterexample and no scientific route retirement. This rejection report is kept in the reviewer's owned evidence area, not installed as an accepted review under the repository's admission/review directory.
