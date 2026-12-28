# Seven proposed corrections for sparse encodings and singular transforms

These are first question successors to seven **withdrawn public test items**. Each keeps its core ID, family, split, assumptions and five ordered graph assignments. Every question changes its contract and becomes question version 2. The proposal schema is v1 for a question-only revision and v2 when the conventions also change. This directory has no effect on admission, score denominators or releases.

| Proposal | Schema | What the student must distinguish | Review |
| --- | --- | --- | --- |
| [211](plan-211.json) | v2 | Simple padding can fail. Masked copies complete the regular graph. Count active labels separately from wires. | [211](plan-211-review.json) |
| [212](plan-212.json) | v1 | Permutations may miss a nonzero entry or route it twice. A mask cannot create a missing route. | [212](plan-212-review.json) |
| [213](plan-213.json) | v2 | Row lookup must be undone after the swap. A forward permutation can leave work behind. | [213](plan-213-review.json) |
| [215](plan-215.json) | v2 | A principal root can lose a negative real sign. The corrected swap needs directed phase access. | [215](plan-215-review.json) |
| [217](plan-217.json) | v2 | Agreement on a fixed spectrum need not imply global parity. The null bases matter for the balanced expression. | [217](plan-217-review.json) |
| [218](plan-218.json) | v1 | The dilation qubit and the success of a separate signal measurement answer different questions. | [218](plan-218-review.json) |
| [219](plan-219.json) | v2 | One nonnormal square rules out three basis choices. The balanced reciprocal uses the adjoint. | [219](plan-219-review.json) |

## Evidence and limits

The [manifest](manifest.json) binds the prior findings, original digests, proposed records and reviews. The author prepared the questions and answer steps. A separate AI solver saw the proposed prompts without the proposed answer keys. Another AI reviewer checked the reconstructions, mathematics, scope and revised grading criteria. The comparison used the public release and withdrawal records. The assembly check also compares the mathematical fields against the native authoring rows. The native and release records have different source metadata.

These checks use repository records. They grant neither human approval nor formal certification. There was no fresh verification against the external textbook PDF. In particular, 215 stipulates the principal argument in `(-π, π]` and introduces a phase oracle for the repair. The revised convention and construction are part of this question.

The historical source registry and the one at the authoring base have different hashes, recorded in the manifest. For `lin-wiebe-2026-qasc` the scope text changed. The historical withdrawal check depends on the entire registry. A maintainer must reconcile the source binding and review the proposed contracts before any current-policy decision. No registry has been replaced or patched here.

## Reproduce from the repository root

```sh
P=benchmarks/quantumcomputingbench/tracks/non-lean/packages/52e85c59-9326-4903-bb2c-6433e14cfc66
python -B "$P/check_successors.py"
python -B -m unittest discover -s "$P" -q
out=$(mktemp -d)
python -B "$P/check_successors.py" --export "$out/separated"
```

The checker compares the proposals with the historical projection of the held population, verifies local sources and reconstructs the four reviewed input digests. The exporter requires a new directory. Give a solver only `questions.jsonl`. Keep `operator.jsonl` separate. Both files use the same opaque join IDs. All seven tasks are public, so this separation cannot establish a hidden evaluation.

For a separate check using the historical policy resolver, copy only this directory to an isolated worktree. The resolver constructs seven views in memory without writing a policy. Each reports zero additional cores.

```sh
old=$(mktemp -d)
git worktree add --detach "$old/source" b5373332e9cdc8e1b4cfe997ccd8966d95fcaed5
mkdir -p "$old/source/$(dirname "$P")"
cp -R "$P" "$old/source/$P"
(cd "$old/source" && python -B "$P/check_successors.py" --historical-replay)
```

Historical replay requires the exact historical commit and clean tracked files. It checks the older resolver against its own source registry. The current admission decision stays open.
