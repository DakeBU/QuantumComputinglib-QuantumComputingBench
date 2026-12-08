"""Explicit publication adapter; historical evidence is never restamped current.

The accepting benchmark provider owns reference admission.  This module only
binds that provider to a publication revision and the actual renderer bytes.
No exception fallback, module replacement or mutable global provider is used.
"""
from copy import deepcopy
import hashlib
from html.parser import HTMLParser
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[2]
VERSION = "qcb-current-lean433-v1"
RUNTIME = "32a5cc29db08839cd2429e0d60ad3a386c4223d7"
DISPATCH_FILES = (
    "website/scripts/qcb_current_reader.py",
    "website/scripts/quantumcomputingbench.py",
    "website/scripts/qcb_lean_downloads.py",
    "website/scripts/qcb_lean_qa_reader.py",
    "website/scripts/qcb_linear_circuit_reader.py",
    "website/scripts/qcb_circuit_basics_reader.py",
    "website/scripts/qcb_assessment_reader.py",
    "website/scripts/qcb_benchmark_center.py",
    "website/scripts/test_quantumcomputingbench_browser.py",
    "website/scripts/qcb_nonlean_browser.py",
)


def load_provider(version):
    if version is None:
        return None
    if version != VERSION:
        raise ValueError("unknown explicit QA publication version")
    from qcb_current_admission import load_current_admission
    provider = load_current_admission(version, benchmark_root=ROOT)
    checked_identity(provider)
    return provider


def checked_identity(provider):
    identity = deepcopy(provider.identity)
    if (not isinstance(identity, dict) or identity.get("version") != VERSION
            or identity.get("admitted") is not True
            or identity.get("runtime_revision") != RUNTIME
            or not re.fullmatch(r"[0-9a-f]{64}", identity.get("qualification_digest", ""))):
        raise ValueError("publication requires an explicitly admitted current QA provider")
    return identity


def publication_context(provider, commit):
    if not re.fullmatch(r"[0-9a-f]{40}", commit or ""):
        raise ValueError("current QA publication requires an exact publication revision")
    return {"schema_version": "qcb.current_reader_context.v1",
            "publication_commit": commit, "qualification": checked_identity(provider),
            "renderer_sources_sha256_lf": {
                path: hashlib.sha256((ROOT / path).read_bytes().replace(b"\r\n", b"\n")).hexdigest()
                for path in DISPATCH_FILES},
            "recorded_evidence_not_reexecuted_by_renderer": True}


def historical_payload(provider, name):
    """Final historical bytes/values, including order-sensitive message strings."""
    checked_identity(provider)
    supplement = provider.historical_supplements()
    if supplement.get("epoch") != "HISTORICAL_PINNED_SOURCE_NOT_CURRENT_RUNTIME":
        raise ValueError("historical supplemental evidence epoch is missing")
    payloads = supplement.get("final_payloads", {})
    if name not in payloads:
        raise ValueError("missing required historical reader payload: " + name)
    return deepcopy(payloads[name])


def evidence_notice(provider):
    checked_identity(provider)
    return ('<aside class="qcb-boundary" data-qcb-evidence-epochs><p>'
            '<strong>Evidence versions.</strong> Current paired course / diagnostics: Lean 4.33.0. '
            'Historical companions, proof downloads and sealed assessment / training packages: '
            'their original version.</p><details><summary>Scope, versions and commands</summary><p>'
            'The separately paired current course plan and public semantic-diagnostic proofs '
            'have recorded checks in the pinned Lean 4.33.0 runtime. Historical v5–v7 companion '
            'editions, whole-root Lean reference downloads, sealed assessments and their '
            'baseline/family training packages retain their original evidence epoch; '
            'they are not fresh Lean 4.33 evaluations. Native views and warmups have separate, '
            'bounded current diagnostic checks, not the same full course protocol. '
            'Publication, reference correctness and model performance are separate claims.</p>'
            '<p>The explicitly versioned <code>current_bench.py</code> commands use the current registered '
            'tasks. Legacy assessment, training and companion commands below retain their original '
            'contract epoch. Run those commands in a separate pinned historical checkout, not against '
            'the latest library:</p><pre><code>git worktree add QA-HISTORICAL '
            'b5373332e9cdc8e1b4cfe997ccd8966d95fcaed5\ncd QA-HISTORICAL</code></pre>'
            '<p>That checkout retains its historical toolchain. Its results do not become current '
            'Lean 4.33 results merely because this website publishes them.</p></details></aside>')


def current_payloads(provider, commit):
    """Answer-free current identity/plan sidecars, distinct from old downloads."""
    checked_identity(provider)
    plan, _, report = provider.course_reader()
    return {"release.json": publication_context(provider, commit),
            "course-plan.json": deepcopy(plan), "course-coverage.json": deepcopy(report)}


