"""Unit tests for the Report classes."""

import io
import unittest
from contextlib import redirect_stdout

import matplotlib
matplotlib.use("Agg")  # draw charts without opening a window

from gradeview import ClassRecord, Student, Report, TextReport, ChartReport


class TestReports(unittest.TestCase):

    def setUp(self):
        self.record = ClassRecord("DS212")
        self.record.add_student(Student("Ana", "S1", [95, 90]))
        self.record.add_student(Student("Cy", "S3", [60, 70]))

    def run_report(self, report):
        output = io.StringIO()
        with redirect_stdout(output):
            report.generate()
        return output.getvalue()

    def test_inheritance(self):
        self.assertTrue(issubclass(TextReport, Report))
        self.assertTrue(issubclass(ChartReport, Report))

    def test_base_report(self):
        self.assertIn("general report", self.run_report(Report(self.record)))

    def test_text_report(self):
        text = self.run_report(TextReport(self.record))
        self.assertIn("Class report: DS212", text)
        self.assertIn("Ana", text)
        self.assertIn("Below passing (75): 1", text)

    def test_chart_report(self):
        import matplotlib.pyplot as plt
        ChartReport(self.record).generate()
        title = plt.gca().get_title()
        self.assertEqual(title, "Student averages: DS212")
        plt.close("all")


if __name__ == "__main__":
    unittest.main()
