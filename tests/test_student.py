"""Unit tests for the Student class."""

import unittest

from gradeview import Student, GradingScheme


class TestStudent(unittest.TestCase):

    def setUp(self):
        self.scheme = GradingScheme({"quizzes": 40, "major_exam": 60}, {"midterm": 50, "final": 50})
        self.student = Student("Ana", "S1", self.scheme)
        self.student.add_score("midterm", "quizzes", 18, 20)     # 90%
        self.student.add_score("midterm", "quizzes", 7, 10)      # 70%
        self.student.add_score("midterm", "major_exam", 45, 50)  # 90%

    def test_getters(self):
        self.assertEqual(self.student.get_name(), "Ana")
        self.assertEqual(self.student.get_student_id(), "S1")
        self.assertEqual(self.student.get_scheme(), self.scheme)
        self.assertEqual(self.student.get_scores("midterm", "quizzes"), [90.0, 70.0])
        self.assertEqual(self.student.get_scores("midterm"), [90.0, 70.0, 90.0])
        self.assertEqual(self.student.get_scores(), [90.0, 70.0, 90.0])
        self.assertEqual(self.student.get_scores("final"), [])

    def test_default_scheme(self):
        self.assertEqual(Student("Ben", "S2").get_scheme(), GradingScheme())

    def test_add_score_errors(self):
        with self.assertRaises(ValueError):
            self.student.add_score("midterm", "quizzes", 21, 20)
        with self.assertRaises(ValueError):
            self.student.add_score("midterm", "quizzes", -1, 20)
        with self.assertRaises(ValueError):
            self.student.add_score("midterm", "homework", 10, 10)
        with self.assertRaises(ValueError):
            self.student.add_score("prelim", "quizzes", 10, 10)

    def test_component_averages(self):
        self.assertEqual(self.student.component_average("midterm", "quizzes"), 80.0)
        self.assertEqual(self.student.component_averages("midterm"), {"quizzes": 80.0, "major_exam": 90.0})
        self.assertEqual(self.student.component_average("final", "quizzes"), 0)

    def test_term_grades(self):
        # midterm: quizzes 80 x 40% + major exam 90 x 60% = 32 + 54 = 86
        self.assertEqual(self.student.term_grade("midterm"), 86.0)
        self.assertIsNone(self.student.term_grade("final"))
        self.assertEqual(self.student.terms_with_scores(), ["midterm"])

    def test_final_rating(self):
        # before the final term, the final rating is the midterm grade
        self.assertEqual(self.student.average(), 86.0)
        self.student.add_score("final", "quizzes", 100)
        self.student.add_score("final", "major_exam", 70)
        # final: 100 x 40% + 70 x 60% = 82; rating: 86 x 50% + 82 x 50% = 84
        self.assertEqual(self.student.term_grade("final"), 82.0)
        self.assertEqual(self.student.average(), 84.0)

    def test_letter_and_ph_grade(self):
        self.assertEqual(self.student.letter_grade(), "B")
        self.assertEqual(self.student.ph_grade(), 2.0)
        self.assertEqual(self.student.ph_grade("midterm"), 2.0)
        self.assertEqual(self.student.ph_grade("final"), 5.0)
        empty = Student("Empty", "S0", self.scheme)
        self.assertEqual(empty.letter_grade(), "F")
        self.assertEqual(empty.ph_grade(), 5.0)

    def test_highest_lowest_and_weakest(self):
        self.assertEqual(self.student.highest_score(), 90.0)
        self.assertEqual(self.student.lowest_score(), 70.0)
        self.assertEqual(self.student.weakest_component(), "quizzes")

    def test_equal_and_less_than(self):
        same_id = Student("Other name", "S1", self.scheme)
        lower = Student("Cy", "S3", self.scheme)
        lower.add_score("midterm", "major_exam", 30, 50)
        self.assertEqual(self.student, same_id)
        self.assertTrue(lower < self.student)
        self.assertNotEqual(self.student, "not a student")


if __name__ == "__main__":
    unittest.main()
