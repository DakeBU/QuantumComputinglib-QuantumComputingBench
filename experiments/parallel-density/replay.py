"""Recompile parallel and density encoding evidence and check the observed proof dependencies."""
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = ROOT / "experiments/quantum-foundations"
MARGINAL = BASE / "purification"
MODULES = ("ParallelLayout", "ParallelIndex", "ParallelTensor", "SwapBlock",
           "Density", "Completion", "SwapChecks", "ParallelGraph")
SOURCES = (
    ROOT / "experiments/qasc-ch9/ExactConsumer.lean",
    BASE / "measurement-instrument/SignalOperators.lean",
    MARGINAL / "MarginalBase.lean", MARGINAL / "Marginal.lean",
    MARGINAL / "ReferenceIsometry.lean", MARGINAL / "Purification.lean",
    *(HERE / (name + ".lean") for name in MODULES),
)
INPUTS = (
    ROOT / "lean-toolchain", ROOT / "lake-manifest.json",
    ROOT / "QuantumBlockEncoding/ConcreteSemantics.lean",
    ROOT / "QuantumBlockEncoding/BlockEncodingClassics.lean",
    ROOT / "QuantumBlockEncoding/Robin/ComplexLCU.lean",
    ROOT / "research-wiki/block-encoding-library/cards/BE.Arithmetic.Tensor.md",
    ROOT / "research-wiki/block-encoding-library/cards/BE.Density.FromPurification.md",
    HERE / "EXTENSION.md",
    HERE / "CONTRACT.md", HERE / "INTERFACES.md", HERE / "decoded.md", HERE / "comparison.md",
    *SOURCES,
)
PUBLIC = "ParallelBlock."
AXIOMS = ["Classical.choice", "Quot.sound", "propext"]


def bindings():
    return {str(p.relative_to(ROOT)): sha256(p.read_bytes()).hexdigest() for p in INPUTS}


def check_signatures():
    text = (HERE / "INTERFACES.md").read_text(encoding="utf-8")
    packet = text.split("```lean\n")[1].split("\n```")[0]
    layout, *statements = packet.split("\n\ntheorem ")
    if layout + "\n\nend ParallelBlock\n" != (HERE / "ParallelLayout.lean").read_text(encoding="utf-8"):
        raise ValueError("different layout")
    extra = (HERE / "EXTENSION.md").read_text(encoding="utf-8").split("```lean\n")[1].split("\n```")[0]
    statements.append(extra.removeprefix("theorem "))
    modules = ("ParallelTensor", "SwapBlock", "Density", "Completion")
    for module, statement in zip(modules, statements, strict=True):
        header = "theorem " + statement.removesuffix("\n\nend ParallelBlock") + " := by\n"
        if header not in (HERE / (module + ".lean")).read_text(encoding="utf-8"):
            raise ValueError("different signature in " + module)


def validate(rows, expected_digest):
    graph = {row["name"]: row for row in rows}
    if len(rows) != len(graph) or not graph:
        raise ValueError("empty or duplicate graph rows")
    for name, row in graph.items():
        if row["module"] not in MODULES[:-1] or not set(row["axioms"]) <= set(AXIOMS):
            raise ValueError("unexpected owner or axioms for " + name)
        for part in ("type", "value"):
            if not row[part] or row[part] != sorted(set(row[part])):
                raise ValueError("empty or unsorted reference set")
    # References appearing only in the statement cannot certify reuse.
    robin = "QuantumBlockEncoding.Robin.ComplexLCU."
    marginal = "QITMarginal."
    complete = "_private.Completion.0." + PUBLIC + "column_on_fin"
    inverse = "_private.ParallelTensor.0." + PUBLIC + "wires_inverse"
    must_use = {
        PUBLIC + "parallel_unitary": ["Matrix.kronecker_mem_unitary", robin + "reindex_unitary"],
        PUBLIC + "parallel_entry": [inverse],
        PUBLIC + "parallel_scaled": [PUBLIC + "parallel_entry"],
        PUBLIC + "parallel_output": [PUBLIC + "parallel_entry", "QITInstrument.signal_action"],
        PUBLIC + "wrong_order": [PUBLIC + "parallel_entry"],
        PUBLIC + "sandwich_unitary": [robin + "equivPermutationMatrix_unitary",
                                       robin + "reindex_unitary", "Matrix.kronecker_mem_unitary"],
        PUBLIC + "sandwich_block": [robin + "equivPermutationMatrix_mul_apply"],
        PUBLIC + "density_encoding": [PUBLIC + "sandwich_unitary", PUBLIC + "sandwich_block",
                                       PUBLIC + "column_norm", marginal + "positive_traceRight",
                                       marginal + "trace_traceRight"],
        complete: [marginal + "purification_isometry"],
        PUBLIC + "realize_column": [complete, robin + "reindex_unitary"],
        PUBLIC + "realizable_iff": [PUBLIC + "density_encoding", PUBLIC + "realize_column",
                                     marginal + "purification_iff"],
        PUBLIC + "wrong_adjoint": [PUBLIC + "sandwich_block"],
        PUBLIC + "different_sectors": [PUBLIC + "sandwich_block"],
    }
    for name, deps in must_use.items():
        if not set(deps).issubset(graph[name]["value"]):
            raise ValueError("missing proof dependency in " + name)
    body = json.dumps(graph, sort_keys=True, separators=(",", ":")).encode()
    if sha256(body).hexdigest() != expected_digest:
        raise ValueError("compiled dependency graph changed")
    return graph


def replay():
    lock = json.loads((HERE / "binding.json").read_text(encoding="utf-8"))
    if bindings() != lock["files"]:
        raise ValueError("inputs changed, review before rebuilding")
    check_signatures()
    paths = [os.path.abspath(p) for p in os.environ["LEAN_PATH"].split(os.pathsep) if p]
    with TemporaryDirectory(prefix="parallel-") as tmp:
        env = dict(os.environ, LEAN_PATH=os.pathsep.join([tmp, *paths]))
        for src in SOURCES:
            data = src.read_bytes()
            if sha256(data).hexdigest() != lock["files"][str(src.relative_to(ROOT))]:
                raise ValueError("input changed before copying " + src.name)
            (Path(tmp) / src.name).write_bytes(data)
            result = subprocess.run(["lean", "-DwarningAsError=true", "-o", src.stem + ".olean",
                                     src.name], cwd=tmp, env=env, text=True, encoding="utf-8",
                                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            if result.returncode or "PANIC" in result.stdout:
                raise RuntimeError(f"Failure in {src.name}\n{result.stdout}")
            print("Checked", src.name, file=sys.stderr, flush=True)
        if bindings() != lock["files"]:
            raise ValueError("inputs changed during replay")
        line, = result.stdout.strip().splitlines()
        if not line.startswith("PARALLEL_GRAPH|"):
            raise ValueError("expected one graph record")
        return validate(json.loads(line.split("|", 1)[1]), lock["graph_sha256"])


if __name__ == "__main__":
    if not os.environ.get("LEAN_PATH"):
        raise SystemExit("Run with lake env after building the imports.")
    print(json.dumps(replay(), sort_keys=True, indent=2))
