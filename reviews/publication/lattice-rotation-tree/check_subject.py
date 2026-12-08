"""Cross-check the ordinary publication binding; not a verifier or role verdict.

The live production checker binds *working-tree bytes*. Check all Lean paths
and config against their committed blobs first; do not normalize those inputs
or silently accept CRLF differences. The lesson and source row can be prepared
after that proof commit. Compare the actual working-tree binding to the digest
expected from a fresh checkout using POSIX traversal, as used by publication CI.
"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path, PurePosixPath, PureWindowsPath

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from website.scripts.check_research_publications import binding_digest

HERE = Path(__file__).resolve().parent
PROOF = "4490337b4ac00ee20fca83412782ccfebb41d107"


def git(*args, data=None):
    return subprocess.run(["git", *args], cwd=ROOT, input=data,
                          check=True, stdout=subprocess.PIPE).stdout


def check():
    record = json.loads((HERE / "publication-candidate.json").read_bytes())
    ambient = []
    for directory in ("QuantumBlockEncoding", "ABEISTests"):
        names = [p.relative_to(ROOT).as_posix()
                 for p in (ROOT / directory).rglob("*.lean")]
        committed = git("ls-tree", "-r", "-z", "--name-only", PROOF, "--", directory)
        expected = {name for name in committed.decode().split("\0") if name.endswith(".lean")}
        if set(names) != expected:
            raise ValueError("ambient production source membership changed")
        ordered = sorted(names, key=PurePosixPath)
        if ordered != sorted(names, key=PureWindowsPath):
            raise ValueError("platform-specific binding order")
        ambient.extend(ordered)
    names = ambient + ["lean-toolchain", "lake-manifest.json"]
    objects = git("cat-file", "--batch", data="".join(
        f"{PROOF}:{name}\n" for name in names).encode())
    pos = 0
    for name in names:
        end = objects.index(b"\n", pos)
        _, kind, size = objects[pos:end].split()
        size = int(size)
        blob = objects[end + 1:end + 1 + size]
        pos = end + 2 + size
        if kind != b"blob" or blob != (ROOT / name).read_bytes():
            raise ValueError(f"working bytes differ from committed proof input: {name}")
    lesson = (ROOT / record["lesson_path"]).read_bytes()
    if bytes([13]) in lesson:
        raise ValueError("new lesson's text eol=lf would change upon checkout")
    source = next(s for s in json.loads((ROOT / "website/research/sources.json").read_bytes())["sources"]
                  if s["id"] == record["source_id"])
    actual = binding_digest(ROOT, record)
    if record.get("binding_sha256", actual) != actual:
        raise ValueError("candidate subject is stale")
    return {"binding_sha256": actual, "proof_commit": PROOF, "proof_and_config_blob_count": len(names),
            "lesson_sha256": hashlib.sha256(lesson).hexdigest(),
            "source_row_sha256": hashlib.sha256(json.dumps(source, sort_keys=True,
                                                ensure_ascii=False).encode()).hexdigest()}


if __name__ == "__main__":
    print(json.dumps(check(), indent=2))
