"""Recompile finite purification evidence and check the observed proof dependencies."""
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
QIT = ROOT / "experiments/qit-first-slice"
INSTRUMENT = HERE.parent / "measurement-instrument"
MODULES = ("MarginalBase", "Marginal", "Purification", "ReferenceIsometry",
           "InstrumentMarginal", "ReferenceBoundary", "MarginalChecks", "MarginalGraph")
SOURCES = (
    QIT / "FirstSlice.lean", QIT / "purity/Purity.lean",
    INSTRUMENT / "MixedInstrument.lean", INSTRUMENT / "ExtendedInstrument.lean",
    *(HERE / (name + ".lean") for name in MODULES),
)
INPUTS = (
    ROOT / "lean-toolchain", ROOT / "lake-manifest.json",
    ROOT / "QuantumBlockEncoding/ConcreteSemantics.lean",
    QIT / "statement-seal.md", QIT / "source-topology.md",
    HERE / "CONTRACT.md", HERE / "INTERFACES.md", HERE / "decoding.md", HERE / "comparison.md",
    *SOURCES,
)
PUBLIC = "QITMarginal."
AXIOMS = ["Classical.choice", "Quot.sound", "propext"]


def bindings():
    return {str(p.relative_to(ROOT)): sha256(p.read_bytes()).hexdigest() for p in INPUTS}


def check_signatures():
    text = (HERE / "INTERFACES.md").read_text(encoding="utf-8")
    packet = text.split("```lean\n")[1].split("\n```")[0].split("\n\n")
    definition, *theorems = packet[2:-1]
    if definition not in (HERE / "MarginalBase.lean").read_text(encoding="utf-8"):
        raise ValueError("different marginal definition")
    for src, theorem in zip(("Marginal", "Purification", "ReferenceIsometry"), theorems, strict=True):
        if theorem + " := by\n" not in (HERE / (src + ".lean")).read_text(encoding="utf-8"):
            raise ValueError("different signature in " + src)


def validate(rows, expected_digest):
    graph = {row["name"]: row for row in rows}
    if len(rows) != len(graph) or not graph:
        raise ValueError("empty or duplicate graph rows")
    for name, row in graph.items():
        if row["module"] not in MODULES[:6] or row["axioms"] != AXIOMS:
            raise ValueError("unexpected owner or axioms for " + name)
        for part in ("type", "value"):
            if not row[part] or row[part] != sorted(set(row[part])):
                raise ValueError("empty or unsorted reference set")
    # References appearing only in the statement cannot certify reuse.
    must_use = {
        "extreme_iff_trivial_reference": ["QITFirstSlice.extreme_iff_rank_one",
                                         PUBLIC + "purification_iff"],
        "purification_iff": [PUBLIC + "traceRight_outer", PUBLIC + "trace_traceRight",
                             "_private.Purification.0.QITMarginal.factor"],
        "equal_marginal_iff": [PUBLIC + "purification_isometry"],
        "purification_isometry": ["_private.ReferenceIsometry.0.QITMarginal.isometry_of_equal_gram"],
        "positive_traceRight": [PUBLIC + "traceRight"],
        "weight_marginal": [PUBLIC + "branch_marginal", PUBLIC + "trace_traceRight"],
        "branch_marginal": ["_private.InstrumentMarginal.0.QITMarginal.sandwich"],
        "characterize": [PUBLIC + "test_local"],
        "no_signalling": ["QITInstrument.extended_complete", "QITInstrument.discard_trace"],
    }
    for name, deps in must_use.items():
        if not set(deps).issubset(graph[PUBLIC + name]["value"]):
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
    with TemporaryDirectory(prefix="marginal-") as tmp:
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
        if not line.startswith("MARGINAL_GRAPH|"):
            raise ValueError("expected one graph record")
        return validate(json.loads(line.split("|", 1)[1]), lock["graph_sha256"])


if __name__ == "__main__":
    if not os.environ.get("LEAN_PATH"):
        raise SystemExit("Run with lake env after building the imports.")
    print(json.dumps(replay(), sort_keys=True, indent=2))
