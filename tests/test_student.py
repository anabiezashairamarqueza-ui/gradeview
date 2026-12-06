"""Unit tests for the Student class."""

import unittest

from gradeview import Student


class TestStudent(unittest.TestCase):

    def setUp(self):
        self.student = Student("Ana", "S1", [80, 90, 100])

    def test_getters(self):
        self.assertEqual(self.student.get_name(), "Ana")
        self.assertEqual(self.student.get_student_id(), "S1")
        self.assertEqual(self.student.get_scores(), [80.0, 90.0, 100.0])

    def test_add_score(self):
        self.student.add_score(70)
        self.assertEqual(len(self.student.get_scores()), 4)

    def test_add_score_out_of_range(self):
        with self.assertRaises(ValueError):
            self.student.add_score(101)
        with self.assertRaises(ValueError):
            self.student.add_score(-1)

    def test_average(self):
        self.assertEqual(self.student.average(), 90.0)
        self.assertEqual(Student("Empty", "S0").average(), 0)

    def test_letter_grade(self):
        self.assertEqual(Student("A", "1", [90]).letter_grade(), "A")
        self.assertEqual(Student("B", "2", [85]).letter_grade(), "B")
        self.assertEqual(Student("C", "3", [80]).letter_grade(), "C")
        self.assertEqual(Student("D", "4", [75]).letter_grade(), "D")
        self.assertEqual(Student("F", "5", [74.99]).letter_grade(), "F")

    def test_ph_grade(self):
        self.assertEqual(Student("X", "1", [97]).ph_grade(), 1.0)
        self.assertEqual(Student("X", "2", [88]).ph_grade(), 1.75)
        self.assertEqual(Student("X", "3", [75]).ph_grade(), 3.0)
        self.assertEqual(Student("X", "4", [70]).ph_grade(), 3.5)
        self.assertEqual(Student("X", "5", [50]).ph_grade(), 5.0)

    def test_highest_and_lowest_score(self):
        self.assertEqual(self.student.highest_score(), 100.0)
        self.assertEqual(self.student.lowest_score(), 80.0)
        self.assertEqual(Student("Empty", "S0").highest_score(), 0)
        self.assertEqual(Student("Empty", "S0").lowest_score(), 0)

    def test_equal_and_less_than(self):
        same_id = Student("Other name", "S1", [50])
        lower = Student("Ben", "S2", [60])
        self.assertEqual(self.student, same_id)
        self.assertTrue(lower < self.student)
        self.assertNotEqual(self.student, "not a student")


if __name__ == "__main__":
    unittest.main()
