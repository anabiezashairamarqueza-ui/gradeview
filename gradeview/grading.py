"""The GradingScheme class: how a Philippine college class record is computed.

A class record is divided into grading periods (terms), usually a Midterm and a
Final term. In each term the student gets scores in several parts, such as
attendance, recitation, quizzes, assignments, the PIT (Performance Innovative
Task) and the major exam. Each part has a weight, and each term has a weight.

    Term grade   = each part's average x its weight, added together
    Final rating = each term grade x its term weight, added together

Teachers do not all use the same weights, so the teacher sets them here.
"""

# The weights of each part of a term, used when the teacher does not give their own.
DEFAULT_WEIGHTS = {
    "attendance": 10,
    "recitation": 10,
    "quizzes": 20,
    "assignments": 10,
    "pit": 20,
    "major_exam": 30,
}

# The weights of each grading period, used when the teacher does not give their own.
DEFAULT_TERM_WEIGHTS = {
    "midterm": 50,
    "final": 50,
}


def _check_weights(weights, what):
    """Raise ValueError if a weight is negative or the weights do not add up to 100."""
    total = 0
    for name, weight in weights.items():
        if weight < 0:
            raise ValueError(f"The weight of {name} cannot be negative.")
        total = total + weight
    if total != 100:
        raise ValueError(f"The {what} weights must add up to 100, not {total}.")


class GradingScheme:
    """The terms and parts of a class record, and how much each one counts.

    Example:
        >>> scheme = GradingScheme({"quizzes": 40, "major_exam": 60}, {"midterm": 40, "final": 60})
        >>> scheme.get_weight("major_exam")
        60
    """

    def __init__(self, weights=None, term_weights=None):
        """Create a grading scheme.

        Args:
            weights (dict, optional): Each part's name and its weight in percent,
                for example {"quizzes": 40, "major_exam": 60}. Must add up to 100.
                If not given, DEFAULT_WEIGHTS is used.
            term_weights (dict, optional): Each term's name and its weight in percent,
                for example {"midterm": 40, "final": 60}. Must add up to 100.
                If not given, DEFAULT_TERM_WEIGHTS is used.

        Raises:
            ValueError: If a weight is negative or the weights do not add up to 100.
        """
        if weights is None:
            weights = DEFAULT_WEIGHTS
        if term_weights is None:
            term_weights = DEFAULT_TERM_WEIGHTS
        _check_weights(weights, "part")
        _check_weights(term_weights, "term")
        self._weights = dict(weights)
        self._term_weights = dict(term_weights)

    def get_components(self):
        """Return the names of the parts, for example ["attendance", "quizzes", ...]."""
        return list(self._weights.keys())

    def get_terms(self):
        """Return the names of the terms, for example ["midterm", "final"]."""
        return list(self._term_weights.keys())

    def get_weight(self, component):
        """Return the weight of one part in percent.

        Args:
            component (str): The name of the part, for example "quizzes".

        Raises:
            KeyError: If the part is not in this grading scheme.
        """
        if component not in self._weights:
            raise KeyError(f"{component} is not in this grading scheme.")
        return self._weights[component]

    def get_term_weight(self, term):
        """Return the weight of one term in percent.

        Args:
            term (str): The name of the term, for example "midterm".

        Raises:
            KeyError: If the term is not in this grading scheme.
        """
        if term not in self._term_weights:
            raise KeyError(f"{term} is not in this grading scheme.")
        return self._term_weights[term]

    def find_column(self, column_name):
        """Return the term and part that a CSV column belongs to, or None.

        A column name starts with its term, then its part, for example
        "midterm_quizzes_2" belongs to ("midterm", "quizzes") and
        "final_major_exam" belongs to ("final", "major_exam").

        Args:
            column_name (str): A column name from the CSV file.

        Returns:
            tuple: (term, part), or None if the column does not match.
        """
        for term in self._term_weights:
            prefix = term + "_"
            if column_name.startswith(prefix):
                rest = column_name[len(prefix):]
                for component in self._weights:
                    if rest.startswith(component):
                        return (term, component)
        return None

    def compute(self, component_averages):
        """Combine the average of each part into one term grade.

        Example: quizzes 80 x 40% + major exam 90 x 60% = 32 + 54 = 86.

        Args:
            component_averages (dict): Each part's average from 0 to 100.
                A missing part counts as 0.

        Returns:
            float: The term grade from 0 to 100, rounded to 2 decimals.
        """
        total = 0
        for component, weight in self._weights.items():
            total = total + component_averages.get(component, 0) * weight / 100
        return round(total, 2)

    def compute_final(self, term_grades):
        """Combine the term grades into the final rating.

        A term with no grade yet (None or missing) is left out, and the other
        terms' weights are scaled up. So in the middle of the semester, before
        the final term, the final rating is just the midterm grade.

        Args:
            term_grades (dict): Each term's grade from 0 to 100, or None.

        Returns:
            float: The final rating from 0 to 100, rounded to 2 decimals.
        """
        total = 0
        used_weight = 0
        for term, weight in self._term_weights.items():
            grade = term_grades.get(term)
            if grade is not None:
                total = total + grade * weight
                used_weight = used_weight + weight
        if used_weight == 0:
            return 0
        return round(total / used_weight, 2)

    def __repr__(self):
        """Show the scheme, for example GradingScheme(terms: midterm=50% ..., parts: quizzes=20% ...)."""
        terms = ", ".join(f"{t}={w}%" for t, w in self._term_weights.items())
        parts = ", ".join(f"{c}={w}%" for c, w in self._weights.items())
        return f"GradingScheme(terms: {terms} | parts: {parts})"

    def __eq__(self, other):
        """Two schemes are equal if they have the same terms, parts and weights."""
        if not isinstance(other, GradingScheme):
            return NotImplemented
        return self._weights == other._weights and self._term_weights == other._term_weights
