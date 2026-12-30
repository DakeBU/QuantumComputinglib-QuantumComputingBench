"""Synthetic provenance failures only. No history, proposal files or Git repository needed."""
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

from reconcile import digest
import review_sources as sources


def raw(obj):
    return json.dumps(obj).encode()


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        self.contract = dict(question="Example", assumptions=[], conventions=[], split="sample",
                             graph_version="snapshot", family="family", source_refs=[],
                             target_nodes=["node"], supporting_nodes=[])
        self.rubric = dict(reference_answer="Synthetic", rubric=[dict(id="part", criterion="Example")])
        self.core = dict(self.contract, core_id="core", **self.rubric)
        self.history = dict(catalog=dict(snapshot_id="snapshot", catalog_hash="catalog"),
                            graph_reference=dict(digest="graph", source="graph.json"),
                            items={"core": dict(item=self.core, original_item_digest=digest(self.core),
                                                projection_digest=digest(self.core),
                                                contract_hash=digest(self.contract))})
        self.item = dict(core_id="core", role="core", item_digest=digest(self.core),
                         split="sample", family="family", contract_hash=digest(self.contract))
        self.binding = dict(core_id="core", split="sample", contract_hash=digest(self.contract))
        self.checkout = Mock()

    def resolve(self):
        return sources.resolve(self.binding, self.item, self.checkout, self.history)

    def proposal(self, role="candidate"):
        track = "structured-graph" if role == "diagnostic" else "non-lean"
        self.item.update(role=role, proposal_id="mock", core_id="candidate:mock")
        del self.binding["core_id"]
        self.binding.update(proposal=f"benchmarks/quantumcomputingbench/tracks/{track}/proposals/mock.json",
                            proposal_blob="1" * 40)
        return dict(proposal_id="mock", core_id="candidate:mock", slot="example", snapshot_id="snapshot",
                    track="non-lean", split="sample", family="family", contract_hash=digest(self.contract))

    def test_exact_core(self):
        self.assertEqual(self.resolve(), {"part"})
        self.binding["item_digest"] = self.item["item_digest"]
        self.assertEqual(self.resolve(), {"part"})
        self.binding["item_digest"] = "stale"
        self.assertRaises(ValueError, self.resolve)
        del self.binding["item_digest"]
        self.core["reference_answer"] = "changed"
        self.assertRaises(ValueError, self.resolve)

    def test_workbook(self):
        row = self.proposal()
        body = dict(self.contract, **self.rubric, core_id=row["core_id"], slot=row["slot"],
                    snapshot_id="snapshot", proposal_id="mock")
        self.item.update(item_digest=digest(body), workbook_review={"payload_path": "payload.json"})
        row.update(payload_path="payload.json", proposed_contract=self.contract, item_digest=digest(body))
        self.binding.update(reference="payload.json", reference_blob="2" * 40)
        self.checkout.read.side_effect = lambda name, oid: raw(body if name == "payload.json" else row)
        self.assertEqual(self.resolve(), {"part"})
        self.binding["reference"] = "./payload.json"
        self.assertRaises(ValueError, self.resolve)
        self.binding["reference"] = "payload.json"
        body["rubric"][0]["id"] = "changed"
        self.assertRaises(ValueError, self.resolve)

    def test_inline(self):
        row = self.proposal()
        payload = dict(proposed_contract=self.contract, step_nodes=[["node"]],
                       reference={"steps": [dict(criterion="mock", derivation="synthetic")]})
        self.item["item_digest"] = digest(payload)
        row.update(payload, item_digest=digest(payload))
        self.checkout.read.return_value = raw(row)
        self.assertEqual(self.resolve(), {"reference.steps[0]"})
        self.binding["proposal"] = "../" + self.binding["proposal"]
        self.assertRaises(ValueError, self.resolve)
        self.checkout.read.assert_called_once()

    def test_diagnostic(self):
        row = self.proposal("diagnostic")
        row.update(problem=self.contract, semantic_steps=[{}], reference=dict(rubric=["mock"], solution="mock"))
        self.checkout.read.return_value = raw(row)
        self.assertEqual(self.resolve(), {"reference.rubric[0]"})
        self.binding["reference"] = self.binding["proposal"]
        self.assertRaises(ValueError, self.resolve)

    def test_unclear_or_missing_ids(self):
        self.rubric["rubric"].append(dict(id="part", criterion="duplicate"))
        self.assertRaises(ValueError, sources.fragments, self.rubric, "workbook")
        for value in ("", "  ", " extra ", None):
            self.rubric["rubric"][1]["id"] = value
            self.assertRaises(ValueError, sources.fragments, self.rubric, "core")

    def test_target_only(self):
        # Isolate the extra checks after structural coverage, which has its own test suite.
        packet = dict.fromkeys(sources.PACKET_FIELDS)
        edge = dict.fromkeys(sources.EDGE_FIELDS)
        edge.update(source="left", target="right", fragments=["part"])
        packet.update(main="base", source_commit="revision", new_admissions=0, graph_digest="graph",
                      sources={"left": {}, "right": self.binding}, comparisons=[edge])
        plan = dict(self.history["catalog"], index={"left": {}, "right": self.item})
        args = (plan, [packet], self.history, "catalog.json", None)
        with patch.object(sources, "coverage", return_value={}), patch.object(sources, "Checkout"), \
             patch.object(sources, "resolve", side_effect=lambda b, *_: {"part"} if b else {"other"}):
            self.assertEqual(sources.verify(*args)["endpoint_bindings"], 2)
            for ref in ("other", "PART", "part ", "part[0]", "reference.steps[1]"):
                edge["fragments"] = [ref]
                self.assertRaises(ValueError, sources.verify, *args)
            packet["graph_digest"] = "unbound"
            edge["fragments"] = ["part"]
            self.assertRaises(ValueError, sources.verify, *args)

    def test_untrusted_json(self):
        for data in (b'{"a":{"b":1,"b":2}}', b'{"a":NaN}', b'"\xff"'):
            self.assertRaises(ValueError, sources.decode, data)
        self.assertRaises(ValueError, sources.audit, [])

    def test_linked_packet(self):
        with TemporaryDirectory() as folder, patch.object(sources, "decode") as decoder:
            sample = Path(folder) / "packet"
            sample.write_text("{}")
            link = Path(folder) / "link"
            try:
                link.symlink_to(sample)
            except (NotImplementedError, OSError):
                self.skipTest("symlinks unavailable")
            self.assertRaises(ValueError, sources.audit, [link])
            decoder.assert_not_called()

    def test_exact_blob(self):
        oid = "a" * 40
        with TemporaryDirectory() as folder, patch.object(sources.Checkout, "git") as git:
            root = Path(folder).resolve()
            path = root / "sample"
            path.write_bytes(b"bytes")
            git.side_effect = [b"commit\n", b"commit\n", b"", b"",
                               f"100644 blob {oid}\tsample\0".encode(), b"bytes"]
            checkout = sources.Checkout(root, "b" * 40, "c" * 40)
            self.assertEqual(checkout.read("sample", oid), b"bytes")
            self.assertRaises(ValueError, checkout.read, "sample", "d" * 40)
            self.assertRaises(ValueError, checkout.read, "./sample")
            self.assertRaises(ValueError, checkout.read, "../sample")
            self.assertRaises(ValueError, checkout.read, str(path))
            path.write_bytes(b"changed")
            git.side_effect = [f"100644 blob {oid}\tsample\0".encode(), b"bytes"]
            checkout.files.clear()
            self.assertRaises(ValueError, checkout.read, "sample", oid)

    def test_local_commits(self):
        with patch.object(sources.Checkout, "git") as git:
            self.assertRaises(ValueError, sources.Checkout, None, "--option", "c" * 40)
            git.assert_not_called()
            git.return_value = b"tag\n"
            self.assertRaises(ValueError, sources.Checkout, None, "b" * 40, "c" * 40)
            git.side_effect = [b"commit\n", b"commit\n", subprocess.CalledProcessError(1, "git")]
            self.assertRaises(subprocess.CalledProcessError, sources.Checkout, None, "b" * 40, "c" * 40)


if __name__ == "__main__":
    unittest.main()
