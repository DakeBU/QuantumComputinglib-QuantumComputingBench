"""Recompile finite channel evidence and check the observed proof dependencies."""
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
MODULES = ("ChannelLayout", "ChannelFactor", "ChannelUnits", "ChannelKraus",
           "ChannelLift", "ChannelEquivalences", "ChannelReference", "ChannelChecks", "ChannelGraph")
SOURCES = (
    BASE / "measurement-instrument/MixedInstrument.lean",
    BASE / "measurement-instrument/ExtendedInstrument.lean",
    MARGINAL / "MarginalBase.lean", MARGINAL / "Marginal.lean", MARGINAL / "Purification.lean",
    *(HERE / (name + ".lean") for name in MODULES),
)
INPUTS = (
    ROOT / "lean-toolchain", ROOT / "lake-manifest.json",
    ROOT / "docs/quantum-domain-roadmap.md",
    MARGINAL / "CONTRACT.md", BASE / "measurement-instrument/LeanInstrument.md",
    HERE / "CONTRACT.md", HERE / "INTERFACES.md", HERE / "decoded.md", HERE / "comparison.md",
    *SOURCES,
)
PUBLIC = "FiniteChannel."
AXIOMS = ["Classical.choice", "Quot.sound", "propext"]


def bindings():
    return {str(p.relative_to(ROOT)): sha256(p.read_bytes()).hexdigest() for p in INPUTS}


def check_signatures():
    text = (HERE / "INTERFACES.md").read_text(encoding="utf-8")
    packet = text.split("```lean\n")[1].split("\n```")[0]
    layout, *statements = packet.split("\n\ntheorem ")
    if layout + "\n\nend FiniteChannel\n" != (HERE / "ChannelLayout.lean").read_text(encoding="utf-8"):
        raise ValueError("different layout")
    modules = ("ChannelKraus", "ChannelKraus", "ChannelUnits", "ChannelLift")
    for module, statement in zip(modules, statements, strict=True):
        header = "theorem " + statement.removesuffix("\n\nend FiniteChannel") + " := by\n"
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
    marginal = "QITMarginal."
    instrument = "QITInstrument."
    must_use = {
        PUBLIC + "psd_columns": [marginal + "purification_iff", marginal + "traceRight_outer"],
        PUBLIC + "represents_iff": [PUBLIC + "units", "_private.ChannelKraus.0." + PUBLIC + "unit_action"],
        PUBLIC + "represents_amplify": [instrument + "extended", instrument + "branch"],
        PUBLIC + "represents_cp": [instrument + "branch_positive", PUBLIC + "represents_amplify"],
        PUBLIC + "of_choi": [PUBLIC + "psd_columns", PUBLIC + "represents_iff"],
        PUBLIC + "cp_choi": [PUBLIC + "omega_test"],
        PUBLIC + "cp_iff": [PUBLIC + "cp_choi", PUBLIC + "of_choi", PUBLIC + "represents_cp"],
        PUBLIC + "input_test": [PUBLIC + "cp_iff", PUBLIC + "omega_test"],
        PUBLIC + "kraus_iff": [PUBLIC + "represents_iff", PUBLIC + "of_choi", PUBLIC + "represents_cp"],
        PUBLIC + "tp_iff": [PUBLIC + "units"],
        PUBLIC + "tp_effect": [PUBLIC + "tp_iff", PUBLIC + "marginal_gram", PUBLIC + "stack_gram"],
        PUBLIC + "tp_lift": [PUBLIC + "tp_effect", PUBLIC + "stack_action"],
        PUBLIC + "tp_reference": [PUBLIC + "amplify", marginal + "traceRight"],
        PUBLIC + "dilation_iff": [PUBLIC + "stack_action", PUBLIC + "kraus_iff"],
        PUBLIC + "cp_forms": [PUBLIC + "dilation_iff", PUBLIC + "kraus_iff"],
        PUBLIC + "normalized_kraus_iff": [PUBLIC + "kraus_iff", PUBLIC + "tp_effect"],
        PUBLIC + "channel_iff": [PUBLIC + "stack_action", PUBLIC + "normalized_kraus_iff"],
        PUBLIC + "channel_forms": [PUBLIC + "channel_iff", PUBLIC + "normalized_kraus_iff"],
        PUBLIC + "transpose_obstruction": [PUBLIC + "cp_iff"],
        PUBLIC + "environment_threshold": [PUBLIC + "mixed_rank", PUBLIC + "channel_iff"],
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
    with TemporaryDirectory(prefix="channel-") as tmp:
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
        if not line.startswith("CHANNEL_GRAPH|"):
            raise ValueError("expected one graph record")
        return validate(json.loads(line.split("|", 1)[1]), lock["graph_sha256"])


if __name__ == "__main__":
    if not os.environ.get("LEAN_PATH"):
        raise SystemExit("Run with lake env after building the imports.")
    print(json.dumps(replay(), sort_keys=True, indent=2))
