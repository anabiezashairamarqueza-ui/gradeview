"""Report classes: show a ClassRecord as text or as a chart, on screen or saved to a file.

Report is the parent class. Each child class changes generate() and save()
in its own way (polymorphism):

- TextReport: a written summary of the class.
- ChartReport: a bar chart of every student's final rating.
- ComponentChartReport: a bar chart of the class average in each part, for each term.
- GroupReport: a written list of groups made by a Grouper.
"""

import matplotlib.pyplot as plt

from .utils import ph_remark


class Report:
    """The parent class for all reports."""

    def __init__(self, record):
        """Create a report for a class record.

        Args:
            record (ClassRecord): The class record to report on.
        """
        self._record = record

    def generate(self):
        """Show the report on screen. Each child class writes its own version."""
        print("This is a general report. Use one of the child classes.")

    def save(self, path):
        """Save the report to a file. Each child class writes its own version.

        Args:
            path (str): Where to save the file.
        """
        raise NotImplementedError("Use one of the child classes to save a report.")


class TextReport(Report):
    """A written summary of the class."""

    def build_text(self):
        """Return the summary as one string."""
        record = self._record
        lines = []
        lines.append(f"Class report: {record.get_course_name()}")
        lines.append(f"Students: {len(record)}")
        lines.append(f"Grading scheme: {record.get_scheme()}")
        lines.append(f"Class average (final rating): {record.class_average()}")
        lines.append(f"Passing rate: {record.passing_rate()}%")

        lines.append("")
        lines.append("Class average per term:")
        for term, average in record.term_averages().items():
            lines.append(f"  {term}: {average}")

        lines.append("")
        lines.append("Class average per part:")
        for component, average in record.component_averages().items():
            lines.append(f"  {component}: {average}")

        lines.append("")
        lines.append("Top students:")
        rank = 1
        for student in record.top_students():
            grade = student.ph_grade()
            lines.append(f"  {rank}. {student.get_name()} - {student.average()} ({student.letter_grade()}, {grade} {ph_remark(grade)})")
            rank = rank + 1

        lines.append("")
        failing = record.failing_students()
        lines.append(f"Below passing ({record.PASSING_SCORE}): {len(failing)}")
        for student in failing:
            terms = ", ".join(f"{t} {g}" for t, g in student.term_grades().items() if g is not None)
            lines.append(f"  - {student.get_name()} - {student.average()} ({terms}; needs help in {student.weakest_component()})")
        return "\n".join(lines)

    def generate(self):
        """Print the summary."""
        print(self.build_text())

    def save(self, path):
        """Save the summary to a text file.

        Args:
            path (str): Where to save the file, for example "outputs/class_report.txt".
        """
        with open(path, "w", encoding="utf-8") as file:
            file.write(self.build_text() + "\n")


class ChartReport(Report):
    """A bar chart of every student's final rating."""

    def draw(self):
        """Draw the chart and return the figure."""
        names = []
        grades = []
        for student in self._record.get_students():
            names.append(student.get_name())
            grades.append(student.average())

        figure = plt.figure(figsize=(10, 5))
        plt.bar(names, grades)
        plt.axhline(self._record.PASSING_SCORE, color="red", linestyle="--", label="Passing")
        plt.title(f"Final ratings: {self._record.get_course_name()}")
        plt.ylabel("Final rating")
        plt.ylim(0, 100)
        plt.xticks(rotation=45, ha="right")  # tilt the names so they do not overlap
        plt.legend()
        plt.tight_layout()
        return figure

    def generate(self):
        """Show the chart on screen."""
        self.draw()
        plt.show()

    def save(self, path):
        """Save the chart as a picture.

        Args:
            path (str): Where to save the file, for example "outputs/final_ratings.png".
        """
        figure = self.draw()
        figure.savefig(path, dpi=100)
        plt.close(figure)


class ComponentChartReport(ChartReport):
    """A bar chart of the class average in each part, with one bar for each term.

    It inherits from ChartReport, so it reuses generate() and save(),
    and only changes how the chart is drawn.
    """

    def draw(self):
        """Draw the chart and return the figure."""
        scheme = self._record.get_scheme()
        components = scheme.get_components()
        terms = scheme.get_terms()
        width = 0.8 / len(terms)

        figure = plt.figure(figsize=(10, 5))
        for i in range(len(terms)):
            averages = self._record.component_averages(terms[i])
            positions = [x + i * width for x in range(len(components))]
            heights = [averages[c] for c in components]
            bars = plt.bar(positions, heights, width, label=terms[i])
            plt.bar_label(bars, fontsize=8)

        labels = [f"{c}\n({scheme.get_weight(c)}%)" for c in components]
        plt.xticks([x + width * (len(terms) - 1) / 2 for x in range(len(components))], labels)
        plt.axhline(self._record.PASSING_SCORE, color="red", linestyle="--", label="Passing")
        plt.title(f"Class average per part and term: {self._record.get_course_name()}")
        plt.ylabel("Class average")
        plt.ylim(0, 110)  # leave room at the top for the legend
        plt.legend(loc="upper center", ncol=len(terms) + 1)
        plt.tight_layout()
        return figure


class GroupReport(Report):
    """A written list of groups made by a Grouper."""

    def __init__(self, record, groups, title="Groups"):
        """Create a report for a list of groups.

        Args:
            record (ClassRecord): The class record the groups came from.
            groups (list): The Group objects made by a Grouper.
            title (str, optional): The title at the top of the report.
        """
        super().__init__(record)
        self._groups = groups
        self._title = title

    def build_text(self):
        """Return the list of groups as one string."""
        lines = [f"{self._title}: {self._record.get_course_name()}"]
        averages = []
        for group in self._groups:
            averages.append(group.average())
            lines.append("")
            lines.append(f"{group.get_name()} (average {group.average()})")
            for student in group.get_members():
                lines.append(f"  - {student.get_name()} ({student.average()})")
        lines.append("")
        lines.append(f"Difference between the highest and lowest group average: {round(max(averages) - min(averages), 2)}")
        return "\n".join(lines)

    def generate(self):
        """Print the groups."""
        print(self.build_text())

    def save(self, path):
        """Save the groups to a text file.

        Args:
            path (str): Where to save the file, for example "outputs/balanced_groups.txt".
        """
        with open(path, "w", encoding="utf-8") as file:
            file.write(self.build_text() + "\n")
