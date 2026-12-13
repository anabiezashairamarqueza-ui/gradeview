"""Unit tests for the Report classes."""

import io
import os
import tempfile
import unittest
from contextlib import redirect_stdout

import matplotlib
matplotlib.use("Agg")  # draw charts without opening a window

from gradeview import (ClassRecord, Student, GradingScheme, Report, TextReport,
                       ChartReport, ComponentChartReport, GroupReport, BalancedGrouper)


class TestReports(unittest.TestCase):

    def setUp(self):
        scheme = GradingScheme({"quizzes": 50, "major_exam": 50}, {"midterm": 50, "final": 50})
        self.record = ClassRecord("DS212", scheme)
        for name, student_id, quiz, exam in [("Ana", "S1", 95, 90), ("Cy", "S3", 60, 70)]:
            student = Student(name, student_id, scheme)
            student.add_score("midterm", "quizzes", quiz)
            student.add_score("midterm", "major_exam", exam)
            self.record.add_student(student)
        self.folder = tempfile.mkdtemp()

    def printed(self, report):
        output = io.StringIO()
        with redirect_stdout(output):
            report.generate()
        return output.getvalue()

    def test_inheritance(self):
        for child in (TextReport, ChartReport, GroupReport):
            self.assertTrue(issubclass(child, Report))
        self.assertTrue(issubclass(ComponentChartReport, ChartReport))

    def test_base_report(self):
        self.assertIn("general report", self.printed(Report(self.record)))
        with self.assertRaises(NotImplementedError):
            Report(self.record).save("anything.txt")

    def test_text_report(self):
        text = self.printed(TextReport(self.record))
        self.assertIn("Class report: DS212", text)
        self.assertIn("quizzes: 77.5", text)
        self.assertIn("midterm: 78.75", text)
        self.assertIn("Below passing (75): 1", text)
        self.assertIn("Cy - 65.0 (midterm 65.0; needs help in quizzes)", text)

    def test_text_report_save(self):
        path = os.path.join(self.folder, "report.txt")
        TextReport(self.record).save(path)
        with open(path, encoding="utf-8") as file:
            self.assertIn("Class average (final rating): 78.75", file.read())

    def test_chart_reports_save(self):
        for report, name in [(ChartReport(self.record), "grades.png"),
                             (ComponentChartReport(self.record), "parts.png")]:
            path = os.path.join(self.folder, name)
            report.save(path)
            self.assertTrue(os.path.getsize(path) > 0)

    def test_chart_titles(self):
        import matplotlib.pyplot as plt
        self.assertEqual(ChartReport(self.record).draw().axes[0].get_title(), "Final ratings: DS212")
        self.assertEqual(ComponentChartReport(self.record).draw().axes[0].get_title(), "Class average per part and term: DS212")
        plt.close("all")

    def test_group_report(self):
        groups = BalancedGrouper(self.record, 2).make_groups()
        report = GroupReport(self.record, groups, "Balanced groups")
        text = self.printed(report)
        self.assertIn("Balanced groups: DS212", text)
        self.assertIn("Group 1 (average 92.5)", text)
        path = os.path.join(self.folder, "groups.txt")
        report.save(path)
        self.assertTrue(os.path.exists(path))


if __name__ == "__main__":
    unittest.main()
