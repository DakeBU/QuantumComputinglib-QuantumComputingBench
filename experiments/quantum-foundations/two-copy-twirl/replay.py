"""Check the sealed statements and recompile the two-copy criterion."""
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
    "channels/ChannelKraus", "channels/ChannelLift",
    "finite-twirl/TwirlLayout", "finite-twirl/AverageChannel",
    "finite-twirl/OrbitSpan", "character-mixing/CharacterLayout",
    "character-mixing/CharacterPurity", "character-mixing/ChoiCenter",
    "character-mixing/CharacterTest",
)
MODULES = ("DoubleLayout", "AverageDimension", "PairAction", "SwapPair", "MomentTest",
           "MomentGraph")
SOURCES = (*(BASE / (name + ".lean") for name in UPSTREAM),
           *(HERE / (name + ".lean") for name in MODULES))
INPUTS = (
    ROOT / "lean-toolchain", ROOT / "lake-manifest.json", ROOT / "docs/quantum-domain-roadmap.md",
    BASE / "purification/CONTRACT.md", BASE / "channels/CONTRACT.md",
    BASE / "channels/binding.json", BASE / "finite-twirl/CONTRACT.md",
    BASE / "finite-twirl/binding.json", BASE / "character-mixing/CONTRACT.md",
    BASE / "character-mixing/binding.json",
    HERE / "CONTRACT.md", HERE / "INTERFACES.md",
    HERE / "decoded.md", HERE / "comparison.md",
    HERE / "topology.md", HERE / "README.md", HERE / "replay.py", *SOURCES,
)


def bindings():
    return {p.relative_to(ROOT).as_posix(): sha256(p.read_bytes()).hexdigest() for p in INPUTS}


def check_signatures():
    packet = (HERE / "INTERFACES.md").read_text(encoding="utf-8")
    section = packet.split("```lean\n")[1].split("\n```")[0].removesuffix("\n\nend FiniteTwirl")
    layout, *statements = section.split("\n\ntheorem ")
    if layout + "\n\n" not in (HERE / "DoubleLayout.lean").read_text(encoding="utf-8"):
        raise ValueError("changed definitions")
    files = ("AverageDimension", "AverageDimension", "PairAction", "SwapPair", "SwapPair",
             "MomentTest")
    if len(statements) != len(files):
        raise ValueError("unexpected packet length")
    for statement, stem in zip(statements, files):
        source = (HERE / (stem + ".lean")).read_text(encoding="utf-8")
        if "\ntheorem " + statement + " := by\n" not in source:
            raise ValueError("changed theorem statement in " + stem)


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
    ns = "FiniteTwirl."
    dim = "_private.AverageDimension.0." + ns
    edges = {
        dim + "coordinate": ["FiniteChannel.units"],
        dim + "trace_average": ["LinearMap.trace_eq_matrix_trace",
                                dim + "diagonal_mass", dim + "coordinate"],
        ns + "dimension_average": [dim + "trace_average", "LinearMap.IsProj.trace",
                                    ns + "average_projection"],
        ns + "gap_or_uniform": [ns + "dimension_average", ns + "character_criterion",
                                 ns + "orbit_criterion"],
        ns + "pair_representation": ["Matrix.conjTranspose_kronecker", "Matrix.mul_kronecker_mul",
                                     "_private.PairAction.0." + ns + "tensor_trace"],
        ns + "exchange_commutes": ["Finset.sum_ite_eq", ns + "exchange"],
        ns + "pair_dimension": ["linearIndependent_fin2", "finrank_span_eq_card"],
        ns + "fourth_moment_test": [ns + "dimension_average", ns + "pair_representation",
                                    ns + "pair_dimension", ns + "exchange_commutes",
                                    "_private.MomentTest.0." + ns + "fixed_range",
                                    "Submodule.eq_of_le_of_finrank_eq", "Submodule.finrank_mono"],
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
    with TemporaryDirectory(prefix="two-copy-twirl-") as tmp:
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
        if not line.startswith("MOMENT_GRAPH|"):
            raise ValueError("expected one graph record")
        return validate(json.loads(line.split("|", 1)[1]), lock["graph_sha256"])


if __name__ == "__main__":
    if not os.environ.get("LEAN_PATH"):
        raise SystemExit("Run with lake env after building the imports.")
    print(json.dumps(replay(), sort_keys=True, indent=2))
