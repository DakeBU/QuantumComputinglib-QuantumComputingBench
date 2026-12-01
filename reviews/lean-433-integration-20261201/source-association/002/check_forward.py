"""Reviewer-owned bounded 001-to-002 checks and actual rendered association QA."""
from collections import Counter, defaultdict
import hashlib
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import unquote, urlparse

ROOT = Path(__file__).resolve().parents[4]
BASE = ROOT / "reviews/lean-433-integration-20261201/source-association"
P = ROOT / "benchmarks/quantumcomputingbench/manifests/runtime-lean433-v1"
RUNTIME = "32a5cc29db08839cd2429e0d60ad3a386c4223d7"
BLUEPRINT = Path(sys.argv[1]).resolve()
sha = lambda raw: hashlib.sha256(raw).hexdigest()
lf = lambda raw: raw.replace(b"\r\n", b"\n")
digest = lambda x: sha(json.dumps(x, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode())
read = lambda path: json.loads(path.read_bytes())


class Ownership(HTMLParser):
    def __init__(self, raw):
        super().__init__(convert_charrefs=True)
        self.depth = 0
        self.stack = []
        self.external_stack = []
        self.fragment_titles = {}
        self.fragment_declarations = defaultdict(set)
        self.fragment_links = defaultdict(set)
        self.external_declarations = defaultdict(set)
        self.local_links = defaultdict(set)
        self.declaration_stack = []
        self.id_counts = Counter()
        self.tag_depth = Counter()
        self.feed(raw.decode("utf-8"))

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.tag_depth[tag] += 1
        if a.get("id"):
            self.id_counts[a["id"]] += 1
        if tag == "div":
            self.depth += 1
            if a.get("id", "").startswith("--informal-preview-"):
                self.stack.append((self.depth, a["id"]))
                self.fragment_titles[a["id"]] = a.get("title")
            if a.get("data-decl"):
                self.declaration_stack.append((self.depth, a["data-decl"]))
                for _, _, external in self.external_stack:
                    self.external_declarations[external].add(a["data-decl"])
        if a.get("id", "").startswith("--informal-external-decl-"):
            self.external_stack.append((tag, self.tag_depth[tag], a["id"]))
        if tag == "a" and "href" in a:
            for _, fragment in self.stack:
                self.fragment_links[fragment].add(a["href"])
        if tag == "a" and self.declaration_stack and "bp_external_decl_source_path" in a.get("class", "").split():
            self.local_links[self.declaration_stack[-1][1]].add(a["href"])

    def handle_endtag(self, tag):
        if self.external_stack and self.external_stack[-1][:2] == (tag, self.tag_depth[tag]):
            self.external_stack.pop()
        if tag == "div":
            if self.stack and self.stack[-1][0] == self.depth:
                self.stack.pop()
            if self.declaration_stack and self.declaration_stack[-1][0] == self.depth:
                self.declaration_stack.pop()
            self.depth -= 1
        self.tag_depth[tag] -= 1


old_raw, new_raw = (P / "preparation.json").read_bytes(), (P / "preparation-002.json").read_bytes()
assert sha(old_raw) == "c604ed8d9728d30e08221ec5b7db7f6fcca46b54ec26a56ddd61e1ab774a449d"
assert sha(new_raw) == "f0376eb8355e17884e8a38fda2371f1ccf55650821c17baebc050f05a6a7f48e"
old, new = json.loads(old_raw), json.loads(new_raw)
prior_receipt = read(BASE / "receipt-001.json")
assert sha((BASE / "receipt-001.json").read_bytes()) == "87cd1c4fe73b7783f8cdfe1f14b9a9a165abf1ff1773073b06c01b6667ae3da8"
for bound in prior_receipt["artifacts"]:
    assert sha((ROOT / bound["path"]).read_bytes()) == bound["sha256"]
assert new["runtime_association_digest"] == "9a8adf5128f43574ff202d4c7bf8279f36616b045827f2d89370d3d10d3f7a82"
subobjects = {}
for key, frozen in prior_receipt["subobject_digests"].items():
    assert old[key] == new[key]
    assert digest(old[key]) == digest(new[key]) == frozen
    subobjects[key] = frozen
code_review = ROOT / "reviews/lean-433-integration-20261201/runtime-preparation-002"
assert sha((code_review / "review.md").read_bytes()) == "be49bee376e58959ce2932df4f9c57e7a621a4a0390fe39798b555568d26a524"
assert sha((code_review / "receipt.json").read_bytes()) == "81bbbbb8054773ce800f9f4e509e51d6cbd6808ef3f9e829b506e0a8bd112793"
code_receipt = read(code_review / "receipt.json")
assert code_receipt["verdict"] == "ACCEPT" and code_receipt["admitted"] is False
for path, ref in code_receipt["inputs"]["frozen_files"].items():
    assert sha((ROOT / path).read_bytes()) == ref["sha256_raw"]
prior = read(BASE / "observations-001.json")
for row in prior["pairs"]:
    raw = (ROOT / row["path"]).read_bytes()
    assert sha(lf(raw)) == row["current_sha256_lf"]
for path, frozen in prior["artifact_raw_sha256"].items():
    assert sha((ROOT / path).read_bytes()) == frozen
for path, ref in new["current_context"]["sources"].items():
    raw = (ROOT / path).read_bytes()
    assert sha(raw) == ref["sha256_raw"] and sha(lf(raw)) == ref["sha256_lf"]

catalog_raw = (ROOT / "web/library/declarations.json").read_bytes()
catalog = json.loads(catalog_raw)["declarations"]
replay_raw = (BASE / "002/blueprint-observation-replay.json").read_bytes()
replay = json.loads(replay_raw)
assert sha(replay_raw) == "7ee5a31f64e4c80a34e2cba02a71707068ed8d15092a19df9d9b5ea243ec1d16"
assert replay["preparation_raw_sha256"] == sha(new_raw)
assert replay["catalog_raw_sha256"] == sha(catalog_raw)
env = dict(os.environ, GIT_NO_LAZY_FETCH="1", GIT_OPTIONAL_LOCKS="0")
names = sorted({r["source"] for r in catalog})
specs = [RUNTIME + ":" + name for name in names]
batch = subprocess.check_output(["git", "cat-file", "--batch"], cwd=ROOT, env=env,
                                input=("\n".join(specs) + "\n").encode())
offset = 0; sources = {}
for name in names:
    end = batch.index(b"\n", offset); header = batch[offset:end].split()
    assert len(header) == 3 and header[1] == b"blob"
    size = int(header[2]); offset = end + 1
    raw = batch[offset:offset+size]; offset += size
    assert batch[offset:offset+1] == b"\n"; offset += 1
    assert lf(raw) == lf((ROOT / name).read_bytes())
    sources[name] = raw.decode().splitlines()
assert offset == len(batch)

pages = {}; page_hashes = {}; examples = []; before = 0; qa_before = 0; changed_headers = []
replay_rows = {r["declaration"]: r for r in replay["results"]}
for row in catalog:
    url = urlparse(row["blueprintUrl"])
    relative = unquote(url.path.removeprefix("../blueprint/html-multi/"))
    fragment = unquote(url.fragment)
    expected = "--informal-preview-_FLQQ_" + row["fullName"].replace(".", "___") + "_FLQQ_--statement"
    assert fragment == expected and not url.query
    if relative not in pages:
        raw = (BLUEPRINT / relative / "index.html").read_bytes()
        pages[relative] = Ownership(raw)
        page_hashes[relative + "index.html"] = sha(raw)
    page = pages[relative]
    assert page.id_counts[fragment] == 1
    assert page.fragment_titles[fragment] == "«" + row["fullName"] + "»"
    associated = []
    for href in page.fragment_links[fragment]:
        target = urlparse(href)
        external = unquote(target.fragment)
        if external.startswith("--informal-external-decl-"):
            assert not target.scheme and not target.netloc and not target.query
            assert unquote(target.path) == relative
            assert page.id_counts[external] == 1
            assert page.external_declarations[external] == {row["fullName"]}
            associated.append(external)
    assert len(associated) == 1, (row["fullName"], associated)
    links = page.local_links[row["fullName"]]
    assert len(links) == 1
    link = urlparse(next(iter(links)))
    assert link.scheme == "https" and link.netloc == "github.com" and not link.query
    prefix, path = unquote(link.path).split("/blob/", 1)
    assert prefix in {"/DakeBU/Quantum-Computing-Block-Encoding", "/DakeBU/QuantumComputinglib-QuantumComputingBench"}
    assert path == RUNTIME + "/" + row["source"]
    match = re.fullmatch(r"L([1-9][0-9]*)(?:-L([1-9][0-9]*))?", link.fragment)
    assert match
    start, end = int(match[1]), int(match[2] or match[1])
    line = row["line"]
    assert 1 <= start <= line <= end <= len(sources[row["source"]])
    assert re.search(r"\b(def|abbrev|opaque|inductive|structure|class|theorem|lemma)\b", sources[row["source"]][line-1])
    if start < line:
        before += 1
        qa_before += bool(replay_rows[row["fullName"]]["qa_referenced"])
        if len(examples) < 6:
            examples.append({"declaration": row["fullName"], "source": row["source"],
                             "catalog_line": line, "source_link_span": [start, end],
                             "source_prefix_before_header": sources[row["source"]][start-1:line-1]})
    if row["fullName"] in {"QuantumBlockEncoding.cxBasisEquiv_apply", "QuantumBlockEncoding.ConcreteSemantics.firstColumnMatches_iff_applyVec_zeroKet", "QuantumBlockEncoding.HermiteCutRank.FactorsThrough", "QuantumBlockEncoding.StatePreparationBenchmarks.bellMatrix"}:
        changed_headers.append({"declaration": row["fullName"], "source": row["source"], "line": line,
                                "actual_header": sources[row["source"]][line-1], "source_link_span": [start, end]})
assert page_hashes == replay["pages_sha256_raw"]
result = {"identity": "agent-task:lean433-publication-audit", "run_id": "source-association-20261201-002",
          "new_preparation_digest": new["runtime_association_digest"], "new_preparation_raw_sha256": sha(new_raw),
          "previous_preparation_digest": old["runtime_association_digest"], "four_semantic_subobjects_exact_equal": subobjects,
          "actual_58_source_pairs_and_135_use_artifacts_unchanged": True,
          "current_proof_source_records_raw_and_lf_verified": len(new["current_context"]["sources"]),
          "exact_prior_review_artifacts_and_code002_acceptance_receipt_verified": True,
          "actual_html_pages": len(pages), "all_catalog_declarations": len(catalog),
          "actual_fragment_unique_correct_title_and_explicit_link_to_single_owned_declaration": True,
          "actual_single_source_link_per_declaration": True,
          "source_links_https_canonical_owner_repo_runtime_path_and_valid_span": True,
          "all_runtime_source_blobs_equal_live_source_lf": len(sources),
          "source_ranges_start_before_catalog_header": before, "qa_ranges_start_before_catalog_header": qa_before,
          "preceding_source_examples": examples, "changed_metadata_header_examples": changed_headers,
          "actual_helper_replay_raw_sha256": sha(replay_raw), "parent004_actual_replay_exact_equal": True,
          "pages_sha256_raw": page_hashes, "scope": "002 association forward-binding and actual Blueprint declaration fragments/source links only",
          "new_blind_decoder": False, "new_Lean_or_reference_execution": False, "current_benchmark_pass": False,
          "unified_site_graph_module_browser_deployment_gate": False}
print(json.dumps(result, ensure_ascii=False, indent=2))
