"""Recompile finite block product evidence and check the observed proof dependencies."""
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
QASC = ROOT / "experiments/qasc-block-error"
INSTRUMENT = ROOT / "experiments/quantum-foundations/measurement-instrument"
MODULES = ("SignalLayout", "NormTransport", "DistinctSignals", "DistinctError",
           "Leakage", "SharedError", "SharedChain", "ProductAction", "ProductWitness",
           "ProductChecks", "ProductGraph")
SOURCES = (
    ROOT / "experiments/qasc-ch9/ExactConsumer.lean", INSTRUMENT / "SignalOperators.lean",
    QASC / "CleanProbability.lean", QASC / "ApproximateConsumer.lean",
    *(HERE / (name + ".lean") for name in MODULES),
)
INPUTS = (
    ROOT / "lean-toolchain", ROOT / "lake-manifest.json",
    ROOT / "QuantumBlockEncoding/ConcreteSemantics.lean",
    ROOT / "QuantumBlockEncoding/BlockEncodingClassics.lean",
    ROOT / "QuantumBlockEncoding/Robin/ComplexLCU.lean",
    ROOT / "research-wiki/block-encoding-library/cards/BE.Arithmetic.Product.md",
    HERE / "CONTRACT.md", HERE / "INTERFACES.md", HERE / "decoded.md", HERE / "comparison.md",
    *SOURCES,
)
PUBLIC = "SignalProduct."
AXIOMS = ["Classical.choice", "Quot.sound", "propext"]


def bindings():
    return {str(p.relative_to(ROOT)): sha256(p.read_bytes()).hexdigest() for p in INPUTS}


def check_signatures():
    text = (HERE / "INTERFACES.md").read_text(encoding="utf-8")
    packet = text.split("```lean\n")[1].split("\n```")[0]
    layout, *statements = packet.split("\n\ntheorem ")
    if layout + "\n\nend SignalProduct\n" != (HERE / "SignalLayout.lean").read_text(encoding="utf-8"):
        raise ValueError("different layout")
    modules = ("DistinctSignals", "DistinctSignals", "DistinctError", "SharedError")
    for module, statement in zip(modules, statements, strict=True):
        header = "theorem " + statement.removesuffix("\n\nend SignalProduct") + " := by\n"
        if header not in (HERE / (module + ".lean")).read_text(encoding="utf-8"):
            raise ValueError("different signature in " + module)


def validate(rows, expected_digest):
    graph = {row["name"]: row for row in rows}
    if len(rows) != len(graph) or not graph:
        raise ValueError("empty or duplicate graph rows")
    for name, row in graph.items():
        if row["module"] not in MODULES[:-2] or row["axioms"] != AXIOMS:
            raise ValueError("unexpected owner or axioms for " + name)
        for part in ("type", "value"):
            if not row[part] or row[part] != sorted(set(row[part])):
                raise ValueError("empty or unsorted reference set")
    # References appearing only in the statement cannot certify reuse.
    qasc = "QuantumBlockEncoding.QASCChapter9."
    robin = "QuantumBlockEncoding.Robin.ComplexLCU."
    spectator = "_private.DistinctSignals.0." + PUBLIC + "spectator_unitary"
    must_use = {
        PUBLIC + "separate_unitary": [spectator],
        spectator: [robin + "reindex_unitary", robin + "blockDiagonal_unitary"],
        PUBLIC + "separate_block": [PUBLIC + "liftLeft", PUBLIC + "liftRight"],
        PUBLIC + "selected_contraction": [qasc + "cleanBlock_contraction"],
        PUBLIC + "scaled_block": [PUBLIC + "separate_block"],
        PUBLIC + "separate_error": [qasc + "target_norm_le", PUBLIC + "scaled_block"],
        PUBLIC + "separate_linear": [PUBLIC + "two_estimates", PUBLIC + "scaled_block"],
        PUBLIC + "sharp_product": [PUBLIC + "separate_block"],
        PUBLIC + "separate_output": [PUBLIC + "separate_block", "QITInstrument.signal_action"],
        PUBLIC + "separate_output_error": [PUBLIC + "separate_error", qasc + "cleanOutput_error"],
        PUBLIC + "coherent_return": [PUBLIC + "shared_iff"],
        PUBLIC + "shared_iff": [PUBLIC + "leakage_gram"],
        PUBLIC + "leakage_bound": [PUBLIC + "leakage_gram", PUBLIC + "two_estimates"],
        PUBLIC + "shared_error": [PUBLIC + "leakage_bound", PUBLIC + "leakage_gram"],
        PUBLIC + "shared_chain": [PUBLIC + "shared_error"],
        PUBLIC + "shared_uniform": [PUBLIC + "shared_chain"],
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
    with TemporaryDirectory(prefix="product-") as tmp:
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
        if not line.startswith("PRODUCT_GRAPH|"):
            raise ValueError("expected one graph record")
        return validate(json.loads(line.split("|", 1)[1]), lock["graph_sha256"])


if __name__ == "__main__":
    if not os.environ.get("LEAN_PATH"):
        raise SystemExit("Run with lake env after building the imports.")
    print(json.dumps(replay(), sort_keys=True, indent=2))
