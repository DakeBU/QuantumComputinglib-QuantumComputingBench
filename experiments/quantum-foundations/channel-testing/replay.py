"""Check the sealed statements and recompile the one-use discrimination experiment."""
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = HERE.parent
UPSTREAM = (
    "measurement-instrument/MixedInstrument", "measurement-instrument/ExtendedInstrument",
    "purification/MarginalBase", "purification/Marginal", "purification/Purification",
    "channels/ChannelLayout", "channels/ChannelFactor", "channels/ChannelUnits",
    "channels/ChannelKraus", "channels/ChannelLift", "trace-distance/TestLayout",
    "trace-distance/SpectralParts", "trace-distance/TestBounds", "trace-distance/Decision",
    "trace-distance/Contraction", "testing-equality/Separation", "testing-equality/NoLoss",
)
MODULES = ("TestChannelLayout", "OutputFactors", "ReferenceBudget", "QubitSeparation", "ChannelTestGraph")
SOURCES = (*(BASE / (name + ".lean") for name in UPSTREAM),
           *(HERE / (name + ".lean") for name in MODULES))
INPUTS = (
    ROOT / "lean-toolchain", ROOT / "lake-manifest.json", ROOT / "docs/quantum-domain-roadmap.md",
    BASE / "testing-equality/binding.json", BASE / "testing-equality/CONTRACT.md",
    BASE / "purification/CONTRACT.md", BASE / "channels/CONTRACT.md",
    HERE / "CONTRACT.md", HERE / "INTERFACES.md", HERE / "EXAMPLE.md",
    HERE / "decoded.md", HERE / "comparison.md", HERE / "example-check.md",
    HERE / "topology.md", HERE / "README.md", HERE / "replay.py", *SOURCES,
)


def bindings():
    return {p.relative_to(ROOT).as_posix(): sha256(p.read_bytes()).hexdigest() for p in INPUTS}


def check_signatures():
    for packet, header, body in (("INTERFACES", "TestChannelLayout", "ReferenceBudget"),
                                 ("EXAMPLE", "QubitSeparation", "QubitSeparation")):
        text = (HERE / (packet + ".md")).read_text(encoding="utf-8")
        section = text.split("```lean\n")[1].split("\n```")[0].removesuffix("\n\nend ChannelTesting")
        layout, *statements = section.split("\n\ntheorem ")
        if layout + "\n\n" not in (HERE / (header + ".lean")).read_text(encoding="utf-8"):
            raise ValueError("changed definitions in " + header)
        source = (HERE / (body + ".lean")).read_text(encoding="utf-8")
        if len(statements) != 3 or any("\ntheorem " + s + " := by\n" not in source for s in statements):
            raise ValueError("changed theorem statement in " + body)


def graph_digest(graph):
    return sha256(json.dumps(graph, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def validate(rows, expected):
    graph = {row["name"]: row for row in rows}
    if not graph or len(graph) != len(rows):
        raise ValueError("missing or duplicate graph records")
    for name, row in graph.items():
        if row["module"] not in MODULES[:-1] or not set(row["axioms"]) <= {
                "Classical.choice", "Quot.sound", "propext"}:
            raise ValueError("unexpected owner or axioms for " + name)
        for key in ("type", "value"):
            if not row[key] or row[key] != sorted(set(row[key])):
                raise ValueError("empty or noncanonical reference list")
    # Type mentions alone do not establish reuse.
    ns = "ChannelTesting."
    factor = "_private.OutputFactors.0." + ns
    budget = "_private.ReferenceBudget.0." + ns
    qubit = "_private.QubitSeparation.0." + ns
    edges = {
        factor + "perfect_product": ["StateTesting.perfect_iff", factor + "readout_state"],
        factor + "output_gram": ["FiniteChannel.represents_amplify"],
        ns + "factor_iff": [factor + n for n in ("perfect_product", "output_gram", "orthogonal_grams")],
        budget + "diagonal_overlap": ["QITMarginal.test_local"],
        ns + "pure_iff": [ns + "factor_iff", budget + "diagonal_overlap"],
        budget + "extract": ["FiniteChannel.psd_columns", ns + "factor_iff",
                             budget + "diagonal_overlap", "QITMarginal.traceRight_outer"],
        ns + "dimension_iff": [budget + "extract", ns + "pure_iff", "QITMarginal.purification_iff"],
        ns + "reference_bound": [ns + "dimension_iff", "FiniteChannel.kraus_iff"],
        ns + "qubit_threshold": [ns + "dimension_iff", qubit + "qubit_data", qubit + "unique_marginal"],
        ns + "qubit_separation": [ns + "qubit_threshold"],
        ns + "same_marginal": [ns + "pure_iff", ns + "factor_iff", "QITMarginal.purification_iff"],
    }
    for name, required in edges.items():
        if name not in graph or not set(required) <= set(graph[name]["value"]):
            raise ValueError("missing proof dependency for " + name)
    if graph_digest(graph) != expected:
        raise ValueError("compiled graph changed")
    return graph


def replay():
    lock = json.loads((HERE / "binding.json").read_text(encoding="utf-8"))
    if bindings() != lock["files"]:
        raise ValueError("input drift, review the changes before replay")
    check_signatures()
    toolchain = (ROOT / "lean-toolchain").read_text(encoding="utf-8").strip()
    expected = toolchain.removeprefix("leanprover/lean4:v")
    version = subprocess.check_output(["lean", "--version"], text=True, encoding="utf-8")
    if not version.startswith(f"Lean (version {expected},"):
        raise ValueError("expected the toolchain in lean-toolchain")
    paths = [os.path.abspath(p) for p in os.environ["LEAN_PATH"].split(os.pathsep) if p]
    with TemporaryDirectory(prefix="channel-testing-") as tmp:
        env = dict(os.environ, LEAN_PATH=os.pathsep.join([tmp, *paths]))
        for src in SOURCES:
            data = src.read_bytes()
            if sha256(data).hexdigest() != lock["files"][src.relative_to(ROOT).as_posix()]:
                raise ValueError("source changed while copying " + src.name)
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
        if not line.startswith("CHANNEL_TEST_GRAPH|"):
            raise ValueError("expected one graph record")
        return validate(json.loads(line.split("|", 1)[1]), lock["graph_sha256"])


if __name__ == "__main__":
    if not os.environ.get("LEAN_PATH"):
        raise SystemExit("Run with lake env after building the imports.")
    print(json.dumps(replay(), sort_keys=True, indent=2))
