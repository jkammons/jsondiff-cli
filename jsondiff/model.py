"""Dataclasses that describe a single structural difference."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

MAX_VALUE_CHARS = 60


def short(value: Any, limit: int = MAX_VALUE_CHARS) -> str:
    """Render a JSON value compactly enough to fit on one terminal line."""
    text = repr(value)
    if len(text) <= limit:
        return text
    return text[: limit - 3] + "..."


@dataclass(frozen=True)
class DiffEntry:
    """One difference found between the two documents."""

    path: str
    kind: str
    left: Any = None
    right: Any = None

    def render(self) -> str:
        if self.kind == "added":
            return f"+ {self.path}: {short(self.right)}"
        if self.kind == "removed":
            return f"- {self.path}: {short(self.left)}"
        return f"~ {self.path}: {short(self.left)} -> {short(self.right)}"

    def as_dict(self) -> dict[str, Any]:
        return {
            "path": self.path,
            "kind": self.kind,
            "left": self.left,
            "right": self.right,
        }


@dataclass
class DiffReport:
    """Ordered collection of entries plus a count of skipped keys."""

    entries: list[DiffEntry] = field(default_factory=list)
    ignored: int = 0

    def add(self, entry: DiffEntry) -> None:
        self.entries.append(entry)

    def sorted_entries(self) -> list[DiffEntry]:
        return sorted(self.entries, key=lambda item: item.path)

    def limited(self, limit: int = 0) -> list[DiffEntry]:
        ordered = self.sorted_entries()
        if limit and limit > 0:
            return ordered[:limit]
        return ordered

    def as_lines(self, limit: int = 0) -> list[str]:
        return [entry.render() for entry in self.limited(limit)]

    @property
    def empty(self) -> bool:
        return not self.entries
