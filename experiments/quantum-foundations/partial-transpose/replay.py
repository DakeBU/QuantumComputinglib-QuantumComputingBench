"""Check the sealed statements and recompile the partial transpose criterion."""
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
    "character-mixing/CharacterTest", "two-copy-twirl/DoubleLayout",
    "two-copy-twirl/AverageDimension", "two-copy-twirl/PairAction",
    "two-copy-twirl/SwapPair", "two-copy-twirl/MomentTest",
    "werner-average/WernerLayout", "werner-average/ExchangeTrace",
    "werner-average/WernerBasis", "werner-average/WernerTest",
    "werner-states/SwapExpectation", "werner-states/WernerPositive",
    "werner-states/InvariantStates", "trace-distance/TestLayout",
    "trace-distance/SpectralParts", "trace-distance/TestBounds",
    "werner-separability/MixtureLayout",
)
MODULES = ("TransposeLayout", "TransposePositive", "TransposePairing", "TwinGram",
           "PptWitness", "WernerTranspose", "PptGraph")
SOURCES = (*(BASE / (name + ".lean") for name in UPSTREAM),
           *(HERE / (name + ".lean") for name in MODULES))
INPUTS = (
    ROOT / "lean-toolchain", ROOT / "lake-manifest.json", ROOT / "docs/quantum-domain-roadmap.md",
    BASE / "purification/CONTRACT.md", BASE / "channels/CONTRACT.md",
    BASE / "channels/binding.json", BASE / "finite-twirl/CONTRACT.md",
    BASE / "finite-twirl/binding.json", BASE / "character-mixing/CONTRACT.md",
    BASE / "character-mixing/binding.json", BASE / "two-copy-twirl/CONTRACT.md",
    BASE / "two-copy-twirl/binding.json", BASE / "werner-average/CONTRACT.md",
    BASE / "werner-average/binding.json",
    BASE / "werner-states/binding.json", BASE / "werner-states/CONTRACT.md",
    BASE / "trace-distance/binding.json", BASE / "trace-distance/CONTRACT.md",
    BASE / "werner-separability/binding.json", BASE / "werner-separability/CONTRACT.md",
    HERE / "ppt_example.py", HERE / "CONTRACT.md", HERE / "INTERFACES.md",
    HERE / "decoded.md", HERE / "comparison.md",
    HERE / "topology.md", HERE / "README.md", HERE / "replay.py", *SOURCES,
)


def bindings():
    return {p.relative_to(ROOT).as_posix(): sha256(p.read_bytes()).hexdigest() for p in INPUTS}


def check_signatures():
    packet = (HERE / "INTERFACES.md").read_text(encoding="utf-8")
    section = packet.split("```lean\n")[1].split("\n```")[0].removesuffix("\n\nend FiniteTwirl")
    layout, *statements = section.split("\n\ntheorem ")
    if layout + "\n\n" not in (HERE / "TransposeLayout.lean").read_text(encoding="utf-8"):
        raise ValueError("changed definitions")
    files = ("TransposePositive", "TransposePositive", "TransposePairing", "TransposePairing",
             "PptWitness", "PptWitness", "WernerTranspose")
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
    edges = {
        ns + "transpose_product": [ns + "jointInput", ns + "rightTranspose", "Matrix.transpose"],
        ns + "product_mixture_ppt": [ns + "transpose_product", "Matrix.PosSemidef.kronecker",
                                     "Matrix.PosSemidef.transpose", "Matrix.posSemidef_sum"],
        ns + "transpose_exchange": [ns + "exchange", ns + "twinMatrix", ns + "rightTranspose"],
        ns + "twinMatrix": [ns + "twinKet", "Matrix.vecMulVec"],
        ns + "transpose_pairing": ["Fintype.sum_equiv", "Fintype.sum_prod_type"],
        ns + "ppt_swap_test": [ns + "right_involutive", ns + "transpose_pairing",
                               ns + "transpose_exchange", "Matrix.trace_vecMulVec"],
        ns + "ppt_swap_nonneg": [ns + "ppt_swap_test", "Matrix.PosSemidef.dotProduct_mulVec_nonneg"],
        ns + "negative_swap": [ns + "ppt_swap_nonneg", ns + "product_mixture_ppt"],
        ns + "twin_square": ["Matrix.vecMulVec_mul_vecMulVec", "Equiv.sum_comp"],
        ns + "twin_complement": [ns + "twin_square", "Matrix.posSemidef_conjTranspose_mul_self"],
        ns + "werner_ppt_iff": [ns + "ppt_swap_nonneg", ns + "werner_readout",
                                 ns + "twin_complement", ns + "right_one", ns + "transpose_exchange"],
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
    with TemporaryDirectory(prefix="partial-transpose-") as tmp:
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
        if not line.startswith("PPT_GRAPH|"):
            raise ValueError("expected one graph record")
        return validate(json.loads(line.split("|", 1)[1]), lock["graph_sha256"])


if __name__ == "__main__":
    if not os.environ.get("LEAN_PATH"):
        raise SystemExit("Run with lake env after building the imports.")
    print(json.dumps(replay(), sort_keys=True, indent=2))
