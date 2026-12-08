# Actual parent full Lean 4.33 gate at checkpoint 3aa9fb0

The unchanged `website/scripts/run_lean_gate.py` was actually executed against
contribution HEAD `3aa9fb05ddbfb175fe68aed173d10c560bbe8b82` on 1 December 2026.
`lake build`, `lake build Tests`, and all 202 discovered source-module targets
(batches of 40) exited successfully. The compiler reported Lean 4.33.0, Windows
x86-64, commit `d8b18978322de05a8f3dba51ef03cf5461676c17`.

The exact emitted `lean-gate.json` has raw SHA256
`f33538f9ac626433776b8ab529c05cba8015d85d737cda9fd5a6774a29419190`.
Its completed timestamp is `2026-12-01T11:39:51.668617+00:00`; proof-input digest
remains `88a2b07ab6ca13e7c19c4e84ef80660f724d20d438ca7b27770298c5c5cf305e`.
The private combined command log has SHA256
`55653dd39bd9282203e0a85178f41a16b8eff904ca4fa9fa204de111884931a9`.
It is not published because diagnostics include local source locations.

This is a real standard gate using up-to-date/inherited build caches, **not a
cold transitive rebuild**. A preceding `lake --no-build build` independently
reported all 3399 jobs up-to-date; its diagnostic output is not substituted for
the actual standard gate. The reproducible Windows Verso compatibility patch
remains present in the local dependency checkout.

The previously actually built standalone Blueprint was copied, without
overwriting another output, from the pinned runtime32 reader checkout after
Git verified equality of every designated Blueprint input at this checkpoint.
Both source and destination index files have SHA256
`037ed6c1eeaab21b42d3b93db755d85dc38ef2fcf0d04f9ad6319a299dd6719f`.
This copy is inherited documentation output, not a new Blueprint compilation.

Uncommitted website/CI/admission integration changes were outside the unchanged
scientific proof inputs. This gate does not accept those changes, qualify the
benchmark, deploy the site, merge main, close the Hermite scientific ROOT or
make an independent-kernel claim. Subsequent publishing revisions need their
own matching gate or the existing strictly checked identical-input inheritance.
