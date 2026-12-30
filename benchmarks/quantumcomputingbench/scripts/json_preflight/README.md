# Check a JSON file before evaluation

Two objects with the same key twice can produce different results if
a reader keeps only the last occurrence. Check the original bytes before
a loader rewrites them. This standalone command reads a local file or
standard input. It never imports the benchmark registry, invokes a scorer,
requests a service or writes a corrected copy.

From the repository root, run

```sh
D=benchmarks/quantumcomputingbench/scripts/json_preflight
python3 -B "$D/preflight.py" input.json
python3 -B "$D/preflight.py" --lines rows.ndjson
python3 -B "$D/preflight.py" --lines --embedded-field text envelopes.ndjson
python3 -B -m unittest discover -s "$D" -v
```

Require a zero exit status before using the same unchanged input for
evaluation. This is an optional separate check. Existing collectors and
scorers do not call it automatically.

* By default the entire input must be a single UTF-8 JSON document.
  With `--lines`, each physical line must contain exactly one document.
  Empty inputs and blank records fail. Each document has an 8,000,000
  byte limit including the line ending, with at most 64 nested containers.
* Field names are compared within each object after JSON escape decoding.
  Comparisons are case sensitive. Repeated identical values also fail.
  Non-finite floats, unpaired surrogates and malformed JSON fail.
* Ordinary text stays opaque. If an envelope contains serialized JSON
  inside a string, use `--embedded-field NAME` to check it too. Each
  document must have at least one such field. Every matching field at
  any depth must be a string containing JSON, optionally wrapped in a
  plain or lowercase JSON code fence on separate lines. The checker does not follow further
  encoded strings inside an embedded document.
* Success reports aggregate document counts. Failure exits with code 1
  and a fixed error label, omitting paths, keys, field contents and record
  positions. The check stops at the first error. Discard ambiguous input
  or obtain an unambiguous source. A previously parsed object cannot
  recover occurrences already discarded by a permissive reader.

A pass concerns JSON structure only. Schema validation, provenance,
numeric precision, completeness and scoring remain separate.
