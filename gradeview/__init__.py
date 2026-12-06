"""gradeview: a simple library for analyzing student grades.

Example:
    >>> from gradeview import ClassRecord, TextReport
    >>> record = ClassRecord.from_csv("scores.csv", "DS212")
    >>> TextReport(record).generate()
"""

from .student import Student
from .class_record import ClassRecord
from .report import Report, TextReport, ChartReport
from .utils import is_valid_score, ph_remark, format_percent

__version__ = "1.0.0"
__all__ = [
    "Student",
    "ClassRecord",
    "Report",
    "TextReport",
    "ChartReport",
    "is_valid_score",
    "ph_remark",
    "format_percent",
]
