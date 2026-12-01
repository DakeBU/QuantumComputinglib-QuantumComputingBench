# Fixed benchmark runtime and evolving library publication

Identity: agent-task:lean433-current-qa-map. Design addendum only; no frozen
preparation/input/release source guard is changed by this note.

The first Lean4.33 benchmark runtime is an explicit frozen scientific epoch:
32a5cc29db08839cd2429e0d60ad3a386c4223d7, its exact207 proof/config inputs,
202 module targets, actual full gate/providers, frozen benchmark tasks/graph,
reference receipts, proof successors and independent qualifications. Actual
authored replay checks out THAT runtime, not whichever publication HEAD is new.

The latest QuantumComputinglib publication is a distinct context with its own
complete Lean/publication/Blueprint/source-link/browser gates and code/source
hashes. Future lattice modules or unrelated new graph/atlas nodes do not become
benchmark tasks automatically and do not silently change the benchmark runtime.
Nor should adding such nodes force the same29-course/16-diagnostic benchmark to
pretend it executed at the new publication HEAD or replay solely because the
library grew. Source links and evidence panels must identify which epoch each
record describes.

Current stage1 correctly requires source207 equality against today's integration
checkout while preparing this initial migration. A future reviewed admission API
must take separately explicit benchmark-runtime and publication contexts and
validate each against its OWN pinned inputs. This is not a missing-source
fallback or hash waiver and does not weaken the frozen stage1 check. An absent
or changed benchmark-runtime source still fails its own validation; latest
library proof gates stay mandatory. A changed benchmark task/runtime/source
scope requires an explicit benchmark successor version with fresh required
qualification. Existing historical private assessments/profile records remain
historical unless the authorized owner explicitly requalifies them.

Minimal later shape: load_benchmark_release(version, runtime_context), then
bind_publication_context(publication_commit, current_library_gate, graph_map).
Retain old benchmark graph IDs and exact node/edge/AND-tail mappings; new live
library nodes carry no implied QA admission. No new production API is introduced
by this addendum; the eventual implementation requires independent review.

Current reference postvalidation boundary: the first full-corrected reference
postvalidator's V1 integrity result is not sufficient admission authority after
independent tamper tests exposed missing raw node/pipeline/final-boolean/class/
isolation/request-echo bindings. Actual live sources/actions/Lean runs are not
relabeled failed by an offline-validator gap. Retain V1 unchanged, and require
the independently reviewed full-field validator successor and its tamper tests.
Some course runs did not originally retain complete temporal request metadata;
bind their honest raw echo/session summaries rather than retroactively claiming
to reconstruct the full original request hash. Stage1 consistency primitives
and historical public qualification flags alone cannot close this admission gate.
