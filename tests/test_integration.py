"""Check that the classes work together, from the CSV file to the reports."""

import io
import unittest
from contextlib import redirect_stdout

import matplotlib
matplotlib.use("Agg")

from gradeview import ClassRecord, TextReport, ChartReport


class TestIntegration(unittest.TestCase):

    def test_sample_data_end_to_end(self):
        record = ClassRecord.from_csv("sample_scores.csv", "DS212")
        self.assertEqual(len(record), 20)
        self.assertEqual(record.class_average(), 54.75)
        self.assertEqual(record.passing_rate(), 15.0)

        top = record.top_students(1)[0]
        self.assertEqual(top.get_name(), "Student 09")
        self.assertEqual(top.ph_grade(), 1.75)

        output = io.StringIO()
        with redirect_stdout(output):
            TextReport(record).generate()
            ChartReport(record).generate()
        self.assertIn("Class report: DS212", output.getvalue())


if __name__ == "__main__":
    unittest.main()
