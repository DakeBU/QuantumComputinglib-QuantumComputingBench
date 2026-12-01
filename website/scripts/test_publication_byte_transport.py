"""Exercise real Git checkout transport without changing the trusted checker."""
from __future__ import annotations

import ast
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from website.scripts import check_research_publications as publication_gate
from website.scripts.check_research_publications import binding_digest, validate_record


ROOT = Path(__file__).resolve().parents[2]
C25_CHECKER_COMMIT = "9445dd2f19f10f6026fc16947248a3ccc772c43b"
C25_CHECKER_BLOB = "fa590755db7a97e3c882cbfcb0792189aa47fdcc"
C25_CHECKER_SHA256 = "f8f6d7232376b5bc19a480b7e0ef549a5fafa8d66017e07482f7e6999962f8ad"


class PublicationByteTransportTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="publication-transport-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / "source"
        self.root.mkdir()
        self.record = {"module": "QuantumBlockEncoding/ThinLQ.lean",
                       "lesson_path": "docs/lessons/pilot.md", "source_id": "pilot"}
        self.files = {
            ".gitattributes": (ROOT / ".gitattributes").read_bytes(),
            "QuantumBlockEncoding/ThinLQ.lean": b"-- fixture, not a certificate\n",
            "QuantumBlockEncoding/Nested/Helper.lean": b"-- ambient nested\n",
            "ABEISTests/Nested/Helper.lean": b"-- ambient test\n",
            "lean-toolchain": b"leanprover/lean4:v4.33.0\n",
            "lake-manifest.json": b"{}\n",
            "lakefile.lean": b"-- mixed frozen configuration fixture\r\nimport Lake\n",
            "website/scripts/check_research_publications.py":
                b"# transport fixture, not the real verifier\r\n",
            "docs/lessons/pilot.md": b"Local fixture.\n",
            # A historical independently hashed packet must stay CRLF.
            "reviews/publication/historical/evidence.json": b'{"prior": true}\r\n',
            "reviews/publication/new/evidence.json": b'{"fresh": true}\n',
            "experiments/hermite-polynomial/precision/frozen.lean":
                b"-- frozen experimental fixture, not a certificate\r\n",
            "experiments/hermite-polynomial/precision/result.json":
                b'{"historical": true}\r\n',
            "failure-memory/frozen.json": b'{"historicalFailure": true}\r\n',
            "reports/lean-433-migration/fixture.json":
                b'{"fixture": "not an acceptance record"}\r\n',
            "reports/lean-433-migration/fixture-context.md":
                b"Frozen explanatory context fixture.\r\n",
            "website/research/sources.json": json.dumps({"sources": [
                {"id": "pilot", "status": "primary-text-checked"}]}).encode(),
        }
        for name, data in self.files.items():
            target = self.root / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
        self.git(self.root, "init", "-q")
        self.git(self.root, "config", "core.autocrlf", "true")
        self.git(self.root, "add", ".")
        self.git(self.root, "-c", "user.name=Transport fixture",
                 "-c", "user.email=fixture@example.invalid", "commit", "-qm", "fixture")

    @staticmethod
    def git(root, *args):
        return subprocess.run(["git", *args], cwd=root, check=True,
                              capture_output=True).stdout

    def test_actual_git_checkouts_keep_bound_and_review_bytes(self):
        expected = binding_digest(self.root, self.record)
        for autocrlf in ("true", "false", "input"):
            with self.subTest(autocrlf=autocrlf):
                dest = Path(self.temp.name) / ("checkout-" + autocrlf)
                self.git(Path(self.temp.name), "clone", "-q", "--no-checkout",
                         str(self.root), str(dest))
                self.git(dest, "config", "core.autocrlf", autocrlf)
                self.git(dest, "checkout", "-q", "HEAD")
                self.assertEqual(expected, binding_digest(dest, self.record))
                for name, data in self.files.items():
                    if name.startswith(("QuantumBlockEncoding/", "ABEISTests/",
                                        "docs/lessons/", "reviews/publication/",
                                        "experiments/", "failure-memory/",
                                        "reports/lean-433-migration/")) or name in (
                                            "lean-toolchain", "lake-manifest.json",
                                            "lakefile.lean",
                                            "website/scripts/check_research_publications.py"):
                        self.assertEqual(data, (dest / name).read_bytes(), name)

    def test_raw_checker_still_rejects_ambient_byte_drift(self):
        expected = binding_digest(self.root, self.record)
        ambient = self.root / "ABEISTests/Nested/Helper.lean"
        ambient.write_bytes(ambient.read_bytes().replace(b"\n", b"\r\n"))
        self.assertNotEqual(expected, binding_digest(self.root, self.record))

    def test_missing_bound_file_still_fails_closed(self):
        (self.root / "lean-toolchain").unlink()
        with self.assertRaises(ValueError):
            binding_digest(self.root, self.record)

    def c25_checker_bytes(self):
        """Replay the actual C25 checker, not the later maintenance dispatcher."""
        import hashlib
        name = "website/scripts/check_research_publications.py"
        obj = C25_CHECKER_COMMIT + ":" + name
        self.assertEqual(self.git(ROOT, "rev-parse", obj).decode().strip(),
                         C25_CHECKER_BLOB)
        raw = self.git(ROOT, "show", obj)
        self.assertEqual(hashlib.sha256(raw).hexdigest(), C25_CHECKER_SHA256)
        return raw

    def test_historical_c25_runtime_inputs_keep_original_raw_bytes(self):
        """Keep immutable C25 evidence separate from current checker admission."""
        packet = ROOT / "reviews/publication/finite-real-tensor-train/final-review-inputs-c25.json"
        self.assertTrue(packet.is_file())
        frozen = json.loads(packet.read_text(encoding="utf-8"))["input_sha256"]
        names = ("lakefile.lean", "website/scripts/check_research_publications.py",
                 "reports/lean-433-migration/c25-cf77-context.md")
        import hashlib
        before = {name: (ROOT / name).read_bytes() for name in names}
        historical = dict(before)
        historical[names[1]] = self.c25_checker_bytes()
        self.assertNotEqual(before[names[1]], historical[names[1]],
                            "the independently reviewed maintenance dispatcher is a successor")
        self.assertEqual(frozen[names[1]], C25_CHECKER_SHA256)
        for name, raw in historical.items():
            self.assertEqual(hashlib.sha256(raw).hexdigest(), frozen[name])
        projection = Path(self.temp.name) / "actual-runtime-projection"
        projection.mkdir()
        files = {".gitattributes": (ROOT / ".gitattributes").read_bytes(), **historical}
        for name, raw in files.items():
            target = projection / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(raw)
        self.git(projection, "init", "-q")
        self.git(projection, "config", "core.autocrlf", "true")
        self.git(projection, "add", ".")
        self.git(projection, "-c", "user.name=Transport fixture",
                 "-c", "user.email=fixture@example.invalid", "commit", "-qm", "runtime projection")
        for autocrlf in ("true", "false", "input"):
            with self.subTest(runtime_autocrlf=autocrlf):
                dest = Path(self.temp.name) / ("runtime-" + autocrlf)
                self.git(Path(self.temp.name), "clone", "-q", "--no-checkout", str(projection), str(dest))
                self.git(dest, "config", "core.autocrlf", autocrlf)
                self.git(dest, "checkout", "-q", "HEAD")
                for name, raw in historical.items():
                    self.assertEqual(raw, (dest / name).read_bytes(), name)
        for name, raw in before.items():
            self.assertEqual(raw, (ROOT / name).read_bytes())

    def test_current_dispatcher_preserves_ordinary_policy_and_exact_maintenance_lane(self):
        """Historical replay never accepts the current production checker for free."""
        historical = ast.parse(self.c25_checker_bytes())
        current = ast.parse((ROOT / "website/scripts/check_research_publications.py").read_bytes())
        def functions(tree):
            return {node.name: ast.dump(node, include_attributes=False)
                    for node in tree.body if isinstance(node, ast.FunctionDef)}
        old_functions, new_functions = functions(historical), functions(current)
        for name in ("local_file", "load", "changed_modules", "binding_digest", "validate_record"):
            self.assertEqual(old_functions[name], new_functions[name], name)

        registry = publication_gate.load(ROOT, "website/research/publications.json")
        ordinary = registry["records"]
        maintenance = registry["maintenance_records"]
        self.assertEqual((len(ordinary), len(maintenance)), (50, 1))
        self.assertEqual(maintenance[0]["case"]["module"], "QuantumBlockEncoding/RobinMatrix.lean")
        changed = sorted([row["module"] for row in ordinary] +
                         [row["case"]["module"] for row in maintenance])
        # Control only diff selection so this remains meaningful after merge.
        # Both validators, all current evidence/files and Git baseline checks run.
        with patch.object(publication_gate, "changed_modules", return_value=changed):
            result = publication_gate.check(ROOT, "CONTROLLED_CURRENT_REGISTRY_SELECTION")
        self.assertEqual(result["accepted_module_packets"], 51)
        self.assertEqual(result["source_assimilated_module_packets"], 50)
        self.assertEqual(result["compatibility_maintenance_module_packets"], 1)
        self.assertIs(result["natural_language_equivalence_proved"], False)
        inventory = {row["fullName"]: row for row in json.loads(
            (ROOT / "web/library/declarations.json").read_bytes())["declarations"]}
        attempted_ordinary_robin = dict(ordinary[0], module=maintenance[0]["case"]["module"],
                                       declarations=maintenance[0]["declarations"])
        with self.assertRaisesRegex(ValueError, "unfinished/experimental source"):
            validate_record(ROOT, attempted_ordinary_robin, inventory)

    def test_current_thin_lq_frozen_context_round_trip(self):
        """Check the actual complete bound tree, not only the small fixture."""
        candidate = ROOT / "reviews/publication/thin-lq-lf/publication-candidate.json"
        self.assertTrue(candidate.is_file(), "required ThinLQ LF pilot is missing")
        frozen = json.loads(candidate.read_text(encoding="utf-8"))
        records = json.loads((ROOT / "website/research/publications.json").read_bytes())["records"]
        selected = [row for row in records if row["module"] == frozen["module"]]
        self.assertEqual(len(selected), 1, "one current reviewed ThinLQ record is required")
        record = selected[0]
        for key in ("module", "source_id", "source_statement", "source_anchor", "lesson_path",
                    "declarations", "obligation_map", "assumption_deltas", "graph_contribution",
                    "formalizer", "residual_boundary"):
            self.assertEqual(record[key], frozen[key], key)
        inventory = {row["fullName"]: row for row in json.loads(
            (ROOT / "web/library/declarations.json").read_bytes())["declarations"]}
        # Select an actually reviewed current record, never rehash an old one.
        validate_record(ROOT, record, inventory)
        expected = binding_digest(ROOT, record)
        self.assertEqual(record["binding_sha256"], expected)
        names = {".gitattributes", record["module"], record["lesson_path"],
                 "lean-toolchain", "lake-manifest.json", "website/research/sources.json"}
        for directory in ("QuantumBlockEncoding", "ABEISTests"):
            names.update(p.relative_to(ROOT).as_posix()
                         for p in (ROOT / directory).rglob("*.lean"))
        # Preserve genuine historical and newly exported packets alike.
        names.update(p.relative_to(ROOT).as_posix() for p in
                     (ROOT / "reviews/publication/thin-lq").glob("*.json"))
        names.update(p.relative_to(ROOT).as_posix() for p in
                     (ROOT / "reviews/publication/thin-lq-lf").glob("*.json"))
        for key in ("decoder_evidence", "reviewer_evidence"):
            names.add(record[key])
            role = json.loads((ROOT / record[key]).read_bytes())
            names.update((role["packet_path"], role["artifact_path"]))
        projection = Path(self.temp.name) / "current-projection"
        projection.mkdir()
        before = {name: (ROOT / name).read_bytes() for name in names}
        for name, data in before.items():
            target = projection / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
        self.git(projection, "init", "-q")
        self.git(projection, "config", "core.autocrlf", "true")
        self.git(projection, "add", ".")
        self.git(projection, "-c", "user.name=Transport fixture",
                 "-c", "user.email=fixture@example.invalid", "commit", "-qm", "projection")
        for autocrlf in ("true", "false", "input"):
            with self.subTest(current_autocrlf=autocrlf):
                dest = Path(self.temp.name) / ("current-" + autocrlf)
                self.git(Path(self.temp.name), "clone", "-q", "--no-checkout",
                         str(projection), str(dest))
                self.git(dest, "config", "core.autocrlf", autocrlf)
                self.git(dest, "checkout", "-q", "HEAD")
                self.assertEqual(expected, binding_digest(dest, record))
                validate_record(dest, record, inventory)
                for name in names:
                    if name.startswith("reviews/publication/"):
                        self.assertEqual(before[name], (dest / name).read_bytes(), name)
        for name, data in before.items():
            self.assertEqual(data, (ROOT / name).read_bytes(),
                             "live frozen context changed during test: " + name)

    def test_original_thin_lq_frozen_epoch_remains_replayable_without_rehash(self):
        """Replay immutable predecessor bytes, not a projection of the new tree."""
        import hashlib
        import zipfile
        fixture = ROOT / "reviews/publication/paired-kernel-c46/thin-lq-original-bound-epoch-c47.zip"
        self.assertEqual(hashlib.sha256(fixture.read_bytes()).hexdigest(),
                         "ac8cccd9520498ebaa5efd2be6a31517d8fad49ec17ba0f99768494a194d1b03")
        dest = Path(self.temp.name) / "original-thin-lq-epoch"
        dest.mkdir()
        with zipfile.ZipFile(fixture) as archive:
            for name in archive.namelist():
                target = dest / name
                self.assertTrue(target.resolve().is_relative_to(dest.resolve()))
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(archive.read(name))
        candidate = "reviews/publication/thin-lq-lf/publication-candidate.json"
        self.assertEqual((ROOT / candidate).read_bytes(), (dest / candidate).read_bytes())
        frozen = json.loads((dest / candidate).read_bytes())
        self.assertEqual(frozen["binding_sha256"], binding_digest(dest, frozen))
        # The kernel proof successor must not make the historical packet fresh.
        self.assertNotEqual(frozen["binding_sha256"], binding_digest(ROOT, frozen))


if __name__ == "__main__":
    unittest.main()
