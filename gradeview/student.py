"""The Student class: one student and their scores."""


class Student:
    """A student with a name, an ID number and a list of scores.

    The attributes start with an underscore, which means they are private
    (encapsulation). Use the get methods to read them.
    """

    def __init__(self, name, student_id, scores=None):
        """Create a student.

        Args:
            name (str): The student's full name.
            student_id (str): The student's ID number.
            scores (list, optional): Starting scores from 0 to 100.
        """
        self._name = name
        self._student_id = student_id
        self._scores = []
        if scores is not None:
            for score in scores:
                self.add_score(score)

    def get_name(self):
        """Return the student's name."""
        return self._name

    def get_student_id(self):
        """Return the student's ID number."""
        return self._student_id

    def get_scores(self):
        """Return the student's scores."""
        return self._scores

    def add_score(self, score):
        """Add one score from 0 to 100.

        Args:
            score (float): The score to add.

        Raises:
            ValueError: If the score is below 0 or above 100.
        """
        score = float(score)
        if score < 0 or score > 100:
            raise ValueError("Score must be from 0 to 100")
        self._scores.append(score)

    def average(self):
        """Return the student's average score, or 0 if there are no scores."""
        if len(self._scores) == 0:
            return 0
        total = sum(self._scores)
        return round(total / len(self._scores), 2)

    def letter_grade(self):
        """Return a letter grade from A to F based on the average."""
        avg = self.average()
        if avg >= 90:
            return "A"
        elif avg >= 85:
            return "B"
        elif avg >= 80:
            return "C"
        elif avg >= 75:
            return "D"
        else:
            return "F"

    def ph_grade(self):
        """Return the USTP grade (1.0 to 5.0) based on the average.

        This follows the grading table in the USTP Student Handbook:
        1.0 is the highest grade, 3.0 is the lowest passing grade,
        3.25 and 3.5 are conditional, and 3.75 and below mean failed.
        """
        avg = self.average()
        if avg >= 97:
            return 1.0
        elif avg >= 94:
            return 1.25
        elif avg >= 91:
            return 1.5
        elif avg >= 88:
            return 1.75
        elif avg >= 85:
            return 2.0
        elif avg >= 82:
            return 2.25
        elif avg >= 79:
            return 2.5
        elif avg >= 76:
            return 2.75
        elif avg >= 75:
            return 3.0
        elif avg >= 72:
            return 3.25
        elif avg >= 69:
            return 3.5
        elif avg >= 66:
            return 3.75
        elif avg >= 65:
            return 4.0
        else:
            return 5.0

    def highest_score(self):
        """Return the student's highest score, or 0 if there are no scores."""
        if len(self._scores) == 0:
            return 0
        return max(self._scores)

    def lowest_score(self):
        """Return the student's lowest score, or 0 if there are no scores."""
        if len(self._scores) == 0:
            return 0
        return min(self._scores)

    def __repr__(self):
        """Return how the student looks when printed."""
        return f"Student('{self._name}', average={self.average()})"

    def __eq__(self, other):
        """Two students are equal if they have the same ID number."""
        if not isinstance(other, Student):
            return NotImplemented
        return self._student_id == other._student_id

    def __lt__(self, other):
        """A student is 'less than' another if their average is lower."""
        return self.average() < other.average()
 
----- END -----

==================================================
NEW FILE: tests/test_student.py
(copy everything between the START and END lines)
==================================================
----- START -----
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
