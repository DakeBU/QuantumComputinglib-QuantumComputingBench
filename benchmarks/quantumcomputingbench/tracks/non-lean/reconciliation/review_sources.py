"""Check local public residual packets against Git and the full reviewed intake."""
import json
import os
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
OID = re.compile(r"[0-9a-f]{40}")
PACKET_FIELDS = set("""
    schema_version unit source_commit main catalog_hash snapshot_id graph_digest
    parent_digest_verified_reserved members mixed_workbook mixed_direct use allocation
    new_admissions pooling_authorized private_material_inspected sources comparisons
""".split())
EDGE_FIELDS = set("""
    source target material kind action fragments public_information residual control
""".split())


def check(condition):
    if not condition:
        raise ValueError("Invalid review evidence")


def unique(pairs):
    obj = dict(pairs)
    check(len(obj) == len(pairs))
    return obj


def decode(data):
    return json.loads(data.decode("utf-8"), object_pairs_hook=unique,
                      parse_constant=lambda _: check(False))


def run(command, cwd, data=None):
    env = dict(os.environ, GIT_NO_LAZY_FETCH="1", GIT_ALLOW_PROTOCOL="",
               GIT_NO_REPLACE_OBJECTS="1", GIT_OPTIONAL_LOCKS="0")
    return subprocess.run(command, cwd=cwd, env=env, capture_output=True,
                          input=data, check=True).stdout


def coverage(plan, packets):
    # Reuse the full ownership and scope checks on the same parsed packet bytes.
    driver = """
        const coverage = require('./review_coverage.cjs');
        const args = JSON.parse(require('node:fs').readFileSync(0, 'utf8'));
        process.stdout.write(JSON.stringify(coverage(...args)));
    """
    data = json.dumps([plan, packets], ensure_ascii=False, allow_nan=False).encode()
    counts = decode(run(["node", "-e", driver], HERE, data))
    check(counts["groups_checked"] == len(packets) and all(type(n) is int for n in counts.values()))
    return counts


class Checkout:
    def __init__(self, root, base, source):
        self.root = root
        for commit in (base, source):
            check(OID.fullmatch(commit) and self.git("cat-file", "-t", commit) == b"commit\n")
        self.git("merge-base", "--is-ancestor", base, source)
        self.git("merge-base", "--is-ancestor", source, "HEAD")
        self.source = source
        self.files = {}

    def git(self, *args):
        return run(["git", "--literal-pathspecs", *args], self.root)

    def read(self, name, expected=None):
        """Resolve only paths independently derived from the trusted intake."""
        if name not in self.files:
            path = self.root / name
            check(path.resolve().is_relative_to(self.root) and path.resolve() == path
                  and path.is_file() and path.relative_to(self.root).as_posix() == name)
            entry = self.git("ls-tree", "-z", self.source, "--", name)
            meta, filename = entry.split(b"\t", 1)
            mode, kind, oid = meta.decode("ascii").split(" ")
            check(filename == name.encode() + b"\x00" and mode == "100644"
                  and kind == "blob" and OID.fullmatch(oid))
            raw = self.git("cat-file", "blob", oid)
            check(raw == path.read_bytes())
            self.files[name] = (oid, raw)
        oid, raw = self.files[name]
        check(expected is None or expected == oid)
        return raw


def text(value):
    return isinstance(value, str) and bool(value.strip())


def fragments(record, role):
    """The namespace is local to one *target*, even for prompt transfers."""
    if role == "diagnostic":
        ref = record["reference"]
        entries = ref["rubric"]
        check(isinstance(entries, list) and entries and all(map(text, entries))
              and text(ref["solution"]) and len(entries) == len(record["semantic_steps"]))
        return {f"reference.rubric[{i}]" for i in range(len(entries))}
    if role == "inline":
        steps = record["reference"]["steps"]
        check(isinstance(steps, list) and steps and len(steps) == len(record["step_nodes"])
              and all(text(s["criterion"]) and text(s["derivation"]) for s in steps))
        return {f"reference.steps[{i}]" for i in range(len(steps))}
    check(role in {"core", "workbook"} and text(record["reference_answer"]))
    rubric = record["rubric"]
    check(isinstance(rubric, list) and rubric and
          all(text(r["criterion"]) and text(r["id"]) and r["id"] == r["id"].strip()
              for r in rubric))
    ids = {r["id"] for r in rubric}
    check(len(ids) == len(rubric))
    return ids


