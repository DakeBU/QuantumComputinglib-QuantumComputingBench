# Repeated controls and suffix memory

This [public proposal batch](manifest.json) contains two related-question
families. Each has three tasks with two separately graded derivations.
The proposed split for both families is `test_public`. There are no new
canonical admissions, training examples, or claims of hidden evaluation.

The links below include operator keys. Use the export below to obtain
question-only inputs. Each criterion is worth one point. Accept equivalent
arguments with the stated domain and precision. Difficulty labels are
provisional. The node count includes targets and supporting declarations.

| Record | Problem | Level | Nodes |
| --- | --- | --- | ---: |
| [R1](../../proposals/11a7d07c-2d5b-4692-a482-ba935098a6f1.json) | Distinguish reachable controls from recursive compiler reads | D2 | 8 |
| [R2](../../proposals/e4edfa4c-2059-469c-8a2f-d2681da0ce96.json) | Drop a physical control with the smallest worst-case error | D3 | 6 |
| [R3](../../proposals/c88858fe-1ff8-4107-8598-a92bd242eb26.json) | Determine how wire reuse amplifies or cancels coefficient errors | D4 | 6 |
| [Y1](../../proposals/cdd084ac-cdb1-48d4-9ee4-08595c2a21c9.json) | Keep exactly the boundary directions visible in the suffix | D2 | 6 |
| [Y2](../../proposals/0b6fb7de-2694-4f79-9abf-7f0cc16e6773.json) | Decide whether a mean-optimal compression can also be uniform-optimal | D3 | 5 |
| [Y3](../../proposals/f49d8722-ec41-4186-a908-b0ce9cb5adb3.json) | Optimize guaranteed success subject to a failure-space budget | D3 | 6 |

## Mathematical coverage and exposure

R1 uses the exact block semantics, which exclude the target from the
control wires but allow a control wire to occur twice. R2 changes the
criterion from a Frobenius fit to a minimax fit on the rotation circle.
R3 groups characters that become identical on physical assignments.
The matrix-distance and phase arguments overlap LA015, LA016 and prior
proposals. Count only the compiler savings for the specified construction.
Those numbers give no general circuit lower bound.

Y1 uses the rank of a restricted suffix map. Y2 asks how much of its
output to keep under two different losses. Y3 instead preserves the full
map up to a common scale and allows an orthogonal failure component.
They share the Gram calculation with prior train exercises, including
the tensor-train cross-Gram proposal. The defect rank in Y3 touches
the one-step part of the repeated-transfer problem. Every record
documents its closest comparisons. Keep the shared work together when
evaluating exposure. The comparison is local and does not clear global
deduplication or independence across splits.

## Evidence

The author prepared the prompts and keys. A separate AI solver received
only the six prompts. A third AI reviewer inspected the source declarations,
compared prior public material and checked the proposed solutions against
the independent derivations. The manifest binds these five inputs.
The graph records declaration ownership. Mathematical applications,
including the minimax result and spectral optimizations, are additional
reasoning. No human review, Lean run or model evaluation is claimed.

The graph snapshot is `qcb-snapshot-ffa644f0da3031a1ce754b9a`. Source
identities refer to `86b9e677566498da04faebcf4e5ed57f177c6bb1`.
Four of the five complete files changed by the authoring base
`287dfb7ad50da38142e210d125cadb88cbd2f65f`. The checker verifies the
full frozen files and locates each of the 16 cited definitions or theorem
statements verbatim at the authoring base. This checks text, including
the statement of the Gram identity whose proof changed. It cannot show
that all imported definitions, proof terms or build environments agree.

## Reproduce from the root

```sh
P=benchmarks/quantumcomputingbench/tracks/non-lean/packages/164462f7-4c96-4297-b271-de6f97d68f9b
out=$(mktemp -d)
python -B "$P/check_batch.py" --export "$out/separated"
python -B -m unittest discover -s "$P" -q
```

Use a checkout with both source commits available to Git. Only
`questions.jsonl` goes to a solver. The separate `operator.jsonl`
includes solutions and review evidence. The opaque join key is unique
to this batch. The tests cover unreachable addresses, angular wrapping,
sharp error amplification, boundary null spaces, incompatible optimizers,
rank-deficient failure cases and stale reviews. The historical curriculum
export is unchanged with these six proposals present. Its legacy
input checks remain in force. Use the current benchmark validator for
the current edition.
