"""Unit tests for the GradingScheme class."""

import unittest

from gradeview import GradingScheme, DEFAULT_WEIGHTS, DEFAULT_TERM_WEIGHTS


class TestGradingScheme(unittest.TestCase):

    def setUp(self):
        self.scheme = GradingScheme({"quizzes": 40, "major_exam": 60}, {"midterm": 40, "final": 60})

    def test_default_weights(self):
        scheme = GradingScheme()
        self.assertEqual(scheme.get_components(), list(DEFAULT_WEIGHTS.keys()))
        self.assertEqual(scheme.get_terms(), list(DEFAULT_TERM_WEIGHTS.keys()))
        self.assertEqual(scheme.get_weight("major_exam"), 30)
        self.assertEqual(scheme.get_term_weight("midterm"), 50)

    def test_custom_weights(self):
        self.assertEqual(self.scheme.get_components(), ["quizzes", "major_exam"])
        self.assertEqual(self.scheme.get_weight("quizzes"), 40)
        self.assertEqual(self.scheme.get_term_weight("final"), 60)

    def test_weights_must_add_up_to_100(self):
        with self.assertRaises(ValueError):
            GradingScheme({"quizzes": 30, "major_exam": 60})
        with self.assertRaises(ValueError):
            GradingScheme({"quizzes": -10, "major_exam": 110})
        with self.assertRaises(ValueError):
            GradingScheme(term_weights={"midterm": 50, "final": 40})

    def test_unknown_names(self):
        with self.assertRaises(KeyError):
            self.scheme.get_weight("homework")
        with self.assertRaises(KeyError):
            self.scheme.get_term_weight("prelim")

    def test_find_column(self):
        scheme = GradingScheme()
        self.assertEqual(scheme.find_column("midterm_quizzes_3"), ("midterm", "quizzes"))
        self.assertEqual(scheme.find_column("final_major_exam"), ("final", "major_exam"))
        self.assertEqual(scheme.find_column("midterm_attendance"), ("midterm", "attendance"))
        self.assertIsNone(scheme.find_column("quizzes_1"))
        self.assertIsNone(scheme.find_column("midterm_homework_1"))

    def test_compute_term_grade(self):
        # quizzes 80 x 40% + major exam 90 x 60% = 32 + 54 = 86
        self.assertEqual(self.scheme.compute({"quizzes": 80, "major_exam": 90}), 86.0)
        self.assertEqual(self.scheme.compute({"quizzes": 100}), 40.0)

    def test_compute_final_rating(self):
        # midterm 80 x 40% + final 90 x 60% = 32 + 54 = 86
        self.assertEqual(self.scheme.compute_final({"midterm": 80, "final": 90}), 86.0)
        # before the final term, the final rating is the midterm grade
        self.assertEqual(self.scheme.compute_final({"midterm": 80, "final": None}), 80.0)
        self.assertEqual(self.scheme.compute_final({}), 0)

    def test_repr_and_equal(self):
        self.assertEqual(repr(self.scheme), "GradingScheme(terms: midterm=40%, final=60% | parts: quizzes=40%, major_exam=60%)")
        self.assertEqual(self.scheme, GradingScheme({"quizzes": 40, "major_exam": 60}, {"midterm": 40, "final": 60}))
        self.assertNotEqual(self.scheme, GradingScheme())


if __name__ == "__main__":
    unittest.main()
