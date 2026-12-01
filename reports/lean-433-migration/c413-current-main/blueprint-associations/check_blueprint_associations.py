"""Read actual Blueprint fragments and declaration-local source links; no admission."""
import argparse
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from urllib.parse import unquote, urlparse

COMMIT = "32a5cc29db08839cd2429e0d60ad3a386c4223d7"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


class Page(HTMLParser):
    def __init__(self, raw):
        super().__init__(convert_charrefs=True)
        self.ids, self.sources, self.active = set(), {}, []
        self.depth = 0
        self.feed(raw.decode("utf-8"))

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.add(attrs["id"])
        if tag == "div":
            self.depth += 1
            if attrs.get("data-decl"):
                self.active.append((self.depth, attrs["data-decl"]))
        if tag == "a" and self.active and "bp_external_decl_source_path" in attrs.get("class", "").split():
            self.sources.setdefault(self.active[-1][1], set()).add(attrs["href"])

    def handle_endtag(self, tag):
        if tag == "div":
            if self.active and self.active[-1][0] == self.depth:
                self.active.pop()
            self.depth -= 1


def source_matches(href, declaration):
    source = urlparse(href)
    pieces = unquote(source.path).split("/blob/", 1)
    span = re.fullmatch(r"L([1-9][0-9]*)(?:-L([1-9][0-9]*))?", source.fragment)
    return (source.scheme == "https" and source.netloc == "github.com" and len(pieces) == 2
            and not source.query and pieces[0] in {"/DakeBU/Quantum-Computing-Block-Encoding",
                                                  "/DakeBU/QuantumComputinglib-QuantumComputingBench"}
            and pieces[1] == COMMIT + "/" + declaration["source"] and span is not None
            and int(span[1]) <= declaration["line"] <= int(span[2] or span[1]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, type=Path)
    parser.add_argument("--blueprint", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    root, blueprint = args.root.resolve(), args.blueprint.resolve()
    out = args.output.resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists():
        raise ValueError("Preserve previous observations; use a new output")
    catalog_raw = (root / "web/library/declarations.json").read_bytes()
    preparation_raw = (root / "benchmarks/quantumcomputingbench/manifests/runtime-lean433-v1/preparation-002.json").read_bytes()
    preparation = json.loads(preparation_raw)
    qa = {n["id"] for n in preparation["graph_crosswalk"]["qa_nodes"]}
    pages, hashes, rows, failures = {}, {}, [], []
    for declaration in json.loads(catalog_raw)["declarations"]:
        target = urlparse(declaration["blueprintUrl"])
        prefix = "../blueprint/html-multi/"
        if not target.path.startswith(prefix):
            raise ValueError("Unknown Blueprint path grammar")
        relative = unquote(target.path.removeprefix(prefix))
        path = (blueprint / relative / "index.html").resolve()
        if not path.is_relative_to(blueprint):
            raise ValueError("External Blueprint target")
        if relative not in pages:
            raw = path.read_bytes()
            pages[relative], hashes[relative + "index.html"] = Page(raw), sha(raw)
        page = pages[relative]
        name = declaration["fullName"]
        links = sorted(page.sources.get(name, []))
        matched = [href for href in links if source_matches(href, declaration)]
        ok = unquote(target.fragment) in page.ids and len(matched) == 1
        row = {"declaration": name, "qa_referenced": "declaration:" + name in qa,
               "blueprint_url": declaration["blueprintUrl"], "fragment_exists": unquote(target.fragment) in page.ids,
               "declaration_local_source_links": links, "exact_current_source_link": matched,
               "source": declaration["source"], "line": declaration["line"], "passed": ok}
        rows.append(row)
        if not ok:
            failures.append(name)
    declaration_ids = {"declaration:" + r["declaration"] for r in rows}
    absent_qa_declarations = sorted(i for i in qa if i.startswith("declaration:") and i not in declaration_ids)
    report = {"schema_version": "qcb.rendered_blueprint_association_observation.v1",
              "status": "PASS" if not failures and not absent_qa_declarations else "FAIL",
              "runtime_source_commit": COMMIT,
              "preparation_digest": preparation["runtime_association_digest"],
              "preparation_raw_sha256": sha(preparation_raw), "catalog_raw_sha256": sha(catalog_raw),
              "helper_raw_sha256": sha(Path(__file__).read_bytes()), "pages_sha256_raw": hashes,
              "declarations_checked": len(rows), "qa_declarations_checked": sum(r["qa_referenced"] for r in rows),
              "qa_nondeclaration_ids_outside_this_probe": sorted(qa - declaration_ids),
              "absent_qa_declarations": absent_qa_declarations, "failures": failures, "results": rows,
              "limitations": ["Read-only actual generated HTML inspection, not visual browser review",
                              "Declaration fragments/source links only; unified-site graph/module/navigation links remain separate",
                              "No mathematical equivalence, QA admission, scientific or deployment success"]}
    with out.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(json.dumps(report, ensure_ascii=False, sort_keys=True, indent=2) + "\n")
    print(json.dumps({k: report[k] for k in ("status", "declarations_checked", "qa_declarations_checked")}
                     | {"failure_count": len(failures), "absent_qa_declarations": len(absent_qa_declarations)}))
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
