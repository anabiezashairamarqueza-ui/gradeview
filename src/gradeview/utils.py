
"""Helper functions used by the gradeview library."""


def is_valid_score(score):
    """Return True if the score is a number from 0 to 100.

    Args:
        score: The value to check. It can be a number or a string like "85".
    """
    try:
        score = float(score)
    except (TypeError, ValueError):
        return False
    return 0 <= score <= 100


def ph_remark(grade):
    """Return the USTP remark for a grade from 1.0 to 5.0.

    Based on the USTP Student Handbook: 1.0 to 3.0 is passed,
    3.25 and 3.5 are conditional, and 3.75 and below are failed.

    Args:
        grade (float): A grade such as the one from Student.ph_grade().
    """
    if grade <= 3.0:
        return "Passed"
    elif grade <= 3.5:
        return "Conditional"
    else:
        return "Failed"


def format_percent(value):
    """Return a number as a percent string, for example 15.0 -> "15.0%"."""
    return f"{value}%"
