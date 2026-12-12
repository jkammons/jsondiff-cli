import unittest

from jsondiff.core import compare
from jsondiff.model import DiffReport


class EmptyInputTest(unittest.TestCase):
    def test_two_empty_objects_match(self):
        self.assertTrue(compare({}, {}).empty)

    def test_empty_against_object_reports_every_key(self):
        report = compare({}, {"a": 1, "b": 2})
        self.assertEqual([entry.kind for entry in report.sorted_entries()], ["added", "added"])

    def test_empty_lists_match(self):
        self.assertTrue(compare({"xs": []}, {"xs": []}).empty)

    def test_shrinking_list_reports_removals(self):
        report = compare({"xs": [1, 2, 3]}, {"xs": [1]})
        self.assertEqual([entry.kind for entry in report.sorted_entries()], ["removed", "removed"])

    def test_report_without_entries_has_no_lines(self):
        report = DiffReport()
        self.assertEqual(report.as_lines(), [])
        self.assertEqual(report.limited(5), [])
