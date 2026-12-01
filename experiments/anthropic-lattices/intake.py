#!/usr/bin/env python3
"""Index a pinned external source tree without compiling or importing its code.

The result is external-source evidence, not a local declaration catalog, a
theorem-level dependency graph, an axiom check or a proof receipt.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.proof_trust import scan_lean_source, strip_lean_comments_and_strings

PIN = "487d55985d80f85f6b749248c513ec43eae38336"
SCOPE = "lattices"
REQUIRED = ("LICENSE", "NOTICE", "README.md", "lean-toolchain", "lake-manifest.json", "lakefile.toml",
            "comparator-machine.json", "comparator-paper1.json", "comparator-papers2to4.json")
IMPORT = re.compile(r"^\s*(?:public\s+)?import\s+(?:all\s+)?([^\n]+)", re.M)


def git(repo: Path, *args: str, input_bytes: bytes | None = None) -> bytes:
    env = dict(os.environ, GIT_NO_LAZY_FETCH="1", GIT_TERMINAL_PROMPT="0")
    proc = subprocess.run(["git", "-C", str(repo), *args], input=input_bytes,
                          capture_output=True, env=env, timeout=120)
    if proc.returncode:
        raise ValueError(f"git {args[0]} failed (exit {proc.returncode}); no proof check occurred")
    return proc.stdout


def safe_source_path(path: str) -> str:
    parsed = PurePosixPath(path)
    if (parsed.is_absolute() or "\\" in path or ":" in path or ".." in parsed.parts
            or str(parsed) != path or len(parsed.parts) < 2 or parsed.parts[0] != SCOPE):
        raise ValueError("invalid external source path")
    return path


def role(path: str) -> str:
    relative = PurePosixPath(path).relative_to(SCOPE)
    first = relative.parts[0]
    if first == "Challenge":
        return "upstream-placeholder-statement-not-proof"
    if first == "Solution":
        return "upstream-solution-import-root-not-local-certificate"
    if first in {"CryptoDefs", "ConsistencyDefs", "PaperDefs", "PaperDetails"} or first in {
            "CryptoDefs.lean", "ConsistencyDefs.lean", "PaperDefs.lean", "PaperDetails.lean"}:
        return "upstream-trusted-definition-or-statement-not-locally-admitted"
    if first == "proof":
        return "upstream-proof-source-not-replayed"
    if first == "papers":
        return "primary-paper-not-a-local-proof"
    return "upstream-build-audit-or-documentation"


def lean_signals(path: str, raw: bytes) -> dict:
    source = raw.decode("utf-8")
    stripped = strip_lean_comments_and_strings(source)
    imports = []
    for match in IMPORT.finditer(stripped):
        imports.extend(match.group(1).split())
    return {
        "lexical_imports": sorted(set(imports)),
        "trust_markers": [{"line": finding.line, "token": finding.token}
                          for finding in scan_lean_source(Path(path), source)],
    }


def build_inventory(repo: Path, *, expected_commit: str = PIN) -> dict:
    commit = git(repo, "rev-parse", "HEAD").decode().strip()
    if commit != expected_commit:
        raise ValueError("upstream commit mismatch")
    if git(repo, "status", "--porcelain", "--untracked-files=all", "--", SCOPE).strip():
        raise ValueError("upstream source scope is dirty")
    tree = git(repo, "rev-parse", f"HEAD:{SCOPE}").decode().strip()
    objects = {}
    for row in git(repo, "ls-tree", "-rz", "HEAD", "--", SCOPE).split(b"\0"):
        if not row:
            continue
        meta, name = row.split(b"\t", 1)
        mode, kind, oid = meta.decode().split()
        path = safe_source_path(name.decode("utf-8"))
        if kind != "blob" or mode not in {"100644", "100755"} or path in objects:
            raise ValueError("unsupported or duplicate source tree entry")
        objects[path] = oid
    # Read only explicitly inventoried blobs. `git archive` can consult
    # .gitattributes outside the sparse scope and trigger a promisor fetch.
    ordered = sorted(objects)
    batch = git(repo, "cat-file", "--batch", input_bytes=("\n".join(objects[p] for p in ordered) + "\n").encode())
    records, small_inputs = {}, {}
    stream = io.BytesIO(batch)
    for path in ordered:
        header = stream.readline().decode().strip().split()
        if len(header) != 3 or header[0] != objects[path] or header[1] != "blob":
            raise ValueError("missing or unexpected source blob")
        raw = stream.read(int(header[2]))
        if len(raw) != int(header[2]) or stream.read(1) != b"\n":
            raise ValueError("truncated source blob")
        oid = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
        if oid != objects[path]:
            raise ValueError("source blob mismatch")
        record = {"path": path, "git_blob": oid, "sha256": hashlib.sha256(raw).hexdigest(),
                  "bytes": len(raw), "role": role(path)}
        if path.endswith(".lean"):
            record.update(lean_signals(path, raw))
        records[path] = record
        if path in {f"{SCOPE}/{name}" for name in REQUIRED}:
            small_inputs[path] = raw.decode("utf-8")
    if set(records) != set(objects) or stream.read():
        raise ValueError("incomplete or trailing source blobs")
    if any(not small_inputs.get(f"{SCOPE}/{name}", "").strip() for name in REQUIRED):
        raise ValueError("missing required source/license/configuration")
    comparisons = []
    for name in REQUIRED:
        if name.startswith("comparator-"):
            config = json.loads(small_inputs[f"{SCOPE}/{name}"])
            names = config["theorem_names"]
            if not names or len(names) != len(set(names)):
                raise ValueError("empty or duplicated comparison targets")
            comparisons.append({"path": f"{SCOPE}/{name}", "challenge_module": config["challenge_module"],
                                "solution_module": config["solution_module"], "theorem_names": names,
                                "replay_status": "NOT_RUN"})
    manifest = json.loads(small_inputs[f"{SCOPE}/lake-manifest.json"])
    files = [records[name] for name in sorted(records)]
    unexpected = [{"path": row["path"], **finding} for row in files
                  if not row["path"].startswith(f"{SCOPE}/Challenge/") for finding in row.get("trust_markers", [])]
    return {
        "schema_version": 1, "kind": "pinned-external-source-inventory",
        "repository": "anthropics/formal-math", "commit": commit, "scope": SCOPE, "tree": tree,
        "lean_toolchain": small_inputs[f"{SCOPE}/lean-toolchain"].strip(),
        "packages": [{"name": p["name"], "url": p.get("url"), "rev": p.get("rev")}
                     for p in manifest["packages"]],
        "evidence_boundary": "Git-object hashes and lexical source signals only. No Lean build, axiom check, Comparator or nanoda run. No local proof or elaborated theorem dependency is asserted.",
        "summary": {"file_count": len(files), "lean_file_count": sum(r["path"].endswith(".lean") for r in files),
                    "bytes": sum(r["bytes"] for r in files), "roles": dict(sorted(Counter(r["role"] for r in files).items())),
                    "trust_markers_outside_challenge": unexpected},
        "comparisons": comparisons, "files": files,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--upstream", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--legal-output", type=Path,
                        help="Copy exact pinned Git LICENSE/NOTICE blobs, not checkout-translated text")
    args = parser.parse_args()
    result = build_inventory(args.upstream)
    if args.legal_output is not None:
        args.legal_output.mkdir(parents=True, exist_ok=True)
        by_path = {row["path"]: row for row in result["files"]}
        for name in ("LICENSE", "NOTICE"):
            record = by_path[f"{SCOPE}/{name}"]
            raw = git(args.upstream, "cat-file", "blob", record["git_blob"])
            if hashlib.sha256(raw).hexdigest() != record["sha256"]:
                raise ValueError("legal source blob mismatch")
            (args.legal_output / name).write_bytes(raw)
    payload = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(payload, encoding="utf-8", newline="\n")
    print(json.dumps({"commit": result["commit"], "summary": result["summary"],
                      "inventory_sha256": hashlib.sha256(payload.encode()).hexdigest()}, ensure_ascii=False))


if __name__ == "__main__":
    main()
