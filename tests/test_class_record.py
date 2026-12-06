"""Unit tests for the ClassRecord class."""

import os
import tempfile
import unittest

from gradeview import ClassRecord, Student


class TestClassRecord(unittest.TestCase):

    def setUp(self):
        self.record = ClassRecord("DS212")
        self.record.add_student(Student("Ana", "S1", [95, 90]))
        self.record.add_student(Student("Ben", "S2", [80, 76]))
        self.record.add_student(Student("Cy", "S3", [60, 70]))

    def test_len_and_course_name(self):
        self.assertEqual(len(self.record), 3)
        self.assertEqual(self.record.get_course_name(), "DS212")

    def test_add_duplicate_student(self):
        with self.assertRaises(ValueError):
            self.record.add_student(Student("Ana again", "S1"))

    def test_class_average(self):
        self.assertEqual(self.record.class_average(), 78.5)
        self.assertEqual(ClassRecord("Empty").class_average(), 0)

    def test_top_students(self):
        top = self.record.top_students(2)
        self.assertEqual([s.get_name() for s in top], ["Ana", "Ben"])

    def test_failing_students_and_passing_rate(self):
        failing = self.record.failing_students()
        self.assertEqual([s.get_name() for s in failing], ["Cy"])
        self.assertEqual(self.record.passing_rate(), 66.67)
        self.assertEqual(ClassRecord("Empty").passing_rate(), 0)

    def test_find_student(self):
        self.assertEqual(self.record.find_student("S2").get_name(), "Ben")
        self.assertIsNone(self.record.find_student("S9"))

    def test_grade_distribution(self):
        counts = self.record.grade_distribution()
        self.assertEqual(counts, {"A": 1, "B": 0, "C": 0, "D": 1, "F": 1})

    def test_from_csv(self):
        path = os.path.join(tempfile.mkdtemp(), "scores.csv")
        with open(path, "w", encoding="utf-8") as file:
            file.write("name,student_id,q1,q2\n")
            file.write("Ana,S1,90,100\n")
            file.write("Ben,S2,70,\n")
        record = ClassRecord.from_csv(path, "Test")
        self.assertEqual(len(record), 2)
        self.assertEqual(record.find_student("S1").average(), 95.0)
        self.assertEqual(record.find_student("S2").get_scores(), [70.0])


if __name__ == "__main__":
    unittest.main()
