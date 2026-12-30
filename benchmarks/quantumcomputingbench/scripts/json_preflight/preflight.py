"""Offline structural check for JSON imports. Consumes bytes, emits only counts or an error class."""
import argparse
import json
import math
import sys
from contextlib import nullcontext

MAX_BYTES = 8_000_000
MAX_DEPTH = 64


class Invalid(ValueError):
    """Only fixed error labels belong here. Never include input fragments."""


def unique_object(pairs):
    # The decoder resolves escapes in keys before passing us these pairs.
    result = {}
    for key, value in pairs:
        if key in result:
            raise Invalid("duplicate_key")
        result[key] = value
    return result


def parse(raw):
    try:
        value = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_object)
    except Invalid:
        raise
    except UnicodeDecodeError:
        raise Invalid("invalid_utf8") from None
    except RecursionError:
        raise Invalid("nesting_limit") from None
    except ValueError:
        raise Invalid("invalid_json") from None
    return value


def check_tree(node, field=None, depth=0):
    """Visit each member without queuing the entire width of a large array."""
    if isinstance(node, (dict, list)) and depth >= MAX_DEPTH:
        raise Invalid("nesting_limit")
    count = 0
    if isinstance(node, list):
        for item in node:
            count += check_tree(item, field, depth + 1)
    elif isinstance(node, dict):
        for key, item in node.items():
            utf8(key)
            if key == field:
                if not isinstance(item, str):
                    raise Invalid("embedded_not_text")
                payload = item.strip(" \t\r\n")
                if payload.startswith("```"):
                    first, _, rest = payload.partition("\n")
                    body, newline, last = rest.rpartition("\n")
                    if (first.rstrip(" \t\r") not in ("```", "```json")
                            or not newline or last.lstrip(" \t") != "```"):
                        raise Invalid("invalid_fence")
                    payload = body
                check_tree(parse(utf8(payload)))
                count += 1
            count += check_tree(item, field, depth + 1)
    elif isinstance(node, str):
        utf8(node)
    elif isinstance(node, float) and not math.isfinite(node):
        raise Invalid("non_finite")
    return count


def utf8(value):
    try:
        return value.encode("utf-8")
    except UnicodeEncodeError:
        raise Invalid("invalid_unicode") from None


def inspect_stream(stream, *, lines=False, embedded=None):
    read = stream.readline if lines else stream.read
    records = inner = 0
    while True:
        raw = read(MAX_BYTES + 1)
        if not raw:
            break
        if len(raw) > MAX_BYTES:
            raise Invalid("size_limit")
        count = check_tree(parse(raw), embedded)
        if embedded is not None and count == 0:
            raise Invalid("embedded_field_missing")
        inner += count
        records += 1
        if not lines:
            break
    if records == 0:
        raise Invalid("empty_input")
    return {"passed": True, "documents": records, "embedded_documents": inner}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", nargs="?", default="-", help="read a file or - for stdin")
    parser.add_argument("--lines", action="store_true", help="one JSON document per physical line")
    parser.add_argument("--embedded-field", help="also parse JSON in each string field with this name")
    args = parser.parse_args()
    try:
        with (nullcontext(sys.stdin.buffer) if args.file == "-" else open(args.file, "rb")) as stream:
            report = inspect_stream(stream, lines=args.lines, embedded=args.embedded_field)
    except Invalid as exc:
        report = {"passed": False, "issue": str(exc)}
    except OSError:
        report = {"passed": False, "issue": "input_unavailable"}
    print(json.dumps(report, sort_keys=True))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
