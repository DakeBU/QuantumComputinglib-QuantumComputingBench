"""Replay two fixed public reference modules. Accept no external proofs."""
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path.insert(0, str(HERE.parents[2] / "src"))
sys.path.insert(0, str(ROOT))
from qcb_core import digest
from qcb_lean import APPROVED_AXIOMS
from website.scripts.proof_inputs import proof_input_digest

SOURCES = "992681930b83fb8720373887b0a24f520b3c1ce73d192bd6a03a8cd1dbd89b89"
PIN = {
    "train/derivation.md": "fd73ff381911ea6711f41affd9c46ae8362182e5a8d8d25a59df8bae88d2cdd1",
    "dev/derivation.md": "923d698be9be6be460094aabc577e0b4ce8a3f99893a01c3e82220cef926f541",
    "CONTRACT.md": "8ffe4e9bdb2763738dfe944cb34eff3bb10915120cd94c02ac6cd48a1d4be036",
    "decoded.md": "1214b14cd1361d2cfe804a9869bef8d559d4ff71f060807be4f2620b5cf9b0be",
    "comparison.md": "6bda27064286ea2b171f34c04a90ab9d8100f0ff6a6d8ce868ef035bfd44cbe0",
    "train/obligations.json": "513bc8ba653bcb8f1bad146d0992c9a28bf402dee2de05bad4f2dd3037a0cf9f",
    "dev/obligations.json": "d40ab882db6d576f3e9b151213a404dcee90ab6401f8c7bf03e9fc2e8edaa1c5",
    "train/Reference.lean": "9c068fd0b968f0ee2136c5bb493ebd4f56a10402487436ba571120015620dee4",
    "dev/Reference.lean": "a8915ab3fc2c6424529536aaddea2afdc56637b216178e30875345cd7c842b91",
    "Inspect.lean": "33e422f9a8ccbfd256704ce6a4266c64a83f896d5a323936b2ab4c7734a60a1a",
}
PREFIX = "qcb_step_"


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def pinned(name):
    data = (HERE / name).read_bytes()
    require(sha256(data).hexdigest() == PIN[name], "unreviewed file " + name)
    return data.decode("utf-8")


def parts(split):
    packet = json.loads(pinned(split + "/obligations.json"))
    source = pinned(split + "/Reference.lean")
    preamble = ("import " + packet["imports"][0] + "\n\nopen scoped BigOperators\n\n"
                "set_option linter.unusedVariables false\n\n")
    require(source.startswith(preamble), "reference preamble changed")
    chunks = source[len(preamble):].rstrip().split("\n\n")
    nodes = packet["nodes"]
    require(nodes[-1]["id"] == packet["root_id"], "missing final root")
    proofs = {}
    for node, chunk in zip(nodes, chunks, strict=True):
        header, body = chunk.split("\n", 1)
        check_header(node, header)
        proofs[node["id"]] = body
    return packet, source, preamble, proofs


def check_header(node, header):
    expected = f"theorem {PREFIX}{node['id']} : {node['target']} := by"
    require(header == expected, "changed statement " + node["id"])


def whole(packet, preamble, proofs):
    # No previously proved declarations are imported. Inline the same
    # argument as local facts, preserving the literal standalone root.
    *nodes, root = packet["nodes"]
    lines = [preamble + "theorem QcbWhole : " + root["target"] + " := by"]
    for node in nodes:
        lines.append(f"  have {PREFIX}{node['id']} : {node['target']} := by")
        lines.extend("  " + line for line in proofs[node["id"]].splitlines())
    lines += [proofs[root["id"]], "#print axioms QcbWhole"]
    return "\n".join(lines) + "\n"


def inspect_graph(nodes, rows):
    by_name = {row["name"]: row for row in rows}
    require(len(by_name) == len(rows) and
            set(by_name) == {PREFIX + n["id"] for n in nodes}, "wrong proof inventory")
    for node in nodes:
        row = by_name[PREFIX + node["id"]]
        deps = {v.removeprefix(PREFIX) for v in row["value"] if v.startswith(PREFIX)}
        require(deps == set(node["depends_on"]), "unexpected dependency " + node["id"])
        require(not set(row["axioms"]) - APPROVED_AXIOMS, "unapproved reference axiom")
    return by_name