def historical_revision(provider):
    checked_identity(provider)
    supplement = provider.historical_supplements()
    revision = supplement.get("historical_source_commit")
    if (supplement.get("epoch") != "HISTORICAL_PINNED_SOURCE_NOT_CURRENT_RUNTIME"
            or revision != "b5373332e9cdc8e1b4cfe997ccd8966d95fcaed5"):
        raise ValueError("unknown historical supplement source revision")
    return revision


def check_evidence_notice(page, provider):
    if page.count(evidence_notice(provider)) != 1 or page.count("data-qcb-evidence-epochs") != 1:
        raise ValueError("missing, duplicate or changed QA evidence-epoch disclosure")


def source_anchor(live, recorded, *, historical=False):
    node = recorded if historical else live
    if (not isinstance(node, dict) or not isinstance(node.get("source"), str)
            or type(node.get("line")) is not int or node["line"] < 1):
        raise ValueError("missing exact source anchor for the selected evidence epoch")
    return node


def check_source_links(page, revision, expected):
    """Expected path -> exact fragments (None means a file-level link)."""
    class Links(HTMLParser):
        def __init__(self):
            super().__init__(); self.links = []
        def handle_starttag(self, tag, attrs):
            if tag == "a":
                self.links += [value for key, value in attrs if key == "href" and value]
    parser = Links(); parser.feed(page)
    actual = {path: set() for path in expected}
    for href in parser.links:
        url = urlsplit(href)
        if "/blob/" not in url.path:
            continue
        repository, tail_path = url.path.split("/blob/", 1)
        tail = tail_path.split("/", 1)
        if len(tail) == 2 and unquote(tail[1]) in expected:
            path = unquote(tail[1])
            if (url.scheme != "https" or url.netloc != "github.com" or url.query
                    or repository not in {"/DakeBU/QuantumComputinglib-QuantumComputingBench",
                                          "/DakeBU/Quantum-Computing-Block-Encoding"}):
                raise ValueError("historical source link has an unapproved repository or URL form: " + path)
            if tail[0] != revision:
                raise ValueError("historical source link was rebound to another revision: " + path)
            if None not in expected[path] and url.fragment not in expected[path]:
                raise ValueError("historical source link has a wrong exact line anchor: " + path)
            actual[path].add(url.fragment)
    for path, fragments in expected.items():
        if not actual[path] or any(("" if fragment is None else fragment) not in actual[path] for fragment in fragments):
            raise ValueError("missing exact historical source link: " + path)


def check_historical_reader_links(root, provider):
    from website.scripts import qcb_workbook_reader as workbook_reader
    from website.scripts import qcb_lean_qa_reader as v5
    from website.scripts import qcb_linear_circuit_reader as v6
    from website.scripts import qcb_circuit_basics_reader as v7
    revision = historical_revision(provider)
    workbook = historical_payload(provider, "workbook")
    for entry in workbook["entries"]:
        expected = {entry["payload_path"]: {None}, entry["review"]["report_path"]: {None}}
        for reference in entry["packet"]["source_refs"]:
            if reference["path"].startswith("benchmarks/"):
                expected[reference["path"]] = {None}
        page = (root / workbook_reader.route(entry) / "index.html").read_text(encoding="utf-8")
        check_source_links(page, revision, expected)
    for name, renderer in (("v5", v5), ("v6", v6), ("v7", v7)):
        record = provider.companion(name)
        manifest = record[0]
        groups = manifest["hamiltonian"]["companions"] if name == "v5" else manifest["entries"]
        for entry in groups:
            route = renderer.companion_route(entry["core_id"]) if name == "v5" else renderer.route_for(entry["core_id"])
            page = (root / route / "index.html").read_text(encoding="utf-8")
            nodes = entry["graph_anchors"] if name == "v5" else [record[3][key] for key in entry["source_node_ids"]]
            expected = {}
            for node in nodes:
                anchor = source_anchor(None, node, historical=True)
                expected.setdefault(anchor["source"], set()).add("L" + str(anchor["line"]))
            proof = "benchmarks/quantumcomputingbench/reports/lean-course-" + {
                "v5": "hamiltonian-v1/", "v6": "linear-circuit-v1/", "v7": "circuit-basics-v1/"}[name]
            review_files = {"v5": ("comparison.json", "reference-checks.json"),
                            "v6": ("comparison.json", "reference-checks.json", "exposure-review.json"),
                            "v7": ("comparison.json", "reference-checks.json", "source-and-exposure-review.json",
                                   "notation-review.json")}
            for filename in review_files[name]:
                expected[proof + filename] = {"L1"}
            check_source_links(page, manifest["source_commit"], expected)
