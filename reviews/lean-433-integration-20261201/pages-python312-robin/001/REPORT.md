# Bounded Pages Python3.12 / direct Robin diagnostic review001

Reviewer: agent-task:lean433-publication-audit. Author: agent-task:root-lean433-integration.
Date: 2026-12-01.

Verdict: ACCEPT_BOUNDED_PAGES_PYTHON312_ROBIN_CODE. This is additive to, not a
rewrite of, current-reader-dispatch/001 and its original seventeen-file freeze.
Only pages.yml is superseded by this exact raw hash:
da84cb41cb50e8a02cc4a87b239891338f8d2b927edf3b377eda5d9e1b2f64fd;
LF hash d734c2a513051cb5f46419db396dc58fc33a6f9f5245ca4af89a530992c37a6a.
New Linux jobs and the full publication run MUST actually pass. This review
does not trigger them or claim that they have passed.

## Independent diagnosis and limits

The actual failed job142672921708 ran merge ec1033cf3b35738feceaa9f38be5dc9b526f4c60
on Ubuntu26.04.1/image20261122.9.1. Its log shows NumPy1.26.4 downloaded as a source
archive and built into cp314, with SciPy1.17.1 cp314. At13:43:59 the replay reports
Lean passed, other executable cases passed, but Robin acceptance is empty and
passed is false after3.327523seconds. The raw Robin child exit/stdout/stderr are
not retained in the published replay payload, so the original exception or
signal cannot be reconstructed from this summary.

NumPy1.26.4's primary release notes support Python3.9–3.12, not3.14:
https://numpy.org/doc/stable/release/1.26.4-notes.html . Both3.11 and3.12 are
reasonable supported minor pins;3.12 aligns with the actually exercised local
3.12.14 executable environment. The existing contract lanes deliberately retain
their separately reviewed3.11 choice. This is a supported-runtime correction,
not proof that3.14 uniquely caused this Robin failure. Transitive dependencies
are not converted into a complete lockfile by this change.

The latest successful Pages run46376977059/job141706800358 and main-b537 run
45223083326/job137862242978 both SKIPPED the proof-trust/executable-replay step
and restored proof artifacts. The former used the same Ubuntu26.04/cp314-built
NumPy1.26.4/SciPy1.17.1 environment. Neither is evidence of a successful Robin
export under that environment. Exact b537-to293 diffs show the exporter, replay
wrapper, requirements, IR, runner and backend Python sources are unchanged.

Static inspection finds no project-owned JSON print before the exporter's one
final JSON summary; artifact writers create files rather than print JSON. The
existing parse_last_json actually decodes from the FIRST opening brace to the
end, and silently maps decode failure to an empty object. Pure probes against
the exact unchanged function on3.12 confirm that one JSON value or a plain-text
prefix works, while two JSON values, a brace-containing prefix, or no stdout all
produce an empty object. These disclosed probe strings are not recovered failure
output and do not establish that extra JSON occurred in Linux. An exception,
signal, malformed output or prefix pollution remain observationally ambiguous.
No additional reproducible Linux-specific mathematical/backend defect was
established; a fresh Linux direct export remains the required discriminating test.

Primary actual log locations:

- https://github.com/DakeBU/QuantumComputinglib-QuantumComputingBench/actions/runs/46642080143/job/142672921708
- https://github.com/DakeBU/QuantumComputinglib-QuantumComputingBench/actions/runs/46376977059/job/141706800358
- https://github.com/DakeBU/QuantumComputinglib-QuantumComputingBench/actions/runs/45223083326/job/137862242978

## Exact bounded implementation

Independent YAML comparison against Git293 proves the entire old workflow is
structurally identical after removing ONLY these allowed additions: the direct
robin-export job, setup-python3.12 before every verify Python command, the NumPy
binary-only install option and verify's additional prerequisite. Thus all old
commands, conditionals, triggers, permissions and deployment gates are retained.
The original full replay and exporter remain in verify; no check is replaced by
the new diagnostic, no continue-on-error or success fallback was introduced.

The direct job has a separate fresh Ubuntu checkout, complete Git history,
contents:read permissions, Python3.12, fixed executable requirements and
--only-binary=numpy. It invokes the actual exporter directly with -X faulthandler,
so normal stderr and native-fault tracebacks reach job logs without the lossy
replay-summary wrapper. The exporter writes generated files INSIDE this ephemeral
job checkout; read-only refers to repository authorization, not a false claim of
zero local output writes. It uploads/transfers no artifacts to verify. Verify has
its own checkout and must wait for BOTH qcb-contracts and robin-export; deployment
still waits for verify and remains main-only. Original dual-platform/dual-epoch,
Lean/Blueprint, source/trust, real container/site/browser gates remain mandatory.

--only-binary=numpy rejects a NumPy source-build fallback; it does not falsely
claim all dependencies are wheel-only or prove numerical correctness. Setup is
the existing v5 action family, used only to select a supported interpreter before
installation and tests. No scientific source, exporter, verifier, threshold,
scoring, old seal or proof input is changed.

## Actual checks performed here

All other sixteen files match the original freeze's exact raw AND LF hashes.
The old freeze001 and prior review are unchanged. New Pages raw/LF hashes were
checked before/after. Independently reran29 current reader/runner tests, including
five real-qualified-provider consumer tests. Also actually ran six Robin/replay
unit tests in Python3.12.14 with NumPy1.26.4/Qiskit2.4.2; all pass. These finite
table/operator and invocation tests are not the full three-artifact exporter.
The review neither runs exporter main nor writes original-workspace outputs.

No Lean, main website build, CI rerun, push or Git write was performed. The
parent's separate successful Windows ec1033cf export is supporting local evidence,
not an independently repeated Linux result. The old Linux failure remains failed.
Main/website publication, merge and deployment still require actual new job and
complete downstream gate results, not this bounded code review alone.
