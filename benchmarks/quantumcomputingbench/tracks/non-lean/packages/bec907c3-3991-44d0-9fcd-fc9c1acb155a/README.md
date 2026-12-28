# Local gates, state tests, cubic samples and repeated clean blocks

These are twelve public mathematical questions in four proposed families.
The [manifest](manifest.json) binds each UUID to one reviewed draft, the
frozen graph, its source files and the nearest public comparisons. The
[shared contract](../../../../shared/CONTRACT.md) reserves admission and
split decisions for maintainers. The batch changes zero canonical cores.

## Read the questions

Each link below opens the **operator** record including solutions. To run
a question-only exercise, use the export described below. Each item has
two assessable steps. Assign one point per criterion, with partial credit
for a correct intermediate result. Equivalent proofs satisfying the same
hypotheses and conclusions earn the same credit. Difficulty is provisional.

| Draft | Mathematical task | Level | Source nodes | Proposed split |
| --- | --- | --- | ---: | --- |
| [W1](../../proposals/b0b720f7-bb6f-465b-a378-1475a53fb236.json) | Detect a spectator-dependent gate | D1 | 5 | train |
| [W2](../../proposals/ccc38b8d-a720-48ed-9ef0-648ea376b4d3.json) | Project a full matrix onto one-wire operations | D2 | 4 | train |
| [W3](../../proposals/1d6edb4f-b276-4d7a-b4b3-5ea93bb77fdc.json) | Resolve the unitary local fit when its mean loses rank | D3 | 4 | train |
| [H1](../../proposals/b2dd66d9-73a3-49dd-b75d-507c1837fa1f.json) | Reconstruct a qubit from two pass rates | D2 | 7 | dev |
| [H2](../../proposals/b5706a7d-f82c-4ecf-8870-a42e3e2e641d.json) | A robust guarantee against the worse of two tests | D3 | 7 | dev |
| [H3](../../proposals/1d3d8d3b-3b09-45a9-bf56-da56ce9b4884.json) | From single-wire failure rates to a sharp product-state certificate | D3 | 10 | dev |
| [C1](../../proposals/abd0db74-c094-4595-980a-20369b43c7b5.json) | Price two encodings of a cubic column | D3 | 7 | test_public |
| [C2](../../proposals/5d4ca78b-cad5-449e-a60f-5be143cb9520.json) | A uniform first column does not implement a rank-one block | D2 | 7 | test_public |
| [C3](../../proposals/3265600c-bb89-4ec7-9271-3617543089ca.json) | Finite-grid prefix bias of a cubic state | D3 | 6 | test_public |
| [M1](../../proposals/5b25e16e-f561-47cb-9463-7a4daf56fe1c.json) | Count reversible completions with and without a spectator | D2 | 8 | test_public |
| [M2](../../proposals/180d1a0d-7b47-499c-859c-135812975a9c.json) | Which false returns can a second application create? | D3 | 5 | test_public |
| [M3](../../proposals/492e59e4-e8ac-435b-9ce5-bed75f89b0ec.json) | Size the memory of a repeated clean compression | D4 | 7 | test_public |

## What the tests distinguish

- **W.** An operation can preserve transition probabilities yet fail to
  be local to a named wire. The next two questions separate fitting a
  common matrix from fitting a unitary. Keep the shared block average
  together. The phase diagnostic touches LA016 and the graph pilot,
  so review that overlap before considering any training use.
- **H.** The two elementary preparation circuits also implement pass
  tests. Derive the feasible observations, a robust minimax guarantee
  and the consequences of correlations across wires. The measurement
  setup overlaps public workbook material. No tomography primitive or
  independent error assumption is supplied.
- **C.** The same cubic grid appears in a rank-one map, a diagonal
  operator and a distribution on addresses. Distinguish a correct first
  column from an operator identity. The legacy training item
  `breadth-cubic-unnormalized-operator` exposes part of the setup.
  C1 and C3 share a sixth moment. Keep the whole family public.
- **M.** Specify the partial transfer once. Count its completions and
  determine which unwanted returns are possible after reusing the
  workspace. Then prove a dimension bound for every horizon, even for
  general unitaries. BE010 and the earlier graph exercise on shared
  flags expose a related failure mechanism. The general one-use dilation
  and defect arguments in Plan011 and Plan506 remain separate targets.

Every slot records the specific differences and shared reasoning under
`review.source_checks`. The comparisons cover the public catalog, workbook
and relevant legacy and graph questions. Private holdouts are unavailable.
Keep all four families in the proposal inbox pending global reconciliation.
Proposed splits restrict review exports. They grant no training clearance
or claim of independent held-out performance.

## Evidence and provenance

The author was the root AI agent. A separate AI reader solved the twelve
question-only contracts before consulting any answers. Another AI reviewer
compared those reconstructions with the author's proofs and rubrics. The
source reviewer suggested some topic directions and checked the exact
questions against the source and neighboring material. That role is
separate from the question-first reader. The manifest records the actual
agent labels and canonical JSON digests of these five inputs. Each packet
also binds its question, reference, step mapping and review to content
digests. There was no human approval, Lean replay, model scoring or
formal promotion.

Use the graph at `86b9e677566498da04faebcf4e5ed57f177c6bb1` for declaration
locations. The 35 source cards bind original file bytes and lines at that
revision. A module ownership edge locates a declaration. The separate
step-to-node mapping expresses how the author used the mathematics.
Neither counts proof dependencies or establishes correctness of an
extension. In the M family the local step key `index` means the
three-register system index, as recorded by its alias in the manifest.
The W family uses little-endian wire indices.

## Reproduce

Use Python 3.11 or later, the benchmark requirements, a full Git history
and the repository root. Use a new directory for every export.

~~~sh
P=benchmarks/quantumcomputingbench/tracks/non-lean/packages/bec907c3-3991-44d0-9fcd-fc9c1acb155a
python -B "$P/verify.py"
python -B -m unittest discover -s "$P" -v
python -B "$P/verify.py" --export _out/qcb-local-operations
python -B benchmarks/quantumcomputingbench/scripts/current_bench.py --version qcb-current-lean433-v1 validate
~~~

The verifier checks the historical catalog through the repository's
validated projection, verifies graph source bytes with `git show`, and
passes the entire two-track inbox to the shared proposal validator.
It scopes content digests to this package so other authors can add
unrelated UUIDs. The tests cover forged admissions, changed contracts,
review substitution, answer separation and small mathematical witnesses.

The legacy `scripts/curriculum.py` rejects the newer Lean inputs on base
`287dfb7ad50da38142e210d125cadb88cbd2f65f`. For a second check, we placed
only these twelve UUID proposals into a separate checkout of
`b5373332e9cdc8e1b4cfe997ccd8966d95fcaed5`. Both legacy `validate` and
`export` passed there. The exported catalog matched the unmodified
historical export byte for byte. This checks the legacy inbox interface
only. No frozen input was waived or replaced on the working branch.

Each split has `questions.jsonl` and `operator.jsonl` with matching opaque
IDs. Give respondents only the assumptions, conventions and question.
Keep IDs in the harness. The operator records contain references, source
locators, review evidence and grading criteria. All these files are
public diagnostic material. No hidden test or pooled score is defined.
