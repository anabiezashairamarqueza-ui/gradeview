"""The Student class: one student and their scores in each term and part of the class record."""

from .grading import GradingScheme


class Student:
    """A student with a name, an ID number and scores in each term and part.

    The scores are grouped first by term (midterm, final) and then by part
    (attendance, recitation, quizzes, ...). The attributes start with an
    underscore, which means they are private (encapsulation). Use the get
    methods to read them.
    """

    def __init__(self, name, student_id, scheme=None):
        """Create a student.

        Args:
            name (str): The student's full name.
            student_id (str): The student's ID number.
            scheme (GradingScheme, optional): The terms, parts and weights.
                If not given, the default scheme is used.
        """
        if scheme is None:
            scheme = GradingScheme()
        self._name = name
        self._student_id = student_id
        self._scheme = scheme
        self._scores = {}
        for term in scheme.get_terms():
            self._scores[term] = {}
            for component in scheme.get_components():
                self._scores[term][component] = []

    def get_name(self):
        """Return the student's name."""
        return self._name

    def get_student_id(self):
        """Return the student's ID number."""
        return self._student_id

    def get_scheme(self):
        """Return the student's grading scheme."""
        return self._scheme

    def get_scores(self, term=None, component=None):
        """Return the student's scores as percents.

        Args:
            term (str, optional): One term, for example "midterm". If not given,
                every term is included.
            component (str, optional): One part, for example "quizzes". If not
                given, every part is included.
        """
        terms = self._scores.keys() if term is None else [term]
        scores = []
        for t in terms:
            components = self._scores[t].keys() if component is None else [component]
            for c in components:
                scores.extend(self._scores[t][c])
        return scores

    def add_score(self, term, component, score, max_score=100):
        """Add one score to a term and part of the class record.

        The score is saved as a percent of the highest possible score (HPS),
        so 18 out of 20 is saved as 90.0.

        Args:
            term (str): The term, for example "midterm".
            component (str): The part, for example "quizzes".
            score (float): The score the student got.
            max_score (float, optional): The highest possible score. Defaults to 100.

        Raises:
            ValueError: If the term or part is not in the grading scheme, or the
                score is below 0 or above the highest possible score.
        """
        if term not in self._scores:
            raise ValueError(f"{term} is not a term in the grading scheme.")
        if component not in self._scores[term]:
            raise ValueError(f"{component} is not a part of the grading scheme.")
        score = float(score)
        max_score = float(max_score)
        if max_score <= 0:
            raise ValueError("The highest possible score must be more than 0.")
        if score < 0 or score > max_score:
            raise ValueError(f"Score must be from 0 to {max_score:g}.")
        self._scores[term][component].append(round(score / max_score * 100, 2))

    def component_average(self, term, component):
        """Return the average of one part in one term, or 0 if it has no scores.

        Args:
            term (str): The term, for example "midterm".
            component (str): The part, for example "quizzes".
        """
        scores = self._scores[term][component]
        if len(scores) == 0:
            return 0
        return round(sum(scores) / len(scores), 2)

    def component_averages(self, term=None):
        """Return the average of every part.

        Args:
            term (str, optional): One term. If not given, each part's average
                over all the terms that already have scores.

        Returns:
            dict: For example {"attendance": 95.0, "quizzes": 82.5, ...}.
        """
        averages = {}
        for component in self._scheme.get_components():
            if term is not None:
                averages[component] = self.component_average(term, component)
                continue
            values = []
            for t in self.terms_with_scores():
                values.append(self.component_average(t, component))
            averages[component] = round(sum(values) / len(values), 2) if values else 0
        return averages

    def terms_with_scores(self):
        """Return the terms that already have at least one score."""
        terms = []
        for term in self._scores:
            if len(self.get_scores(term)) > 0:
                terms.append(term)
        return terms

    def term_grade(self, term):
        """Return the grade for one term (for example the midterm grade), or None if it has no scores yet.

        Each part's average in the term is multiplied by its weight and added up.

        Args:
            term (str): The term, for example "midterm".
        """
        if len(self.get_scores(term)) == 0:
            return None
        return self._scheme.compute(self.component_averages(term))

    def term_grades(self):
        """Return the grade of every term, for example {"midterm": 84.5, "final": 88.0}."""
        grades = {}
        for term in self._scores:
            grades[term] = self.term_grade(term)
        return grades

    def average(self):
        """Return the final rating from 0 to 100.

        Each term grade is multiplied by its term weight and added up. A term
        with no scores yet is left out, so before the final term the final
        rating is the same as the midterm grade.
        """
        return self._scheme.compute_final(self.term_grades())

    def _grade_value(self, term):
        """Return the final rating, or the term grade if a term is given (0 if it has no scores)."""
        if term is None:
            return self.average()
        grade = self.term_grade(term)
        return 0 if grade is None else grade

    def letter_grade(self, term=None):
        """Return a letter grade from A to F.

        Args:
            term (str, optional): A term, for example "midterm". If not given,
                the final rating is used.
        """
        avg = self._grade_value(term)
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

    def ph_grade(self, term=None):
        """Return the USTP grade (1.0 to 5.0).

        This follows the grading table in the USTP Student Handbook:
        1.0 is the highest grade, 3.0 is the lowest passing grade,
        3.25 and 3.5 are conditional, and 3.75 and below mean failed.

        Args:
            term (str, optional): A term, for example "midterm". If not given,
                the final rating is used.
        """
        avg = self._grade_value(term)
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
        """Return the student's highest score in percent, or 0 if there are no scores."""
        scores = self.get_scores()
        if len(scores) == 0:
            return 0
        return max(scores)

    def lowest_score(self):
        """Return the student's lowest score in percent, or 0 if there are no scores."""
        scores = self.get_scores()
        if len(scores) == 0:
            return 0
        return min(scores)

    def weakest_component(self):
        """Return the part with the lowest average over all terms, to show where the student needs help."""
        averages = self.component_averages()
        return min(averages, key=averages.get)

    def __repr__(self):
        """Return how the student looks when printed."""
        return f"Student('{self._name}', final_rating={self.average()})"

    def __eq__(self, other):
        """Two students are equal if they have the same ID number."""
        if not isinstance(other, Student):
            return NotImplemented
        return self._student_id == other._student_id

    def __lt__(self, other):
        """A student is 'less than' another if their final rating is lower."""
        if not isinstance(other, Student):
            return NotImplemented
        return self.average() < other.average()