def resolve(binding, item, checkout, history):
    """Resolve a core projection, a workbook payload or a self-contained proposal."""
    from reconcile import core_contract, digest

    fields = {"contract_hash", "split"}
    check(all(binding[k] == item[k] for k in fields))
    role = item["role"]
    if role == "core":
        fields.add("core_id")
        if "item_digest" in binding:
            fields.add("item_digest")
        check(binding.keys() == fields and all(binding[k] == item[k] for k in fields))
        row = history["items"][item["core_id"]]
        check(row["original_item_digest"] == item["item_digest"] and
              row["contract_hash"] == item["contract_hash"])
        record = row["item"]
        check(digest(record) == row["projection_digest"]
              and digest(core_contract(record)) == item["contract_hash"]
              and all(record[k] == item[k] for k in ("core_id", "split", "family")))
        return fragments(record, role)

    check(role in {"candidate", "diagnostic"})
    track = "structured-graph" if role == "diagnostic" else "non-lean"
    name = f"benchmarks/quantumcomputingbench/tracks/{track}/proposals/{item['proposal_id']}.json"
    fields.update({"proposal", "proposal_blob"})
    check(binding["proposal"] == name and OID.fullmatch(binding["proposal_blob"]))
    proposal = decode(checkout.read(name, binding["proposal_blob"]))
    # Graph diagnostics live under structured-graph but declare the non-Lean track.
    check(proposal["track"] == "non-lean" and proposal["snapshot_id"] == history["catalog"]["snapshot_id"]
          and all(proposal[k] == item[k] for k in ("proposal_id", "core_id", "family", "split", "contract_hash")))
    if role == "candidate":
        check(proposal["item_digest"] == item["item_digest"]
              and digest(proposal["proposed_contract"]) == item["contract_hash"])
        if "workbook_review" in item:
            role = "workbook"
            fields.update({"reference", "reference_blob"})
            ref = item["workbook_review"]["payload_path"]
            check(binding["reference"] == proposal["payload_path"] == ref
                  and OID.fullmatch(binding["reference_blob"]))
            record = decode(checkout.read(ref, binding["reference_blob"]))
            check(digest(record) == item["item_digest"] and core_contract(record) == proposal["proposed_contract"]
                  and all(record[k] == proposal[k] for k in ("proposal_id", "core_id", "slot",
                                                             "snapshot_id", "family", "split")))
        else:
            role = "inline"
            payload = {k: proposal[k] for k in ("proposed_contract", "reference", "step_nodes")}
            check("payload_path" not in proposal and digest(payload) == item["item_digest"])
            record = proposal
    else:
        check(digest(proposal["problem"]) == item["contract_hash"])
        record = proposal
    check(binding.keys() == fields)
    return fragments(record, role)


def verify(plan, packets, history, history_path, root):
    check(packets and plan["catalog_hash"] == history["catalog"]["catalog_hash"]
          and plan["snapshot_id"] == history["catalog"]["snapshot_id"])
    counts = coverage(plan, packets)
    revisions = {}
    bindings = 0
    for packet in packets:
        check(packet.keys() == PACKET_FIELDS and type(packet["new_admissions"]) is int
              and packet["graph_digest"] == history["graph_reference"]["digest"])
        key = packet["main"], packet["source_commit"]
        if key not in revisions:
            checkout = Checkout(root, *key)
            # load_history and the fresh report validate these exact checkout files.
            checkout.read(history_path)
            checkout.read(history["graph_reference"]["source"])
            revisions[key] = checkout
        checkout = revisions[key]
        ids = {name: resolve(source, plan["index"][name], checkout, history)
               for name, source in packet["sources"].items()}
        bindings += len(ids)
        for row in packet["comparisons"]:
            check(row.keys() == EDGE_FIELDS and set(row["fragments"]) <= ids[row["target"]])
    return dict(counts, endpoint_bindings=bindings)


def audit(paths):
    check(paths and all(path.is_file() and not path.is_symlink() for path in paths))
    packets = [decode(path.read_bytes()) for path in paths]
    # Keep upstream diagnostics and the full report in local pipes only.
    plan = decode(run([sys.executable, "-B", "review_units.py", "--verify-reserved", "--json"], HERE))
    from reconcile import ROOT, load_history
    from qcb_runtime_inputs import HISTORY_FILE
    return verify(plan, packets, load_history(), HISTORY_FILE, ROOT)


if __name__ == "__main__":
    try:
        print(json.dumps(audit([Path(arg) for arg in sys.argv[1:]]), sort_keys=True))
    except Exception:
        sys.exit("Review source check failed. Check local evidence, full Git history and packet files.")
