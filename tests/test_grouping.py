"""Unit tests for the grouping module."""

import unittest

from gradeview import (ClassRecord, Student, GradingScheme, Group, Grouper,
                       RandomGrouper, BalancedGrouper, LevelGrouper)


class TestGrouping(unittest.TestCase):

    def setUp(self):
        scheme = GradingScheme({"major_exam": 100}, {"midterm": 100})
        self.record = ClassRecord("DS212", scheme)
        # 6 students with final grades 95, 90, 85, 80, 75, 70
        for i, grade in enumerate([95, 90, 85, 80, 75, 70]):
            student = Student(f"Student {i + 1}", f"S{i + 1}", scheme)
            student.add_score("midterm", "major_exam", grade)
            self.record.add_student(student)

    def names(self, group):
        return [s.get_name() for s in group.get_members()]

    def test_group(self):
        group = Group("Group 1")
        self.assertEqual(group.average(), 0)
        for student in self.record.get_students()[:2]:
            group.add_member(student)
        self.assertEqual(len(group), 2)
        self.assertEqual(group.average(), 92.5)
        self.assertEqual(repr(group), "Group('Group 1', members=2, average=92.5)")

    def test_invalid_number_of_groups(self):
        with self.assertRaises(ValueError):
            BalancedGrouper(self.record, 0)
        with self.assertRaises(ValueError):
            BalancedGrouper(self.record, 7)

    def test_base_grouper(self):
        with self.assertRaises(NotImplementedError):
            Grouper(self.record, 2).make_groups()

    def test_random_grouper(self):
        groups = RandomGrouper(self.record, 2, seed=5).make_groups()
        self.assertEqual([len(g) for g in groups], [3, 3])
        again = RandomGrouper(self.record, 2, seed=5).make_groups()
        self.assertEqual(self.names(groups[0]), self.names(again[0]))
        everyone = self.names(groups[0]) + self.names(groups[1])
        self.assertEqual(sorted(everyone), sorted(s.get_name() for s in self.record.get_students()))

    def test_balanced_grouper(self):
        grouper = BalancedGrouper(self.record, 2)
        groups = grouper.make_groups()
        # snake order: 95 -> G1, 90 -> G2, 85 -> G2, 80 -> G1, 75 -> G1, 70 -> G2
        self.assertEqual(self.names(groups[0]), ["Student 1", "Student 4", "Student 5"])
        self.assertEqual(self.names(groups[1]), ["Student 2", "Student 3", "Student 6"])
        self.assertEqual(grouper.spread(groups), 1.66)  # 83.33 - 81.67

    def test_level_grouper(self):
        groups = LevelGrouper(self.record, 2).make_groups()
        self.assertEqual(self.names(groups[0]), ["Student 1", "Student 2", "Student 3"])
        self.assertEqual(groups[0].average(), 90.0)
        self.assertEqual(groups[1].average(), 75.0)

    def test_uneven_groups(self):
        groups = LevelGrouper(self.record, 4).make_groups()
        self.assertEqual([len(g) for g in groups], [2, 2, 1, 1])

    def test_balanced_is_fairer_than_level(self):
        balanced = BalancedGrouper(self.record, 2)
        level = LevelGrouper(self.record, 2)
        self.assertLess(balanced.spread(balanced.make_groups()), level.spread(level.make_groups()))


if __name__ == "__main__":
    unittest.main()
