"""Check the sealed statements and recompile the sharp dimension example."""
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
    "channel-testing/TestChannelLayout", "channels/ChannelReference",
    "one-use/OneUseLayout", "one-use/ProbeEnsemble", "one-use/PureMaximum",
    "one-use/OptimalProbe",
    "channel-testing/OutputFactors", "channel-testing/ReferenceBudget",
)
MODULES = ("DisturbanceLayout", "DisturbanceChannel", "ErrorKernel", "CertainOutcome", "SharpReference", "SharpGraph")
SOURCES = (*(BASE / (name + ".lean") for name in UPSTREAM),
           *(HERE / (name + ".lean") for name in MODULES))
INPUTS = (
    ROOT / "lean-toolchain", ROOT / "lake-manifest.json", ROOT / "docs/quantum-domain-roadmap.md",
    BASE / "testing-equality/binding.json", BASE / "testing-equality/CONTRACT.md",
    BASE / "purification/CONTRACT.md", BASE / "channels/CONTRACT.md",
    BASE / "channel-testing/binding.json", BASE / "channel-testing/CONTRACT.md",
    BASE / "channels/binding.json", BASE / "one-use/binding.json", BASE / "one-use/CONTRACT.md",
    HERE / "CONTRACT.md", HERE / "INTERFACES.md",
    HERE / "decoded.md", HERE / "comparison.md",
    HERE / "topology.md", HERE / "README.md", HERE / "replay.py", *SOURCES,
)


def bindings():
    return {p.relative_to(ROOT).as_posix(): sha256(p.read_bytes()).hexdigest() for p in INPUTS}


def check_signatures():
    packet = (HERE / "INTERFACES.md").read_text(encoding="utf-8")
    section = packet.split("```lean\n")[1].split("\n```")[0].removesuffix("\n\nend ChannelTesting")
    layout, *statements = section.split("\n\ntheorem ")
    if layout + "\n\n" not in (HERE / "DisturbanceLayout.lean").read_text(encoding="utf-8"):
        raise ValueError("changed definitions")
    files = ("DisturbanceChannel", "SharpReference", "SharpReference", "CertainOutcome", "SharpReference")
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
    ns = "ChannelTesting."
    normal = "_private.DisturbanceChannel.0." + ns
    kernel = "_private.ErrorKernel.0." + ns
    certain = "_private.CertainOutcome.0." + ns
    example = "_private.SharpReference.0." + ns
    edges = {
        normal + "total_effect": [normal + "pair_effect"],
        ns + "disturbance_channel": [normal + "total_effect", normal + "scale_normalizes",
                                      "FiniteChannel.represents_cp", "FiniteChannel.tp_effect"],
        ns + "scale_nonzero": [normal + "scale_normalizes"],
        ns + "error_kernel": [kernel + "unscaled", ns + "displacement"],
        ns + "disturbance_marginal": [ns + "error_kernel", ns + "scale_nonzero"],
        ns + "disturbance_threshold": [example + "id_family", ns + "dimension_iff",
                                        ns + "disturbance_channel", ns + "disturbance_marginal"],
        ns + "score_le_one": [ns + "output_state", "StateTesting.gain_le",
                              "StateTesting.gain_nonneg"],
        certain + "certainty": [ns + "output_state", "StateTesting.perfect_iff"],
        ns + "perfect_value": [certain + "certainty", ns + "score_le_one", ns + "one_use_optimum"],
        ns + "sharp_reference": [ns + "one_use_optimum", ns + "disturbance_threshold",
                                 ns + "disturbance_channel", ns + "perfect_value", ns + "score_le_one"],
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
    with TemporaryDirectory(prefix="reference-sharp-") as tmp:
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
        if not line.startswith("SHARP_GRAPH|"):
            raise ValueError("expected one graph record")
        return validate(json.loads(line.split("|", 1)[1]), lock["graph_sha256"])


if __name__ == "__main__":
    if not os.environ.get("LEAN_PATH"):
        raise SystemExit("Run with lake env after building the imports.")
    print(json.dumps(replay(), sort_keys=True, indent=2))
