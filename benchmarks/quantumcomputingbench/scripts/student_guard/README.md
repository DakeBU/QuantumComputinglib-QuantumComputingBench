# Check the portable workspace before a student run

The [portable launcher](../../runtime/portable-v1/run-student.sh) mounts the
whole output directory. The reference control in the
[portable instructions](../../runtime/portable-v1/README.md) also writes
there. If an operator runs the control first and then reuses that bundle,
a student could read the control output. Keep separate bundles for student
work and operator controls.

This optional wrapper invokes the existing CPU bundle builder for a fresh
directory. It prints a receipt covering the original student-facing files.
Run the check immediately before each launch. The pinned launcher does
not invoke it automatically.

## Operator procedure

Use a trusted checkout, a private parent directory and a shell that stops
on errors. From the repository root on Linux, prepare a development bundle
and check it.

```sh
set -eu
umask 077
guard=benchmarks/quantumcomputingbench/scripts/student_guard/student_guard.py
parent=$(mktemp -d)
bundle="$parent/student"
receipt=$(python3 -IB "$guard" prepare "$bundle" \
  --version qcb-current-lean433-v1 --track nonlean --split dev)
python3 -IB "$guard" verify "$bundle" "$receipt"
```

Keep the receipt in trusted operator storage outside the bundle. Verification
is read-only. A verified workspace prints `STUDENT_WORKSPACE_UNCHANGED`.
For an approved portable run, chain the commands so a failed check stops
the launch.

```sh
python3 -IB "$guard" verify "$bundle" "$receipt" && bash "$bundle/run-student.sh"
```

After a refusal, preserve the old evidence privately and prepare a fresh
bundle. An interrupted preparation can leave a partial directory without a
receipt. Previously prepared directories are never assigned new receipts.

## What the receipt covers

* Preparation checks the selected task identities and order, the closed-book
  setting, zero model budget, student projection and unfilled response
  template against the builder's trusted inputs.
* The receipt binds the names and bytes of the launcher, task profile,
  run manifest, input and output files, Dockerfile and complete workspace.
  The build context and both input and output directories require exact
  file sets. An extra response, control file, subdirectory or hidden file
  prevents launch through the chained command.
* The check rejects links at the bundle root or along inspected paths,
  non-regular files, hard-linked files and files over 32,000,000 bytes.
  It ignores the independent grader, solution and operator directories.
  The bundle must stay private even after verification.

The receipt is a comparison with a trusted original. Anyone who can
replace the receipt as well as the workspace could defeat that comparison.
Use an operator-controlled, quiescent filesystem throughout preparation,
verification and launch. The guard cannot prevent a later write. It does
not inspect images or certify container isolation, prior exposure, answer
quality or model performance. Neither Python command launches Docker,
Lean or a model.

## Tests

```sh
python3 -B -m unittest discover -s benchmarks/quantumcomputingbench/scripts/student_guard -v
```

The tests build temporary bundles with one fictional prompt. They check
stale receipts, residue, changes to both copies of a template, altered
budgets and build inputs, links, fixed diagnostics and preservation of
operator files.
