"""Check that the classes work together, from the CSV file to the saved reports."""

import io
import os
import tempfile
import unittest
from contextlib import redirect_stdout

import matplotlib
matplotlib.use("Agg")

from gradeview import (ClassRecord, GradingScheme, TextReport, ChartReport,
                       ComponentChartReport, GroupReport, BalancedGrouper, RandomGrouper)


class TestIntegration(unittest.TestCase):

    def test_sample_class_record_end_to_end(self):
        record = ClassRecord.from_csv("sample_class_record.csv", "DS212", GradingScheme())
        self.assertEqual(len(record), 30)
        self.assertEqual(record.class_average(), 79.31)
        self.assertEqual(record.passing_rate(), 70.0)
        self.assertEqual(record.term_averages(), {"midterm": 78.39, "final": 80.23})
        self.assertEqual(record.component_averages()["major_exam"], 72.38)

        top = record.top_students(1)[0]
        self.assertEqual(top.get_name(), "Student 13")
        self.assertEqual(top.ph_grade(), 1.25)

        balanced = BalancedGrouper(record, 6)
        random_groups = RandomGrouper(record, 6, seed=1)
        self.assertLess(balanced.spread(balanced.make_groups()),
                        random_groups.spread(random_groups.make_groups()))

        folder = tempfile.mkdtemp()
        output = io.StringIO()
        with redirect_stdout(output):
            TextReport(record).generate()
        TextReport(record).save(os.path.join(folder, "report.txt"))
        ChartReport(record).save(os.path.join(folder, "grades.png"))
        ComponentChartReport(record).save(os.path.join(folder, "parts.png"))
        GroupReport(record, balanced.make_groups()).save(os.path.join(folder, "groups.txt"))
        self.assertEqual(len(os.listdir(folder)), 4)
        self.assertIn("Class report: DS212", output.getvalue())


if __name__ == "__main__":
    unittest.main()
