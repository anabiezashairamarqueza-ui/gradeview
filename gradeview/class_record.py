"""The ClassRecord class: a group of students (composition)."""

import csv

from .grading import GradingScheme
from .student import Student


class ClassRecord:
    """A class record that holds many Student objects.

    This is composition: a ClassRecord is made up of Students.
    """

    PASSING_SCORE = 75

    def __init__(self, course_name, scheme=None):
        """Create an empty class record.

        Args:
            course_name (str): The name of the course, e.g. "DS212".
            scheme (GradingScheme, optional): The terms, parts and weights.
                If not given, the default scheme is used.
        """
        if scheme is None:
            scheme = GradingScheme()
        self._course_name = course_name
        self._scheme = scheme
        self._students = []

    @classmethod
    def from_csv(cls, path, course_name="Untitled course", scheme=None):
        """Create a ClassRecord from a CSV file saved from a class record.

        How the file must look:
            - Column 1 is the name and column 2 is the student ID.
            - Every other column is one score. Its name starts with the term,
              then the part, for example midterm_quizzes_1, midterm_attendance,
              final_major_exam.
            - The first row after the header can be the Highest Possible Score
              (HPS) of each column, with "HPS" as the name. If there is no HPS
              row, every score is treated as out of 100.
            - An empty cell means the student has no score there yet.

        Args:
            path (str): Path to the CSV file.
            course_name (str, optional): The name of the course.
            scheme (GradingScheme, optional): The terms, parts and weights.

        Returns:
            ClassRecord: A record filled with the students from the file.

        Raises:
            ValueError: If a score column does not match any term and part of the scheme.
        """
        record = cls(course_name, scheme)
        scheme = record.get_scheme()

        with open(path, newline="", encoding="utf-8") as file:
            reader = csv.reader(file)
            header = next(reader)
            rows = list(reader)

        # Find the term and part that each score column belongs to.
        columns = []
        for column_name in header[2:]:
            found = scheme.find_column(column_name)
            if found is None:
                raise ValueError(f"Column {column_name} does not match any term and part of the grading scheme.")
            columns.append(found)

        # Read the Highest Possible Score row, if there is one.
        max_scores = [100] * len(columns)
        if len(rows) > 0 and rows[0][0].strip().upper() == "HPS":
            max_scores = rows[0][2:]
            rows = rows[1:]

        for row in rows:
            student = Student(row[0], row[1], scheme)
            values = row[2:]
            for i in range(len(columns)):
                if values[i] != "":
                    term, component = columns[i]
                    student.add_score(term, component, values[i], max_scores[i])
            record.add_student(student)
        return record

    def get_course_name(self):
        """Return the course name."""
        return self._course_name

    def get_students(self):
        """Return the list of students."""
        return self._students

    def get_scheme(self):
        """Return the grading scheme used by this class record."""
        return self._scheme

    def add_student(self, student):
        """Add a student to the record.

        Args:
            student (Student): The student to add.

        Raises:
            ValueError: If a student with the same ID is already in the record,
                or the student uses a different grading scheme.
        """
        if student.get_scheme() != self._scheme:
            raise ValueError("The student must use the same grading scheme as the record")
        if student in self._students:
            raise ValueError("This student is already in the record")
        self._students.append(student)

    def class_average(self):
        """Return the average of all the students' final ratings."""
        if len(self._students) == 0:
            return 0
        total = 0
        for student in self._students:
            total = total + student.average()
        return round(total / len(self._students), 2)

    def top_students(self, n=3):
        """Return the n students with the highest final ratings.

        Args:
            n (int, optional): How many students to return. Defaults to 3.
        """
        ranked = sorted(self._students, reverse=True)
        return ranked[:n]

    def failing_students(self):
        """Return the students whose final rating is below the passing score."""
        failing = []
        for student in self._students:
            if student.average() < self.PASSING_SCORE:
                failing.append(student)
        return failing

    def passing_rate(self):
        """Return the percent of students whose final rating is passing."""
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

    def component_averages(self, term=None):
        """Return the class average of each part of the class record.

        This shows which part the whole class finds hardest.

        Args:
            term (str, optional): One term, for example "midterm". If not given,
                each part's average over all the terms.

        Returns:
            dict: For example {"quizzes": 78.5, "major_exam": 70.2, ...}.
        """
        averages = {}
        for component in self._scheme.get_components():
            if len(self._students) == 0:
                averages[component] = 0
                continue
            total = 0
            for student in self._students:
                total = total + student.component_averages(term)[component]
            averages[component] = round(total / len(self._students), 2)
        return averages

    def term_averages(self):
        """Return the class average of each term, for example {"midterm": 80.5, "final": 82.1}.

        A term that no student has scores in yet is None.
        """
        averages = {}
        for term in self._scheme.get_terms():
            grades = []
            for student in self._students:
                grade = student.term_grade(term)
                if grade is not None:
                    grades.append(grade)
            averages[term] = round(sum(grades) / len(grades), 2) if grades else None
        return averages

    def __len__(self):
        """Return the number of students, so len(record) works."""
        return len(self._students)

    def __repr__(self):
        """Return how the class record looks when printed."""
        return f"ClassRecord('{self._course_name}', students={len(self)})"
