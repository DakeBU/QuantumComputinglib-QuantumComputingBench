"""Resolve the authored intake routes against the offline pinned inventory, not a floating main."""
import json
from pathlib import Path, PurePosixPath
import unittest

from intake import safe_source_path

ROOT = Path(__file__).resolve().parents[2]
RECORD = ROOT / "research-wiki/anthropic-lattices-2026-intake.json"
MANIFEST = ROOT / "research-wiki/external-lean-libraries/anthropic-lattices/source-manifest.json"


def unresolved(paths, files):
    directories = {str(p) for f in files for p in PurePosixPath(f).parents}
    entries = files | directories
    return [p for p in paths if safe_source_path(p) not in entries]


class ClusterPathTests(unittest.TestCase):
    def test_all_recorded_clusters_have_real_paths_in_the_same_pin(self):
        record = json.loads(RECORD.read_bytes())
        manifest = json.loads(MANIFEST.read_bytes())
        for key in ("repository", "commit"):
            self.assertEqual(record["upstream"][key], manifest[key])
        self.assertEqual(record["upstream"]["scope"].removesuffix("/"), manifest["scope"])
        self.assertEqual(ROOT / record["upstream"]["inventory"], MANIFEST)
        files = {row["path"] for row in manifest["files"]}
        paths = [p for cluster in record["clusters"] for p in cluster["paths"]]
        self.assertTrue(paths)
        self.assertEqual(unresolved(paths, files), [])
        for cluster in record["clusters"]:
            with self.subTest(cluster=cluster["id"]):
                self.assertTrue(cluster["paths"])
                if cluster["class"] == "adapter-backed":
                    owner = PurePosixPath(cluster["candidate"])
                    self.assertEqual(owner.parts[0], "QuantumBlockEncoding")
                    self.assertNotIn("..", owner.parts)
                    self.assertEqual(owner.suffix, ".lean")
                    self.assertTrue((ROOT / owner).is_file())  # existence only, not proof admission
                for anchor in cluster.get("source_anchors", []):
                    self.assertIn(".", anchor, "expected the upstream namespace, not a bare basename")

    def test_a_module_stem_is_not_a_directory_and_another_fixed_file_is_not_a_match(self):
        files = {"lattices/PaperDefs/P02.lean", "lattices/proof/QL/Quantum/Built/Prepare/Fixed.lean"}
        bad = ["lattices/PaperDefs/P02", "lattices/proof/QL/Ket/Method/Fixed.lean"]
        self.assertEqual(unresolved([*bad, "lattices/PaperDefs", *sorted(files)], files), bad)


if __name__ == "__main__":
    unittest.main()
