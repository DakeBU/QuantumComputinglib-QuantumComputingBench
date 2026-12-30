"""Recompile the equality criteria and counterexample and check the observed proof dependencies."""
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = ROOT / "experiments/quantum-foundations"
MARGINAL = BASE / "purification"
CHANNEL = BASE / "channels"
UPSTREAM = ("ChannelLayout", "ChannelFactor", "ChannelUnits", "ChannelKraus", "ChannelLift")
TESTING = BASE / "trace-distance"
FOUNDATION = ("TestLayout", "SpectralParts", "TestBounds", "Decision", "Contraction")
MODULES = ("Separation", "NoLoss", "NoRecovery", "EqualityGraph")
SOURCES = (
    BASE / "measurement-instrument/MixedInstrument.lean",
    BASE / "measurement-instrument/ExtendedInstrument.lean",
    MARGINAL / "MarginalBase.lean", MARGINAL / "Marginal.lean", MARGINAL / "Purification.lean",
    *(CHANNEL / (name + ".lean") for name in UPSTREAM),
    *(TESTING / (name + ".lean") for name in FOUNDATION),
    *(HERE / (name + ".lean") for name in MODULES),
)
INPUTS = (
    ROOT / "lean-toolchain", ROOT / "lake-manifest.json",
    ROOT / "docs/quantum-domain-roadmap.md",
    MARGINAL / "CONTRACT.md", BASE / "measurement-instrument/LeanInstrument.md",
    CHANNEL / "CONTRACT.md", CHANNEL / "binding.json",
    TESTING / "CONTRACT.md", TESTING / "binding.json", HERE / "topology.md",
    HERE / "EXAMPLE.md", HERE / "CONTRACT.md", HERE / "INTERFACES.md", HERE / "decoded.md", HERE / "comparison.md",
    *SOURCES,
)
PUBLIC = "StateTesting."
AXIOMS = ["Classical.choice", "Quot.sound", "propext"]


def bindings():
    return {str(p.relative_to(ROOT)): sha256(p.read_bytes()).hexdigest() for p in INPUTS}


def check_signatures():
    text = (HERE / "INTERFACES.md").read_text(encoding="utf-8")
    packet = text.split("```lean\n")[1].split("\n```")[0]
    layout, *statements = packet.split("\n\ntheorem ")
    if not (TESTING / "TestLayout.lean").read_text(encoding="utf-8").endswith(
            layout + "\n\nend StateTesting\n"):
        raise ValueError("different testing definitions")
    example = (HERE / "EXAMPLE.md").read_text(encoding="utf-8").split("```lean\n")[1].split("\n```")[0]
    statements.append(example.removeprefix("theorem "))
    modules = ("Separation",) * 3 + ("NoLoss",) * 3 + ("NoRecovery",)
    for module, statement in zip(modules, statements, strict=True):
        header = "theorem " + statement.removesuffix("\n\nend StateTesting") + " := by\n"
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
    must_use = {
        PUBLIC + "gain_zero_iff": ["FiniteChannel.psd_columns",
                                    "Matrix.trace_conjTranspose_mul_self_eq_zero_iff"],
        PUBLIC + "saturate_iff": [PUBLIC + "gain_zero_iff", PUBLIC + "gain_nonneg"],
        PUBLIC + "mass_add_iff": [PUBLIC + "saturate_iff", PUBLIC + "separated_product",
                                  PUBLIC + "variational", "CFC.sqrt_unique"],
        PUBLIC + "perfect_iff": [PUBLIC + "binary_optimum", PUBLIC + "difference_le", PUBLIC + "mass_add_iff"],
        PUBLIC + "positive_equality": [PUBLIC + "mass_add_iff"],
        PUBLIC + "channel_equality": [PUBLIC + "positive_equality", PUBLIC + "channel_positive",
                                      PUBLIC + "jordan", PUBLIC + "separated_product"],
        PUBLIC + "dephase_channel": ["FiniteChannel.cp_iff"],
        PUBLIC + "preserved_without_recovery": [PUBLIC + "dephase_channel", PUBLIC + "mass_add_iff",
                                                "_private.NoRecovery.0.StateTesting.no_return"],
        "_private.NoRecovery.0.StateTesting.no_return": ["Matrix.PosSemidef.det_nonneg"],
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
    with TemporaryDirectory(prefix="equality-") as tmp:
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
        if not line.startswith("EQUALITY_GRAPH|"):
            raise ValueError("expected one graph record")
        return validate(json.loads(line.split("|", 1)[1]), lock["graph_sha256"])


if __name__ == "__main__":
    if not os.environ.get("LEAN_PATH"):
        raise SystemExit("Run with lake env after building the imports.")
    print(json.dumps(replay(), sort_keys=True, indent=2))