def _lean(folder, name, source, *, emit=False, errors=False):
    path = folder / name
    path.write_bytes(source.encode("utf-8"))
    paths = [str(Path(p).resolve()) for p in os.environ["LEAN_PATH"].split(os.pathsep) if p]
    options = ["--json"] if errors else ["-DwarningAsError=true"]
    if emit:
        options.extend(["-o", path.stem + ".olean"])
    result = subprocess.run(["lean", *options, name], cwd=folder, capture_output=True,
                            env=dict(os.environ, LEAN_PATH=os.pathsep.join([str(folder), *paths])),
                            text=True, encoding="utf-8", timeout=360)
    require(not result.stderr and result.returncode == int(errors),
            name + " unexpected compiler status\n" + (result.stderr + result.stdout)[:600])
    return result.stdout.strip()


def _axioms(printed):
    match = re.fullmatch(r"'QcbWhole' depends on axioms: \[([^\]]+)\]", printed)
    require(match is not None, "missing standalone axiom report")
    axioms = sorted(a.strip() for a in match[1].split(","))
    require(not set(axioms) - APPROVED_AXIOMS, "unapproved standalone axiom")
    return axioms


def _controls(folder, preamble, target):
    # A wrong conclusion and a deliberately unfinished root must fail
    # at the proof sites. Infrastructure failures cannot satisfy the test.
    source = "import Reference\n" + preamble + "theorem QcbWrong : False := by exact qcb_step_root\n"
    first = source.count("\n")
    source += "theorem QcbIncomplete : " + target + " := by skip\n"
    messages = [json.loads(s) for s in _lean(folder, "Controls.lean", source,
                                            errors=True).splitlines()]
    require(len(messages) == 2 and all(m["severity"] == "error" for m in messages),
            "negative control diagnostics")
    errors = {m["pos"]["line"]: m["data"] for m in messages}
    require(errors.get(first, "").startswith("Type mismatch") and
            errors.get(first + 1, "").startswith("unsolved goals"), "unexpected control errors")
    # A separate, discarded negative fixture has the exact desired type,
    # but its only premise is an explicitly disallowed fresh axiom.
    body = preamble + "axiom QcbControlPremise : " + target + "\n"
    body += "theorem QcbWhole : " + target + " := QcbControlPremise\n#print axioms QcbWhole\n"
    printed = _lean(folder, "ExtraPremise.lean", body)
    require("QcbControlPremise" in printed, "missing axiom control")
    try:
        _axioms(printed)
    except ValueError as error:
        require(str(error) == "unapproved standalone axiom", "wrong reason for rejection")
    else:
        raise ValueError("unapproved proof accepted")


def replay(split):
    packet, source, preamble, proofs = parts(split)
    nodes = packet["nodes"]
    with TemporaryDirectory(prefix="qcb-isometry-") as temp:
        work = Path(temp)
        require(not _lean(work, "Reference.lean", source, emit=True), "reference diagnostics")
        report = _lean(work, "Inspect.lean", pinned("Inspect.lean"))
        require(report.startswith("OBLIGATIONS|"), "missing compiled graph")
        graph = inspect_graph(nodes, json.loads(report.split("|", 1)[1]))
        standalone = whole(packet, preamble, proofs)
        printed = _lean(work, "Whole.lean", standalone)
        axioms = _axioms(printed)
        _controls(work, preamble, nodes[-1]["target"])
    return {
        "module_sha256": PIN[split + "/Reference.lean"],
        "standalone_sha256": sha256(standalone.encode()).hexdigest(),
        "standalone_axioms": axioms, "compiled_graph_digest": digest(graph),
        "checked_nodes": len(graph), "local_edges": sum(len(n["depends_on"]) for n in nodes),
        "wrong_conclusion_rejected": True, "unfinished_root_rejected": True,
        "unapproved_premise_rejected": True,
    }


def main():
    require(len(sys.argv) == 1 and os.environ.get("LEAN_PATH"), "use lake env with no arguments")
    version = subprocess.check_output(["lean", "--version"], text=True).strip()
    require(version.startswith("Lean (version 4.33.0,"), "wrong Lean version")
    require(proof_input_digest(ROOT) == SOURCES, "wrong proof inputs")
    results = {key: replay(key) for key in ("train", "dev")}
    require(proof_input_digest(ROOT) == SOURCES, "proof inputs changed during replay")
    print(json.dumps({"lean": version, "proof_inputs_digest": SOURCES,
                      "authored_references": results, "model_performance_measured": False},
                     indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
