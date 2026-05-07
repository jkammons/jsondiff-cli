"""Command line entry point for the structural JSON differ."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .core import compare
from .model import DiffReport


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="jsondiff",
        description="Compare two JSON documents and print structural differences.",
    )
    parser.add_argument("left", type=Path, help="baseline document")
    parser.add_argument("right", type=Path, help="document to compare against the baseline")
    parser.add_argument(
        "--ignore-keys",
        nargs="+",
        default=[],
        metavar="KEY",
        help="key names skipped at any depth",
    )
    parser.add_argument("--format", choices=("text", "json"), default="text")
    parser.add_argument("--limit", type=int, default=0, help="cap printed entries, 0 for no cap")
    return parser


def load(path: Path):
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def render(report: DiffReport, fmt: str, limit: int) -> str:
    if fmt == "json":
        payload = {
            "entries": [entry.as_dict() for entry in report.limited(limit)],
            "ignored": report.ignored,
        }
        return json.dumps(payload, indent=2, sort_keys=True)
    lines = report.as_lines(limit)
    if not lines:
        return "no structural differences"
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        left = load(args.left)
        right = load(args.right)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"jsondiff: {exc}", file=sys.stderr)
        return 2
    report = compare(left, right, args.ignore_keys)
    print(render(report, args.format, args.limit))
    return 1 if not report.empty else 0


if __name__ == "__main__":
    raise SystemExit(main())
