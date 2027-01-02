# Two public rotation questions in one family

LA015 and LA016 remain in their original public-test split group.
These draft views use the [v7 coverage checkpoint](../COURSE_V7.md)
and the existing one-qubit rotation convention. They add no cores,
offer no proof export and leave the course unchanged.

## Choose one information condition

The **question** projection contains only the public question,
assumptions and conventions. Use it for deriving the answer. The
**formal** projections supply the conclusions to be proved.
Showing a formal target before collecting a derivation gives away
the requested result. Use separate sessions and report the tasks
separately. Both formal submission modes show the entire supplied
obligation graph. Closed book hides the list of retrieval interfaces.
The imports themselves expose related results.

From a trusted LF checkout with full source history, Python 3.11+
and the [benchmark dependencies](../../../requirements.txt), export
one projection for one item. Replace LA015 with LA016 for the other
member of the pair.

~~~sh
D=benchmarks/quantumcomputingbench/tracks/lean/rotation-phase
python3 -B "$D/rotations.py" input LA015 question
python3 -B "$D/rotations.py" input LA015 root_only
python3 -B "$D/rotations.py" input LA015 proof_dag
~~~

Keep the directory and the other outputs out of each session. These
are public, related exercises. Success on both cannot be interpreted
as two independent results on previously unseen families.

## Formal scope

* [LA015](LA015.json) asks for the exact Euclidean operator distance,
  the angle bound and equality of the distance on an arbitrary named
  wire with idle spectators. The two rotations use the same wire.
* [LA016](LA016.json) compares the actual matrices, their distance and
  their isolated conjugation maps. Its interference test uses a fixed
  target input and a measurement of the recombined control. The specified
  squared column norms describe that outcome for all angles. This tests
  one operational distinction. It does not certify a compiled controlled
  circuit or quantify over all possible interferometers.

The two roots include all their obligations. The norm is taken on the
continuous linear map of a complex Euclidean space. This avoids a
dependence on which matrix norm notation happens to be in scope.

## Verify the package

~~~sh
python3 -B "$D/rotations.py" check
python3 -B -m unittest discover -s "$D" -v
lake build && lake build Tests
lake env python3 -B "$D/rotations.py" check --lean
~~~

The [reader](rotations.py) binds item and contract identities, the
existing split and the shared source history. It checks all five
post-v7 drafts together with the public proposal inbox in memory.
The optional Lean check elaborates only the pinned propositions in
separate fresh files with trusted compiled imports. The [tests](test_rotations.py)
check all six projections and reject altered inputs and unsupported
exports. No submitted proof is run. No learner performance, admission
or deployment follows from these checks.
