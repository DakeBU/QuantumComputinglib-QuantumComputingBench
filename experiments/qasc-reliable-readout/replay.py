"""Check the sealed statements and recompile the median of capped readouts."""
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = HERE.parent
UPSTREAM = ("qasc-ch9/ExactConsumer",
            "qasc-block-error/CleanProbability",
            "qasc-block-error/ApproximateConsumer",
            "qasc-block-error/ConditionalGeometry",
            "qasc-block-error/JointGeometry",
            "qasc-block-error/ConditionalConsumer",
            "qasc-amplification/SignalLayoutAA",
            "qasc-amplification/ScaleAA",
            "qasc-amplification/CoherentStep",
            "qasc-amplification/RotationAA",
            "qasc-amplification/AngleBudget",
            "qasc-amplification/SignalWeight",
            "qasc-amplification/CleanAmplification",
            "qasc-random-window/WindowLayout",
            "qasc-random-window/WindowSums",
            "qasc-random-window/WindowMean",
            "qasc-random-window/WindowBound",
            "qasc-random-window/RandomWindow",
            "qasc-amplified-output/OutputLayout",
            "qasc-amplified-output/SignalRay",
            "qasc-amplified-output/OutputQuality",
            "qasc-amplified-output/TrialCost", "qasc-amplified-output/BlockTrial")
QIT = (
    "measurement-instrument/MixedInstrument", "measurement-instrument/ExtendedInstrument",
    "purification/MarginalBase", "purification/Marginal", "purification/Purification",
    "channels/ChannelLayout", "channels/ChannelFactor", "channels/ChannelUnits",
    "channels/ChannelKraus", "channels/ChannelLift",
    "trace-distance/TestLayout", "trace-distance/SpectralParts", "trace-distance/TestBounds",
    "trace-distance/Contraction", "trace-distance/GapMetric",
)
READOUT = ("ReadoutLayout", "RayState", "CubicMass", "PureGap", "MeasuredOutput")
ESTIMATOR = ("EstimatorLayout", "BernoulliCount", "FirstReport", "CappedEstimate")
MODULES = ("GroupLayout", "GroupMoment", "MedianRank", "MedianTail",
           "ReliableEstimate", "RepetitionChecks", "RepetitionGraph")
SOURCES = (*(BASE / (name + ".lean") for name in UPSTREAM),
           *(BASE / "quantum-foundations" / (name + ".lean") for name in QIT),
           *(BASE / "qasc-amplified-readout" / (name + ".lean") for name in READOUT),
           *(BASE / "qasc-capped-estimator" / (name + ".lean") for name in ESTIMATOR),
           *(HERE / (name + ".lean") for name in MODULES))
INPUTS = (
    ROOT / "lean-toolchain", ROOT / "lake-manifest.json", ROOT / "docs/quantum-domain-roadmap.md",
    BASE / "qasc-ch9/StatementSeal.md", BASE / "qasc-block-error/LeanContract.md",
    *(ROOT / "QuantumBlockEncoding" / (name + ".lean") for name in (
        "BlockEncoding", "BlockEncodingClassics", "Circuit", "CircuitSemantics",
        "ConcreteSemantics", "Core", "Resources", "StatePreparation")),
    BASE / "qasc-amplification/binding.json", BASE / "qasc-amplification/INTERFACES.md",
    BASE / "qasc-random-window/binding.json", BASE / "qasc-random-window/INTERFACES.md",
    BASE / "qasc-amplified-output/binding.json", BASE / "qasc-amplified-output/CONTRACT.md",
    BASE / "quantum-foundations/trace-distance/binding.json",
    BASE / "quantum-foundations/trace-distance/CONTRACT.md",
    BASE / "qasc-amplified-readout/binding.json", BASE / "qasc-amplified-readout/CONTRACT.md",
    BASE / "qasc-capped-estimator/binding.json", BASE / "qasc-capped-estimator/CONTRACT.md",
    HERE / "CONTRACT.md", HERE / "INTERFACES.md",
    HERE / "decoded.md", HERE / "comparison.md",
    HERE / "topology.md", HERE / "README.md", HERE / "replay.py", *SOURCES,
)


def bindings():
    return {p.relative_to(ROOT).as_posix(): sha256(p.read_bytes()).hexdigest() for p in INPUTS}


def check_signatures():
    packet = (HERE / "INTERFACES.md").read_text(encoding="utf-8")
    section = packet.split("```lean\n")[1].split("\n```")[0].removesuffix("\n\nend AmplifiedOutput")
    layout, *statements = section.split("\n\ntheorem ")
    if layout + "\n\n" not in (HERE / "GroupLayout.lean").read_text(encoding="utf-8"):
        raise ValueError("changed definitions")
    files = ("MedianRank", "GroupMoment", "MedianTail", "ReliableEstimate")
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
    ns = "AmplifiedOutput."
    moment = "_private.GroupMoment.0." + ns
    tail = "_private.MedianTail.0." + ns
    edges = {
        ns + "median_bad": ["List.mergeSort_perm", "List.sortedLE_mergeSort",
                            "List.take_sublist", "List.drop_sublist", "List.Sublist.countP_le",
                            "_private.MedianRank.0." + ns + "outlier_side"],
        ns + "exponential_count": ["List.countP_cons", ns + "grouped.eq_2",
                                    moment + "affine", moment + "scale"],
        ns + "median_tail": [ns + "exponential_count", ns + "median_bad", tail + "count_order",
                             tail + "group_order", "pow_le_pow_left₀", "pow_le_pow_right₀"],
        ns + "reliable_estimator": [ns + "capped_estimator", ns + "median_tail"],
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
    with TemporaryDirectory(prefix="reliable-readout-") as tmp:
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
        if not line.startswith("REPETITION_GRAPH|"):
            raise ValueError("expected one graph record")
        return validate(json.loads(line.split("|", 1)[1]), lock["graph_sha256"])


if __name__ == "__main__":
    if not os.environ.get("LEAN_PATH"):
        raise SystemExit("Run with lake env after building the imports.")
    print(json.dumps(replay(), sort_keys=True, indent=2))
