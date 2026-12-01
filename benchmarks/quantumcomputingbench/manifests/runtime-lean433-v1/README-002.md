# Preparation revision 2 — still NOT ADMITTED

Revision 1 is independently REJECTED: its observed-newline heuristic let an
explicitly raw LF artifact accept CRLF mutation. The exact independent report,
observations and receipt are linked and content-bound in verification-002.json.
The old code/test/CLI are archived byte-for-byte in attempts/code-001; old
preparation.json and verification.json remain unchanged historical evidence.
Neither the old preparation-integrity result nor any verdict is refreshed.

Revision 2 keeps version runtime-lean433-v1 but selects preparation-002.json,
with preparation_revision 2 and explicit predecessor digest 8364f854…. It stays
PREPARATION_ONLY_PENDING, admitted:false, current_benchmark_pass:false. Its new
canonical digest is 9a8adf5128f43574ff202d4c7bf8279f36616b045827f2d89370d3d10d3f7a82.

Hash policy now comes from the exact pinned .gitattributes at authoring base
4e83c962…, using git check-attr --source. User/system attributes are disabled;
active repository info/attributes is refused. Explicit -text/-eol is raw even
when the original blob happens to be LF. The same policy governs pinned
current-source checks. No source/review bytes or Git settings were modified.

Eighteen Python-only unit tests pass, including real read-only LF→CRLF and
CRLF→LF negatives. A guard rerun confirmed zero actual local gate/provider
reads in default units. Separately, the real validate command reread all
artifact/source/attribute/gate/provider/graph/native bindings and returned
PREPARATION_ONLY_PENDING. It did not run Lean or a current reference.

Runtime/full gate remains 32a5cc29…, proof digest 88a2b07a…. Authoring base 4e83c962…
and subsequent report-only commits are not relabelled as runtime execution.
All 58 source-pair reviews, 339 use-site associations and 12 current-reference scopes
remain pending in this packet. No CURRENT pointer or loader/site/CI/scoring/
verifier mutation exists. Distinct exact-byte revision 2 review is required.
