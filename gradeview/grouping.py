"""Grouping: divide the students of a class record into groups.

Grouper is the parent class. Each child class makes groups in its own way
by changing make_groups() (polymorphism):

- RandomGrouper: random groups, like drawing names from a box.
- BalancedGrouper: "intelligent" groups where every group gets a fair mix of
  high, middle and low performers, so the groups have similar averages.
  Good for group projects and activities.
- LevelGrouper: students with similar grades are grouped together.
  Good for remediation or enrichment, where each group needs a different lesson.
"""

import random


class Group:
    """One group of students."""

    def __init__(self, name):
        """Create an empty group.

        Args:
            name (str): The group's name, for example "Group 1".
        """
        self._name = name
        self._members = []

    def get_name(self):
        """Return the group's name."""
        return self._name

    def get_members(self):
        """Return the list of students in the group."""
        return self._members

    def add_member(self, student):
        """Add a student to the group.

        Args:
            student (Student): The student to add.
        """
        self._members.append(student)

    def average(self):
        """Return the average final rating of the group, or 0 if it is empty."""
        if len(self._members) == 0:
            return 0
        total = 0
        for student in self._members:
            total = total + student.average()
        return round(total / len(self._members), 2)

    def __len__(self):
        """Return the number of members, so len(group) works."""
        return len(self._members)

    def __repr__(self):
        """Show the group, for example Group('Group 1', members=5, average=82.4)."""
        return f"Group('{self._name}', members={len(self)}, average={self.average()})"


class Grouper:
    """The parent class for all ways of making groups."""

    def __init__(self, record, number_of_groups):
        """Prepare to divide a class record into groups.

        Args:
            record (ClassRecord): The class record whose students will be grouped.
            number_of_groups (int): How many groups to make.

        Raises:
            ValueError: If there are fewer than 1 group or more groups than students.
        """
        if number_of_groups < 1:
            raise ValueError("There must be at least 1 group.")
        if number_of_groups > len(record):
            raise ValueError("There cannot be more groups than students.")
        self._record = record
        self._number_of_groups = number_of_groups

    def _empty_groups(self):
        """Return a list of empty groups named Group 1, Group 2, and so on."""
        groups = []
        for i in range(self._number_of_groups):
            groups.append(Group(f"Group {i + 1}"))
        return groups

    def make_groups(self):
        """Make the groups. Each child class writes its own version.

        Returns:
            list: A list of Group objects.
        """
        raise NotImplementedError("Use RandomGrouper, BalancedGrouper or LevelGrouper.")

    def spread(self, groups):
        """Return how far apart the group averages are (highest minus lowest).

        A small spread means the groups are fair compared to each other.

        Args:
            groups (list): The groups made by make_groups().
        """
        averages = []
        for group in groups:
            averages.append(group.average())
        return round(max(averages) - min(averages), 2)


class RandomGrouper(Grouper):
    """Makes random groups, like drawing names from a box."""

    def __init__(self, record, number_of_groups, seed=None):
        """Prepare to make random groups.

        Args:
            record (ClassRecord): The class record whose students will be grouped.
            number_of_groups (int): How many groups to make.
            seed (int, optional): Use the same seed to get the same groups again.
        """
        super().__init__(record, number_of_groups)
        self._seed = seed

    def make_groups(self):
        """Shuffle the students, then deal them out one by one like cards."""
        students = list(self._record.get_students())
        random.Random(self._seed).shuffle(students)
        groups = self._empty_groups()
        for i in range(len(students)):
            groups[i % len(groups)].add_member(students[i])
        return groups


class BalancedGrouper(Grouper):
    """Makes fair groups where each group has a mix of high and low performers."""

    def make_groups(self):
        """Rank the students, then deal them out in a snake order.

        With 3 groups the order is 1, 2, 3, 3, 2, 1, 1, 2, 3, and so on.
        The best student goes to Group 1, the second best to Group 2, and so on,
        then the order turns around so no group always gets the stronger pick.
        """
        ranked = sorted(self._record.get_students(), reverse=True)
        groups = self._empty_groups()
        forward = True
        position = 0
        for student in ranked:
            groups[position].add_member(student)
            if forward:
                if position == len(groups) - 1:
                    forward = False
                else:
                    position = position + 1
            else:
                if position == 0:
                    forward = True
                else:
                    position = position - 1
        return groups


class LevelGrouper(Grouper):
    """Puts students with similar grades in the same group."""

    def make_groups(self):
        """Rank the students, then cut the list into groups from top to bottom.

        Group 1 has the highest grades and the last group has the lowest,
        so a teacher can give each group the help it needs.
        """
        ranked = sorted(self._record.get_students(), reverse=True)
        groups = self._empty_groups()
        size, extra = divmod(len(ranked), len(groups))
        start = 0
        for i in range(len(groups)):
            end = start + size
            if i < extra:
                end = end + 1
            for student in ranked[start:end]:
                groups[i].add_member(student)
            start = end
        return groups
