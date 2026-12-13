"""Unit tests for the ClassRecord class."""

import os
import tempfile
import unittest

from gradeview import ClassRecord, Student, GradingScheme


def make_student(name, student_id, scheme, quiz, exam, final_quiz=None, final_exam=None):
    student = Student(name, student_id, scheme)
    student.add_score("midterm", "quizzes", quiz)
    student.add_score("midterm", "major_exam", exam)
    if final_quiz is not None:
        student.add_score("final", "quizzes", final_quiz)
        student.add_score("final", "major_exam", final_exam)
    return student


class TestClassRecord(unittest.TestCase):

    def setUp(self):
        self.scheme = GradingScheme({"quizzes": 50, "major_exam": 50}, {"midterm": 50, "final": 50})
        self.record = ClassRecord("DS212", self.scheme)
        self.record.add_student(make_student("Ana", "S1", self.scheme, 95, 90, 95, 90))
        self.record.add_student(make_student("Ben", "S2", self.scheme, 80, 76, 80, 76))
        self.record.add_student(make_student("Cy", "S3", self.scheme, 60, 70, 60, 70))

    def write_csv(self, text):
        path = os.path.join(tempfile.mkdtemp(), "record.csv")
        with open(path, "w", encoding="utf-8") as file:
            file.write(text)
        return path

    def test_len_name_and_scheme(self):
        self.assertEqual(len(self.record), 3)
        self.assertEqual(self.record.get_course_name(), "DS212")
        self.assertEqual(self.record.get_scheme(), self.scheme)

    def test_add_student_errors(self):
        with self.assertRaises(ValueError):
            self.record.add_student(Student("Ana again", "S1", self.scheme))
        with self.assertRaises(ValueError):
            self.record.add_student(Student("Dee", "S4"))  # different scheme

    def test_class_average_top_and_failing(self):
        self.assertEqual(self.record.class_average(), 78.5)
        self.assertEqual([s.get_name() for s in self.record.top_students(2)], ["Ana", "Ben"])
        self.assertEqual([s.get_name() for s in self.record.failing_students()], ["Cy"])
        self.assertEqual(self.record.passing_rate(), 66.67)
        self.assertEqual(ClassRecord("Empty").passing_rate(), 0)

    def test_find_student_and_distribution(self):
        self.assertEqual(self.record.find_student("S2").get_name(), "Ben")
        self.assertIsNone(self.record.find_student("S9"))
        self.assertEqual(self.record.grade_distribution(), {"A": 1, "B": 0, "C": 0, "D": 1, "F": 1})

    def test_component_and_term_averages(self):
        self.assertEqual(self.record.component_averages("midterm"), {"quizzes": 78.33, "major_exam": 78.67})
        self.assertEqual(self.record.component_averages(), {"quizzes": 78.33, "major_exam": 78.67})
        self.assertEqual(self.record.term_averages(), {"midterm": 78.5, "final": 78.5})
        empty = ClassRecord("Empty", self.scheme)
        self.assertEqual(empty.component_averages(), {"quizzes": 0, "major_exam": 0})
        self.assertEqual(empty.term_averages(), {"midterm": None, "final": None})

    def test_from_csv_with_hps_row(self):
        path = self.write_csv(
            "name,student_id,midterm_quizzes_1,midterm_quizzes_2,midterm_major_exam,final_quizzes_1,final_major_exam\n"
            "HPS,,20,10,50,20,80\n"
            "Ana,S1,18,7,45,20,60\n"
            "Ben,S2,10,,25,,\n"
        )
        record = ClassRecord.from_csv(path, "Test", self.scheme)
        self.assertEqual(len(record), 2)
        ana = record.find_student("S1")
        self.assertEqual(ana.get_scores("midterm", "quizzes"), [90.0, 70.0])
        self.assertEqual(ana.term_grades(), {"midterm": 85.0, "final": 87.5})
        self.assertEqual(ana.average(), 86.25)
        ben = record.find_student("S2")
        self.assertEqual(ben.get_scores("midterm", "quizzes"), [50.0])
        self.assertIsNone(ben.term_grade("final"))

    def test_from_csv_without_hps_row(self):
        path = self.write_csv("name,student_id,midterm_quizzes_1,midterm_major_exam\nAna,S1,90,80\n")
        record = ClassRecord.from_csv(path, "Test", self.scheme)
        self.assertEqual(record.find_student("S1").average(), 85.0)

    def test_from_csv_unknown_column(self):
        path = self.write_csv("name,student_id,midterm_homework_1\nAna,S1,90\n")
        with self.assertRaises(ValueError):
            ClassRecord.from_csv(path, "Test", self.scheme)


if __name__ == "__main__":
    unittest.main()
