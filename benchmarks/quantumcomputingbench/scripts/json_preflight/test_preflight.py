"""Synthetic documents only. Run via unittest discovery in this directory."""
from io import BytesIO
import json
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

import preflight


class PreflightTests(unittest.TestCase):
    def reject(self, data, reason, **kwargs):
        with self.assertRaises(preflight.Invalid) as exc:
            preflight.inspect_stream(BytesIO(data), **kwargs)
        self.assertEqual(str(exc.exception), reason)

    def test_key_collisions_in_any_object(self):
        for key in ('"unit"', r'"un\u0069t"', r'"\u0075nit"'):
            for a in (1, 2):
                for b in (1, 2):
                    s = '[{"unit":0},{"inner":{"unit":%d,%s:%d}}]' % (a, key, b)
                    self.reject(s.encode(), "duplicate_key")

    def test_independent_objects_keep_distinct_fields(self):
        data = '{"unit":"λ","Unit":1}\n{"unit":0}\n'.encode()
        self.assertEqual(preflight.inspect_stream(BytesIO(data), lines=True),
                         {"passed": True, "documents": 2, "embedded_documents": 0})

    def test_plain_text_and_embedded_json_are_distinct(self):
        blob = r'{"k":1,"\u006b":2}'
        for payload in (blob, "```json\n" + blob + "\n```", "```\n" + blob + "\n```"):
            outer = json.dumps({"rows": [{"text": payload}]}).encode()
            self.assertTrue(preflight.inspect_stream(BytesIO(outer))["passed"])
            self.reject(outer, "duplicate_key", embedded="text")

    def test_embedded_fences_and_json_whitespace(self):
        def document(text):
            return json.dumps({"chunk": text}).encode()
        for raw in ("```jsontrue```", "```{}```", "```json\n[]```", "```yaml\n[]\n```"):
            self.reject(document(raw), "invalid_fence", embedded="chunk")
        for space in ("\u00a0", "\f"):
            self.reject(document(space + "{}" + space), "invalid_json", embedded="chunk")
        valid = document("\t```json\r\n{}\r\n```\n")
        self.assertEqual(preflight.inspect_stream(BytesIO(valid), embedded="chunk")["embedded_documents"], 1)

    def test_all_embedded_occurrences_are_checked(self):
        good = b'[{"text":"[]"},{"nested":{"text":"{}"}}]'
        passed = preflight.inspect_stream(BytesIO(good), embedded="text")
        self.assertEqual(passed["embedded_documents"], 2)
        for raw, code in [(b'{"text":false}', "embedded_not_text"),
                          (b'{"text":"bad"}', "invalid_json"),
                          (b'{"other":true}', "embedded_field_missing")]:
            self.reject(good + b"\n" + raw, code, embedded="text", lines=True)

    def test_unicode_and_number_boundaries(self):
        for data in (b"NaN", b"Infinity", b"-Infinity", b"1e400"):
            self.reject(b'{"v":[' + data + b']}', "non_finite")
        self.reject(b'"\xff"', "invalid_utf8")
        self.reject(rb'{"\ud800":1}', "invalid_unicode")
        self.reject(rb'{"v":"\udfff"}', "invalid_unicode")
        self.assertTrue(preflight.inspect_stream(BytesIO(rb'"\ud834\udd1e"'))["passed"])

    def test_document_and_record_boundaries(self):
        self.reject(b"", "empty_input")
        self.reject(b"{}\n{}\n", "invalid_json")
        self.reject(b"{}\n\n", "invalid_json", lines=True)
        self.reject(b'{"a": 1} trailing', "invalid_json")
        with patch.object(preflight, "MAX_BYTES", 3):
            self.assertTrue(preflight.inspect_stream(BytesIO(b"{}\n{}\n"), lines=True)["passed"])
            self.reject(b"{}  ", "size_limit")
            self.reject(b"{}\n{} \n", "size_limit", lines=True)

    def test_depth_limit(self):
        def nested(n):
            return b"[" * n + b"0" + b"]" * n
        self.assertTrue(preflight.inspect_stream(BytesIO(nested(preflight.MAX_DEPTH)))["passed"])
        for depth in (preflight.MAX_DEPTH + 1, 2000):
            self.reject(nested(depth), "nesting_limit")

    def test_cli_never_echoes_input(self):
        program = [sys.executable, "-B", str(Path(preflight.__file__))]
        for args, data, expected in [
                ([], b'{"hidden_text":"hidden_value"}', {"passed": True, "documents": 1,
                                                       "embedded_documents": 0}),
                (["--lines"], b'{}\n{"hidden_text":1,"hidden_text":2}',
                 {"passed": False, "issue": "duplicate_key"}),
                (["--embedded-field", "hidden_text"], b'{"hidden_text":"hidden_value"}',
                 {"passed": False, "issue": "invalid_json"})]:
            result = subprocess.run(program + args, input=data, capture_output=True)
            self.assertEqual(result.returncode, 0 if expected["passed"] else 1)
            self.assertEqual(result.stderr, b"")
            self.assertEqual(json.loads(result.stdout), expected)
            self.assertNotIn(b"hidden", result.stdout)
