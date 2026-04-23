"""Structural comparison of JSON documents."""

from .core import compare
from .model import DiffEntry, DiffReport

__all__ = ["DiffEntry", "DiffReport", "compare"]
