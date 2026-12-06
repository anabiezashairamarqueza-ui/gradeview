----- START -----
"""The ClassRecord class: a group of students (composition)."""

import csv

from .student import Student


class ClassRecord:
    """A class record that holds many Student objects.

    This is composition: a ClassRecord is made up of Students.
    """

    PASSING_SCORE = 75

    def __init__(self, course_name):
        """Create an empty class record.

        Args:
            course_name (str): The name of the course, e.g. "DS212".
        """
        self._course_name = course_name
        self._students = []

    @classmethod
    def from_csv(cls, path, course_name="Untitled course"):
        """Create a ClassRecord from a CSV file.

        Column 1 is the name, column 2 is the student ID,
        and every column after that is a score.

        Args:
            path (str): Path to the CSV file.
            course_name (str, optional): The name of the course.

        Returns:
            ClassRecord: A record filled with the students from the file.
        """
        record = cls(course_name)
        with open(path, newline="", encoding="utf-8") as file:
            reader = csv.reader(file)
            next(reader)  # skip the header row
            for row in reader:
                name = row[0]
                student_id = row[1]
                scores = []
                for value in row[2:]:
                    if value != "":
                        scores.append(value)
                record.add_student(Student(name, student_id, scores))
        return record

    def get_course_name(self):
        """Return the course name."""
        return self._course_name

    def get_students(self):
        """Return the list of students."""
        return self._students

    def add_student(self, student):
        """Add a student to the record.

        Args:
            student (Student): The student to add.

        Raises:
            ValueError: If a student with the same ID is already in the record.
        """
        if student in self._students:
            raise ValueError("This student is already in the record")
        self._students.append(student)

    def class_average(self):
        """Return the average of all the students' averages."""
        if len(self._students) == 0:
            return 0
        total = 0
        for student in self._students:
            total = total + student.average()
        return round(total / len(self._students), 2)

    def top_students(self, n=3):
        """Return the n students with the highest averages.

        Args:
            n (int, optional): How many students to return. Defaults to 3.
        """
        ranked = sorted(self._students, reverse=True)
        return ranked[:n]

    def failing_students(self):
        """Return the students whose average is below the passing score."""
        failing = []
        for student in self._students:
            if student.average() < self.PASSING_SCORE:
                failing.append(student)
        return failing

    def passing_rate(self):
        """Return the percent of students whose average is passing."""
        if len(self._students) == 0:
            return 0
        passed = len(self._students) - len(self.failing_students())
        return round(passed / len(self._students) * 100, 2)

    def find_student(self, student_id):
        """Return the student with this ID, or None if not found.

        Args:
            student_id (str): The ID number to look for.
        """
        for student in self._students:
            if student.get_student_id() == student_id:
                return student
        return None

    def grade_distribution(self):
        """Return how many students got each letter grade.

        Returns:
            dict: For example {"A": 0, "B": 1, "C": 0, "D": 2, "F": 17}.
        """
        counts = {"A": 0, "B": 0, "C": 0, "D": 0, "F": 0}
        for student in self._students:
            counts[student.letter_grade()] = counts[student.letter_grade()] + 1
        return counts

    def __len__(self):
        """Return the number of students, so len(record) works."""
        return len(self._students)

    def __repr__(self):
        """Return how the class record looks when printed."""
        return f"ClassRecord('{self._course_name}', students={len(self)})"
----- END -----


----- START -----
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
----- END -----

