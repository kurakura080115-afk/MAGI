"""Command-line interface for replay audits."""

import argparse
import json
import sys

from .audit import audit


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def read_cases(stream):
    seen = set()
    for number, line in enumerate(stream, 1):
        if not line.strip():
            continue
        try:
            result = audit(json.loads(line, object_pairs_hook=unique))
            if result["id"] in seen:
                raise ValueError("duplicate case id")
        except ValueError as exc:
            raise ValueError(f"line {number}: {exc}") from exc
        seen.add(result["id"])
        yield result
    if not seen:
        raise ValueError("no cases")


def main():
    parser = argparse.ArgumentParser(description="Audit replay snapshots (JSON Lines)")
    parser.add_argument("file", help="input path or - for stdin")
    parser.add_argument("--check", action="store_true",
                        help="exit 1 if event-only replay leaks or disagrees with G")
    args = parser.parse_args()
    try:
        if args.file == "-":
            results = list(read_cases(sys.stdin))
        else:
            with open(args.file, encoding="utf-8") as stream:
                results = list(read_cases(stream))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    failed = False
    for result in results:
        print(json.dumps(result, sort_keys=True))
        if result["event_leaks"] or result["A"] != result["G"]:
            failed = True
    return int(args.check and failed)


if __name__ == "__main__":
    sys.exit(main())
