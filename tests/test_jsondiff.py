import json
import tempfile
import unittest
from pathlib import Path

from jsondiff.cli import main
from jsondiff.core import compare
from jsondiff.model import DiffEntry, DiffReport, short


class CompareObjectsTest(unittest.TestCase):
    def test_identical_documents_have_no_entries(self):
        report = compare({"a": 1}, {"a": 1})
        self.assertTrue(report.empty)

    def test_added_and_removed_keys(self):
        report = compare({"a": 1}, {"b": 2})
        kinds = {entry.path: entry.kind for entry in report.entries}
        self.assertEqual(kinds, {"$.a": "removed", "$.b": "added"})

    def test_nested_change_reports_full_path(self):
        report = compare({"server": {"port": 80}}, {"server": {"port": 8080}})
        self.assertEqual(len(report.entries), 1)
        self.assertEqual(report.entries[0].path, "$.server.port")
        self.assertEqual(report.entries[0].kind, "changed")

    def test_ignore_keys_skips_any_depth(self):
        left = {"ts": 1, "inner": {"ts": 2, "value": 3}}
        right = {"ts": 9, "inner": {"ts": 8, "value": 3}}
        report = compare(left, right, ignore_keys=["ts"])
        self.assertTrue(report.empty)
        self.assertEqual(report.ignored, 2)

    def test_booleans_do_not_equal_integers(self):
        report = compare({"flag": True}, {"flag": 1})
        self.assertEqual(report.entries[0].kind, "changed")


class CompareListsTest(unittest.TestCase):
    def test_extra_items_are_reported_by_index(self):
        report = compare({"hosts": ["a", "b"]}, {"hosts": ["a", "c", "d"]})
        paths = [entry.path for entry in report.sorted_entries()]
        self.assertEqual(paths, ["$.hosts[1]", "$.hosts[2]"])
        self.assertEqual(report.entries[0].kind, "changed")
        self.assertEqual(report.entries[1].kind, "added")


class ReportTest(unittest.TestCase):
    def test_limit_truncates_sorted_output(self):
        report = DiffReport()
        report.add(DiffEntry("$.b", "added", right=2))
        report.add(DiffEntry("$.a", "added", right=1))
        self.assertEqual(report.as_lines(), ["+ $.a: 1", "+ $.b: 2"])
        self.assertEqual(len(report.limited(1)), 1)

    def test_short_truncates_long_values(self):
        self.assertTrue(short("x" * 200).endswith("..."))


class CliTest(unittest.TestCase):
    def write(self, directory, name, payload):
        path = Path(directory) / name
        path.write_text(json.dumps(payload), encoding="utf-8")
        return path

    def test_matching_files_exit_zero(self):
        with tempfile.TemporaryDirectory() as tmp:
            left = self.write(tmp, "a.json", {"a": 1})
            right = self.write(tmp, "b.json", {"a": 1})
            self.assertEqual(main([str(left), str(right)]), 0)

    def test_differences_exit_one(self):
        with tempfile.TemporaryDirectory() as tmp:
            left = self.write(tmp, "a.json", {"a": 1})
            right = self.write(tmp, "b.json", {"a": 2})
            self.assertEqual(main([str(left), str(right)]), 1)

    def test_ignore_keys_restores_match(self):
        with tempfile.TemporaryDirectory() as tmp:
            left = self.write(tmp, "a.json", {"ts": 1, "v": 1})
            right = self.write(tmp, "b.json", {"ts": 2, "v": 1})
            self.assertEqual(main([str(left), str(right), "--ignore-keys", "ts"]), 0)

    def test_bad_json_exits_two(self):
        with tempfile.TemporaryDirectory() as tmp:
            left = Path(tmp) / "a.json"
            left.write_text("{", encoding="utf-8")
            right = self.write(tmp, "b.json", {"a": 1})
            self.assertEqual(main([str(left), str(right)]), 2)
