"""gradeview: a library for analyzing a Philippine college class record.

It reads a class record with a midterm and a final term, each with attendance,
recitation, quizzes, assignments, PIT and a major exam. It computes each
student's term grades and final rating, letter grade and USTP grade, groups
students, and saves reports and charts.

Example:
    >>> from gradeview import ClassRecord, TextReport
    >>> record = ClassRecord.from_csv("sample_class_record.csv", "DS212")
    >>> TextReport(record).generate()
"""

from .grading import GradingScheme, DEFAULT_WEIGHTS, DEFAULT_TERM_WEIGHTS
from .student import Student
from .class_record import ClassRecord
from .grouping import Group, Grouper, RandomGrouper, BalancedGrouper, LevelGrouper
from .report import Report, TextReport, ChartReport, ComponentChartReport, GroupReport
from .utils import is_valid_score, ph_remark, format_percent

__version__ = "2.0.0"
__all__ = [
    "GradingScheme",
    "DEFAULT_WEIGHTS",
    "DEFAULT_TERM_WEIGHTS",
    "Student",
    "ClassRecord",
    "Group",
    "Grouper",
    "RandomGrouper",
    "BalancedGrouper",
    "LevelGrouper",
    "Report",
    "TextReport",
    "ChartReport",
    "ComponentChartReport",
    "GroupReport",
    "is_valid_score",
    "ph_remark",
    "format_percent",
]
