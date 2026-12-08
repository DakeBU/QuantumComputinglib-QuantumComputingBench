"""Unchanged historical PURE site producers on actual validated observations.

No loader policy is mirrored. No rendering, compiler, models or private bank.
Raw runtime/workbook download bytes remain private; only safe JSON projections
and exact download identities/source locators are eligible for public copying.
"""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys

SPEC = importlib.util.spec_from_file_location("historical_supplement_export", Path(__file__).with_name("export_historical_supplements.py"))
e = importlib.util.module_from_spec(SPEC); SPEC.loader.exec_module(e)


def run(root, observation, output):
    root, observation, output = (Path(p).resolve() for p in (root, observation, output))
    e.require(not output.is_relative_to(root), "private output must stay outside historical checkout")
    output.mkdir(parents=True, exist_ok=False)
    sys.dont_write_bytecode = True
    os.environ["GIT_NO_LAZY_FETCH"] = "1"; os.environ["GIT_OPTIONAL_LOCKS"] = "0"
    real_popen = subprocess.Popen
    commands = []
    class ReadOnlyPopen(real_popen):
        def __init__(self, argv, *args, **kwargs):
            e.validate_git_read(argv)
            commands.append([str(a).replace(str(root), "<historical-checkout>").replace(root.as_posix(), "<historical-checkout>") for a in argv])
            super().__init__(argv, *args, **kwargs)
    subprocess.Popen = ReadOnlyPopen
    receipt = {"schema_version": "qcb.historical_site_payload_observation.v1", "status": "STARTED",
        "historical_source_commit": e.HEAD, "current_runtime_admitted": False,
        "Lean_executed": False, "model_calls": 0, "private_assessment_loaded": False,
        "source_observation_receipt_sha256_raw": e.sha((observation / "receipt.json").read_bytes()),
        "helper_sha256_raw": e.sha(Path(__file__).read_bytes()), "files": {}}
    try:
        e.verify_observation(observation)
        inventory = json.loads((observation / "source-inventory.json").read_bytes())
        def same_sources():
            e.require(all(e.sha((root / path).read_bytes()) == record["sha256_raw"] for path, record in inventory.items()),
                      "historical source byte drift")
        same_sources()
        e.require(subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip() == e.HEAD,
                  "wrong historical checkout HEAD")
        sys.path[:0] = [str(root), str(root / "website/scripts"), str(root / "benchmarks/quantumcomputingbench/src"),
                        str(root / "benchmarks/quantumcomputingbench/scripts")]
        from website.scripts.qcb_assessment_reader import publication_record, training_package
        from website.scripts.qcb_lean_qa_reader import _artifacts
        from qcb_assessment_training import apply_profile, core_bindings
        from qcb_bench_runtime import build_registry, write_downloads as runtime_downloads
        from qcb_nonlean_workbook import write_downloads as workbook_downloads
        from website.scripts.qcb_lean_downloads import expected_downloads
        def raw(name):
            return json.loads((observation / ("private/" + name + ".json")).read_bytes())
        # Canonical-sort serialization loses object insertion order. The old
        # exporter embeds unsorted JSON as message CONTENT, so actual in-memory
        # constructor order must be observed, not guessed from canonical hashes.
        registry = build_registry(); downloads = expected_downloads()
        e.require(e.digest(registry) == e.digest(raw("runtime-v4"))
                  and e.digest(downloads) == e.digest(raw("v4-lean-downloads")),
                  "fresh historical producer differs from prior canonical observation")
        key_order = {}
        def orders(value, pointer=""):
            if isinstance(value, dict):
                key_order[pointer] = list(value)
                for key, child in value.items():
                    orders(child, pointer + "/" + e.pointer_part(key))
            elif isinstance(value, list):
                for i, child in enumerate(value):
                    orders(child, pointer + "/" + str(i))
        orders(registry)
        baseline = training_package(registry, downloads["train-references.json"], e.HEAD)
        profiles = raw("family-holdout-profile")["profile_registry"]
        v5 = raw("v5-companion")
        values = {"assessment-v2-publication": publication_record(raw("assessment-v2"), e.HEAD),
            "assessment-v3-publication": publication_record(raw("assessment-v3"), e.HEAD),
            "assessment-site-baseline": baseline,
            "assessment-site-family-holdout": apply_profile(baseline, core_bindings(registry), profiles["profile"]),
            "v5-companion-artifacts": _artifacts(v5[0], v5[2])}
        projections = {name: e.project_public(value, assessment=name.startswith("assessment-v")) for name, value in values.items()}
        for name, value in values.items():
            receipt["files"]["private/" + name + ".json"] = e.write(output / ("private/" + name + ".json"), value)
        runtime_downloads(output / "private/runtime-downloads", registry)
        workbook_downloads(output / "private/workbook-downloads", raw("workbook")["workbook"])
        download_index = {}
        for group in ("runtime-downloads", "workbook-downloads"):
            files = {}
            for path in sorted((output / "private" / group).iterdir()):
                data = path.read_bytes()
                if path.suffix == ".json":
                    e.project_public(json.loads(data))
                elif path.suffix == ".jsonl":
                    e.project_public([json.loads(row) for row in data.splitlines() if row.strip()])
                else:
                    e.require(group == "workbook-downloads" and path.name == "geometry-practice.pdf",
                              "unknown binary download is forbidden")
                    # Resolve the exact already-public source by RAW digest, not
                    # an assumed package spelling. No PDF text is republished.
                    candidates = [p for p, record in inventory.items() if p.endswith("questions-print.pdf")
                                  and record["sha256_raw"] == e.sha(data)]
                    e.require(len(candidates) == 1, "binary download lacks exact pinned public source")
                    source = candidates[0]
                files[path.name] = {"sha256_raw": e.sha(data), "bytes": len(data)}
                if path.suffix == ".pdf":
                    files[path.name]["pinned_public_source"] = source
                receipt["files"][path.relative_to(output).as_posix()] = e.sha(data)
            download_index[group] = files
        same_sources()
        for name, value in projections.items():
            receipt["files"]["public/" + name + ".json"] = e.write(output / ("public/" + name + ".json"), value)
        receipt["files"]["download-index.json"] = e.write(output / "download-index.json", download_index)
        receipt["files"]["registry-key-order.json"] = e.write(output / "registry-key-order.json", key_order)
        receipt["pipeline_sources"] = {p: inventory[p] for p in (
            "website/scripts/qcb_assessment_reader.py", "website/scripts/qcb_lean_qa_reader.py",
            "benchmarks/quantumcomputingbench/src/qcb_assessment_training.py",
            "benchmarks/quantumcomputingbench/src/qcb_bench_runtime.py",
            "benchmarks/quantumcomputingbench/src/qcb_nonlean_workbook.py")}
        receipt["actual_calls"] = ["build_registry(); expected_downloads() actual old constructors, canonical identities compared to original observation",
            "publication_record(v2/v3, historical HEAD)", "training_package(actual v4 registry,train references,historical HEAD)",
            "apply_profile(actual site baseline,core bindings,original family profile)", "_artifacts(actual v5 manifest,training)",
            "qcb_bench_runtime.write_downloads(explicit registry)", "qcb_nonlean_workbook.write_downloads(explicit workbook)"]
        receipt["historical_sources_unchanged_before_after"] = True
        receipt["status"] = "HISTORICAL_SITE_PAYLOADS_EXPORTED_NOT_CURRENT_QUALIFICATION"
    except Exception as error:
        receipt["status"] = "HISTORICAL_SITE_PAYLOAD_EXPORT_FAILED"
        receipt["error_type"] = type(error).__name__; receipt["error_message_sha256"] = e.sha(str(error).encode())
        e.write(output / "private/failure.json", {"type": type(error).__name__, "message": str(error)})
    finally:
        receipt["files"]["commands.json"] = e.write(output / "commands.json", commands)
        subprocess.Popen = real_popen
        e.write(output / "receipt.json", receipt)
    print(json.dumps({"status": receipt["status"], "current_runtime_admitted": False}))
    return 0 if receipt["status"] == "HISTORICAL_SITE_PAYLOADS_EXPORTED_NOT_CURRENT_QUALIFICATION" else 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("root", "observation", "output"):
        parser.add_argument("--" + key, required=True, type=Path)
    args = parser.parse_args()
    raise SystemExit(run(args.root, args.observation, args.output))
