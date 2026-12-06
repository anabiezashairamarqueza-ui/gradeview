
"""Unit tests for the helper functions."""

import unittest

from gradeview.utils import is_valid_score, ph_remark, format_percent


class TestUtils(unittest.TestCase):

    def test_is_valid_score(self):
        self.assertTrue(is_valid_score(0))
        self.assertTrue(is_valid_score("85"))
        self.assertTrue(is_valid_score(100))
        self.assertFalse(is_valid_score(101))
        self.assertFalse(is_valid_score(-5))
        self.assertFalse(is_valid_score("abc"))

    def test_ph_remark(self):
        self.assertEqual(ph_remark(1.0), "Passed")
        self.assertEqual(ph_remark(3.0), "Passed")
        self.assertEqual(ph_remark(3.25), "Conditional")
        self.assertEqual(ph_remark(3.5), "Conditional")
        self.assertEqual(ph_remark(3.75), "Failed")
        self.assertEqual(ph_remark(5.0), "Failed")

    def test_format_percent(self):
        self.assertEqual(format_percent(15.0), "15.0%")


if __name__ == "__main__":
    unittest.main()
