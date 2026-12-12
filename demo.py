"""Demo of the gradeview library.

Run it with:  python demo.py
It prints the results on screen and saves every report and chart in the
outputs folder, so the results can also be seen on GitHub.
"""

import os

from gradeview import (
    ClassRecord,
    GradingScheme,
    TextReport,
    ChartReport,
    ComponentChartReport,
    GroupReport,
    RandomGrouper,
    BalancedGrouper,
    LevelGrouper,
)
from gradeview.utils import ph_remark, format_percent

OUTPUT_FOLDER = "outputs"


def main():
    os.makedirs(OUTPUT_FOLDER, exist_ok=True)

    print("=" * 50)
    print("       GRADEVIEW - CLASS RECORD ANALYSIS")
    print("=" * 50)

    # 1. The teacher sets how much each part and each term counts.
    scheme = GradingScheme(
        {"attendance": 10, "recitation": 10, "quizzes": 20, "assignments": 10, "pit": 20, "major_exam": 30},
        {"midterm": 50, "final": 50},
    )
    print("\n[1] GRADING SCHEME")
    print(scheme)

    # 2. Load the class record saved from Excel as a CSV file.
    record = ClassRecord.from_csv("sample_class_record.csv", "DS212", scheme)
    print("\n[2] CLASS RECORD")
    print(record)

    # 3. Results of the whole class.
    print("\n[3] CLASS RESULTS")
    print("Class average:", record.class_average())
    print("Passing rate:", format_percent(record.passing_rate()))
    print("Grade distribution:", record.grade_distribution())
    print("Class average per term:", record.term_averages())
    print("Class average per part:", record.component_averages())

    # 4. One student in detail.
    print("\n[4] ONE STUDENT IN DETAIL")
    student = record.find_student("S-001")
    print(student)
    for term, term_grade in student.term_grades().items():
        print(f"{term} grade: {term_grade} (USTP {student.ph_grade(term)})")
    print("Average per part:", student.component_averages())
    grade = student.ph_grade()
    print("Final rating:", student.average(), "| Letter grade:", student.letter_grade(), "| USTP grade:", grade, "-", ph_remark(grade))
    print("Needs the most help in:", student.weakest_component())

    # 5. Text report and charts, shown here and saved to the outputs folder.
    print("\n[5] TEXT REPORT")
    TextReport(record).generate()
    TextReport(record).save(os.path.join(OUTPUT_FOLDER, "class_report.txt"))
    ChartReport(record).save(os.path.join(OUTPUT_FOLDER, "final_ratings.png"))
    ComponentChartReport(record).save(os.path.join(OUTPUT_FOLDER, "component_averages.png"))

    # 6. Grouping: the same class divided into 6 groups in three ways.
    print("\n[6] GROUPING")
    groupers = {
        "random_groups": RandomGrouper(record, 6, seed=1),
        "balanced_groups": BalancedGrouper(record, 6),
        "level_groups": LevelGrouper(record, 6),
    }
    for name, grouper in groupers.items():
        groups = grouper.make_groups()
        print(f"{name}: difference between groups = {grouper.spread(groups)}")
        title = name.replace("_", " ").capitalize()
        GroupReport(record, groups, title).save(os.path.join(OUTPUT_FOLDER, f"{name}.txt"))

    print(f"\nAll reports and charts were saved in the '{OUTPUT_FOLDER}' folder.")


if __name__ == "__main__":
    main()
