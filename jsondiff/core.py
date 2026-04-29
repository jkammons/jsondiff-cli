"""Recursive structural comparison of two decoded JSON documents."""

from __future__ import annotations

from typing import Any, Iterable

from .model import DiffEntry, DiffReport


def _same(left: Any, right: Any) -> bool:
    """Compare values strictly, so True never equals 1."""
    if type(left) is not type(right):
        return False
    return left == right


def _walk(
    left: Any,
    right: Any,
    path: str,
    ignore: frozenset[str],
    report: DiffReport,
) -> None:
    if isinstance(left, dict) and isinstance(right, dict):
        for key in sorted(set(left) | set(right)):
            if key in ignore:
                report.ignored += 1
                continue
            child = f"{path}.{key}"
            if key not in left:
                report.add(DiffEntry(child, "added", right=right[key]))
            elif key not in right:
                report.add(DiffEntry(child, "removed", left=left[key]))
            else:
                _walk(left[key], right[key], child, ignore, report)
        return
    if isinstance(left, list) and isinstance(right, list):
        common = min(len(left), len(right))
        for index in range(common):
            _walk(left[index], right[index], f"{path}[{index}]", ignore, report)
        for index in range(common, len(right)):
            report.add(DiffEntry(f"{path}[{index}]", "added", right=right[index]))
        for index in range(common, len(left)):
            report.add(DiffEntry(f"{path}[{index}]", "removed", left=left[index]))
        return
    if not _same(left, right):
        report.add(DiffEntry(path, "changed", left=left, right=right))


def compare(left: Any, right: Any, ignore_keys: Iterable[str] = ()) -> DiffReport:
    """Walk both documents and collect every structural difference."""
    report = DiffReport()
    _walk(left, right, "$", frozenset(ignore_keys), report)
    return report
