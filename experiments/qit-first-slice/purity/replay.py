"""Recompile the bound QIT slice and inspect dependencies using the pinned Lean."""
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
QIT = HERE.parent
INSTRUMENT = ROOT / "experiments/quantum-foundations/measurement-instrument"
SOURCES = (
    QIT / "FirstSlice.lean", QIT / "FirstSliceTests.lean", HERE / "Purity.lean",
    ROOT / "experiments/qasc-ch9/ExactConsumer.lean", INSTRUMENT / "MixedInstrument.lean",
    INSTRUMENT / "SignalOperators.lean", INSTRUMENT / "SignalInstrument.lean",
    HERE / "PurityChecks.lean", HERE / "ProofGraph.lean",
)
INPUTS = (
    ROOT / "lean-toolchain", ROOT / "lake-manifest.json",
    ROOT / "QuantumBlockEncoding/ConcreteSemantics.lean",
    QIT / "statement-seal.md", QIT / "source-topology.md", QIT / "FORMAL_PACKET.md",
    QIT / "decoding.md", QIT / "comparison.md", HERE / "CONTRACT.md", HERE / "INTERFACES.md",
    HERE / "decoded-purity.md", HERE / "review-purity.md", *SOURCES,
)
PUBLIC = "QITFirstSlice."
LOCAL = "_private.Purity.0." + PUBLIC
SIGNAL = "QITInstrument.clean_conditioned"
AXIOMS = ["Classical.choice", "Quot.sound", "propext"]


def bindings():
    return {str(p.relative_to(ROOT)): sha256(p.read_bytes()).hexdigest() for p in INPUTS}


def validate(rows, expected_digest):
    """Check exact direct references, retaining type and value as separate relations."""
    if not isinstance(rows, list):
        raise ValueError("missing graph rows")
    graph = {r["name"]: r for r in rows}
    if len(graph) != len(rows):
        raise ValueError("duplicate observation")
    expected = {
        "FirstSlice": {PUBLIC + n for n in ("pureState_density", "pureState_projector")},
        "SignalInstrument": {SIGNAL},
        "Purity": {PUBLIC + n for n in ("extreme_iff_rank_one", "rank_one_iff_vector",
                                        "extreme_iff_vector")} |
                  {LOCAL + n for n in ("expansion", "selected_projector", "annihilate",
                                       "vector_of_extreme", "extreme_of_vector")},
    }
    if set(graph) != set.union(*expected.values()):
        raise ValueError("missing or unexpected theorem")
    for name, row in graph.items():
        if name not in expected.get(row["module"], set()) or row["axioms"] != AXIOMS:
            raise ValueError("module or axiom change for " + name)
        for part in ("type", "value"):
            if not row[part] or row[part] != sorted(set(row[part])):
                raise ValueError("invalid reference set")
    # Require every helper and both old roots to be reachable in actual proof
    # values. An occurrence in a type or in an unrelated consumer is insufficient.
    reached, pending = set(), [PUBLIC + "extreme_iff_rank_one"]
    while pending:
        name = pending.pop()
        if name not in reached:
            reached.add(name)
            pending.extend(graph.keys() & set(graph[name]["value"]))
    if reached != graph.keys() - {SIGNAL}:
        raise ValueError("proof closure changed")
    if PUBLIC + "pureState_projector" not in graph[SIGNAL]["value"]:
        raise ValueError("lost conditional measurement dependency")
    body = json.dumps(graph, sort_keys=True, separators=(",", ":")).encode()
    if sha256(body).hexdigest() != expected_digest:
        raise ValueError("compiled graph changed")
    return graph


def replay():
    lock = json.loads((HERE / "binding.json").read_text(encoding="utf-8"))
    if bindings() != lock["files"]:
        raise ValueError("input changed, review the scope before recompiling")
    paths = [os.path.abspath(p) for p in os.environ["LEAN_PATH"].split(os.pathsep) if p]
    with TemporaryDirectory(prefix="purity-") as tmp:
        env = dict(os.environ, LEAN_PATH=os.pathsep.join([tmp, *paths]))
        for src in SOURCES:
            # Compile exactly the checked bytes, outside any existing module directory.
            (Path(tmp) / src.name).write_bytes(src.read_bytes())
            result = subprocess.run(["lean", "-DwarningAsError=true", "-o", src.stem + ".olean",
                                     src.name], cwd=tmp, env=env, text=True, encoding="utf-8",
                                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            if result.returncode or "PANIC" in result.stdout:
                raise RuntimeError(f"Failure in {src.name}\n{result.stdout}")
            print("Checked", src.name, file=sys.stderr, flush=True)
        if bindings() != lock["files"]:
            raise ValueError("inputs changed during replay")
        line, = result.stdout.strip().splitlines()
        if not line.startswith("PURITY_GRAPH|"):
            raise ValueError("expected one graph record")
        return validate(json.loads(line.split("|", 1)[1]), lock["graph_sha256"])


if __name__ == "__main__":
    if not os.environ.get("LEAN_PATH"):
        raise SystemExit("Run with lake env after building the imports.")
    print(json.dumps(replay(), sort_keys=True, indent=2))
