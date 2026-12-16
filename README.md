# gradeview

**PyPI:** https://pypi.org/project/gradeview/ · **GitHub:** https://github.com/anabiezashairamarqueza-ui/gradeview

A Python library for analyzing a **Philippine college class record**. It reads a class record with a **Midterm and a Final term**, each with attendance, recitation, quizzes, assignments, PIT and a major exam. It computes each student's **term grades and final rating**, letter grade and **USTP grade (1.0 to 5.0)**, finds students who need help, makes **fair student groups**, and saves reports and charts.

## Installation

```bash
pip install gradeview
```

gradeview needs Python 3.8 or newer. It also installs matplotlib, which it uses to draw the charts.

## What it does

- **Reads a real class record:** two grading periods (Midterm and Final), each with attendance, recitation, quizzes, assignments, PIT and a major exam, and many entries per part, each with its own Highest Possible Score (HPS)
- **Teacher-set weights:** for each part (for example attendance 10%, recitation 10%, quizzes 20%, assignments 10%, PIT 20%, major exam 30%) and for each term (for example midterm 50%, final 50%)
- **Grades:** midterm grade, final term grade, final rating, letter grade (A to F), USTP grade (1.0 to 5.0) and remark (Passed, Conditional, Failed)
- **Mid-semester ready:** before the final term has scores, the final rating is simply the midterm grade
- **Class results:** class average, passing rate, top students, students below passing, grade distribution, and the class average per term and per part
- **Finds where students need help:** the weakest part of each student
- **Grouping:** random groups, balanced mixed-ability groups, and same-level groups for remediation
- **Reports you can keep:** text reports and charts, shown on screen or saved to files

## Quick start

```python
from gradeview import ClassRecord, GradingScheme, TextReport, ChartReport, BalancedGrouper, GroupReport

# 1. Set how much each part and each term counts (each set must add up to 100)
scheme = GradingScheme(
    {"attendance": 10, "recitation": 10, "quizzes": 20, "assignments": 10, "pit": 20, "major_exam": 30},
    {"midterm": 50, "final": 50},
)

# 2. Load the class record saved from Excel as CSV
record = ClassRecord.from_csv("sample_class_record.csv", "DS212", scheme)

# 3. See the results
print(record.class_average())        # 79.31
print(record.passing_rate())         # 70.0
print(record.term_averages())        # {"midterm": 78.39, "final": 80.23}
print(record.component_averages())   # class average of each part

student = record.find_student("S-001")
print(student.term_grades())         # {"midterm": 64.99, "final": 69.42}
print(student.average(), student.letter_grade(), student.ph_grade())
print(student.weakest_component())   # the part this student needs help in

# 4. Make 6 fair groups
groups = BalancedGrouper(record, 6).make_groups()

# 5. Save reports and charts
TextReport(record).save("class_report.txt")
ChartReport(record).save("final_ratings.png")
GroupReport(record, groups, "Project groups").save("project_groups.txt")
```

## How to prepare the class record CSV

Save the class record from Excel or Google Sheets as a CSV file that looks like this:

| name | student_id | midterm_attendance | midterm_recitation_1 | midterm_quizzes_1 | midterm_assignments_1 | midterm_pit | midterm_major_exam | final_attendance | final_quizzes_1 | ... | final_major_exam |
|---|---|---|---|---|---|---|---|---|---|---|---|
| HPS | | 18 | 10 | 20 | 10 | 100 | 60 | 17 | 20 | ... | 80 |
| Student 01 | S-001 | 13 | 6 | 14 | 6 | 67 | 38 | 14 | 14 | ... | 48 |
| Student 02 | S-002 | 17 | 9 | 18 | 9 | 89 | 53 | 16 | 19 | ... | 70 |

- **Column 1** is the name and **column 2** is the student ID.
- **Every score column starts with its term, then its part,** such as `midterm_quizzes_1`, `midterm_attendance` or `final_major_exam`. You can have as many columns per part as you need.
- **Attendance** is the number of meetings attended, with the number of meetings as its HPS (for example 16 out of 18).
- **The HPS row** (Highest Possible Score) comes right after the header. A score of 18 with an HPS of 20 counts as 90%. Without an HPS row, every score is treated as out of 100.
- **An empty cell** means the student has no score there yet. It is skipped, not counted as zero.

## Sample outputs

These files were made by running `python demo.py` on the sample class record. They are saved in the [`outputs`](https://github.com/anabiezashairamarqueza-ui/gradeview/tree/main/outputs) folder, so you can see the results without running anything.

**Final rating of every student** (red line = passing grade of 75)

![Final ratings](https://raw.githubusercontent.com/anabiezashairamarqueza-ui/gradeview/main/outputs/final_ratings.png)

**Class average in each part of the class record, for the midterm and final term**

![Class average per part](https://raw.githubusercontent.com/anabiezashairamarqueza-ui/gradeview/main/outputs/component_averages.png)

**Text reports:**

- [class_report.txt](https://github.com/anabiezashairamarqueza-ui/gradeview/blob/main/outputs/class_report.txt): class average per term and part, passing rate, top students, and students below passing with their term grades and weakest part
- [balanced_groups.txt](https://github.com/anabiezashairamarqueza-ui/gradeview/blob/main/outputs/balanced_groups.txt): 6 fair groups, with group averages only **1.71** points apart
- [random_groups.txt](https://github.com/anabiezashairamarqueza-ui/gradeview/blob/main/outputs/random_groups.txt): 6 random groups, with group averages **9.8** points apart
- [level_groups.txt](https://github.com/anabiezashairamarqueza-ui/gradeview/blob/main/outputs/level_groups.txt): 6 groups from highest to lowest grades, for remediation

## Use cases

1. **Computing midterm grades, final term grades and final ratings** (the best use case): every score, weight and HPS handled the same way every time
2. **Finding students who need help early,** and in which part
3. **Fair groups for group projects** with BalancedGrouper
4. **Remediation and enrichment groups** with LevelGrouper
5. **Random groups for activities and recitation** with RandomGrouper
6. **Seeing which part of the grading is hardest** for the whole class

Each use case is explained with code in [docs/use_cases.md](https://github.com/anabiezashairamarqueza-ui/gradeview/blob/main/docs/use_cases.md).

## Class diagram

```mermaid
classDiagram
    class GradingScheme {
        -_weights : dict
        -_term_weights : dict
        +get_components() list
        +get_terms() list
        +get_weight(component) int
        +get_term_weight(term) int
        +find_column(column_name) tuple
        +compute(component_averages) float
        +compute_final(term_grades) float
    }
    class Student {
        -_name : str
        -_student_id : str
        -_scheme : GradingScheme
        -_scores : dict
        +add_score(term, component, score, max_score)
        +component_average(term, component) float
        +component_averages(term) dict
        +term_grade(term) float
        +term_grades() dict
        +average() float
        +letter_grade(term) str
        +ph_grade(term) float
        +highest_score() float
        +lowest_score() float
        +weakest_component() str
        +#95;#95;eq#95;#95;(other) bool
        +#95;#95;lt#95;#95;(other) bool
    }
    class ClassRecord {
        -_course_name : str
        -_scheme : GradingScheme
        -_students : list
        +from_csv(path, course_name, scheme)$ ClassRecord
        +add_student(student)
        +class_average() float
        +top_students(n) list
        +failing_students() list
        +passing_rate() float
        +find_student(student_id) Student
        +grade_distribution() dict
        +component_averages(term) dict
        +term_averages() dict
        +#95;#95;len#95;#95;() int
    }
    class Group {
        -_name : str
        -_members : list
        +add_member(student)
        +average() float
    }
    class Grouper {
        #_record : ClassRecord
        #_number_of_groups : int
        +make_groups() list
        +spread(groups) float
    }
    class RandomGrouper {
        +make_groups() list
    }
    class BalancedGrouper {
        +make_groups() list
    }
    class LevelGrouper {
        +make_groups() list
    }
    class Report {
        #_record : ClassRecord
        +generate()
        +save(path)
    }
    class TextReport {
        +generate()
        +save(path)
    }
    class ChartReport {
        +draw()
        +generate()
        +save(path)
    }
    class ComponentChartReport {
        +draw()
    }
    class GroupReport {
        -_groups : list
        +generate()
        +save(path)
    }

    ClassRecord "1" *-- "many" Student : contains
    ClassRecord --> GradingScheme : uses
    Student --> GradingScheme : uses
    Grouper <|-- RandomGrouper
    Grouper <|-- BalancedGrouper
    Grouper <|-- LevelGrouper
    Grouper --> ClassRecord : groups
    Group o-- Student : members
    Report <|-- TextReport
    Report <|-- ChartReport
    ChartReport <|-- ComponentChartReport
    Report <|-- GroupReport
    Report --> ClassRecord : reports on
```

## Sequence diagram

The order in which the methods are called, from loading the CSV to saving the reports, is shown in [docs/sequence_diagram.md](https://github.com/anabiezashairamarqueza-ui/gradeview/blob/main/docs/sequence_diagram.md). A plain text version is in [docs/sequence_diagram.txt](https://github.com/anabiezashairamarqueza-ui/gradeview/blob/main/docs/sequence_diagram.txt).

![Sequence diagram](https://raw.githubusercontent.com/anabiezashairamarqueza-ui/gradeview/main/docs/sequence_diagram.png)

## OOP concepts used

| Concept | Where |
|---|---|
| Encapsulation | Private attributes such as `_scores`, `_weights` and `_term_weights`, read through get methods. `add_score()` rejects scores above the HPS, and `GradingScheme` rejects weights that do not add up to 100 |
| Inheritance | `TextReport`, `ChartReport` and `GroupReport` inherit from `Report`. `ComponentChartReport` inherits from `ChartReport`. `RandomGrouper`, `BalancedGrouper` and `LevelGrouper` inherit from `Grouper` |
| Polymorphism | Each report has its own `generate()` and `save()`. Each grouper has its own `make_groups()` |
| Composition | A `ClassRecord` contains `Student` objects. A `Group` holds students. Students and the record use a `GradingScheme` |
| Dunder methods | `__repr__`, `__eq__`, `__lt__` (used to rank students) and `__len__` |
| Class method | `ClassRecord.from_csv()` builds a record from a file |

## Running the demo and the tests

```bash
pip install -e .                          # installs the package from the src folder
python demo.py                            # prints the results and saves them in the outputs folder
python -m unittest discover -s tests -v   # runs all 44 unit tests
```

In Google Colab, use `%run demo.py` so the charts appear.

## Project structure

```
gradeview/
├── src/
│   └── gradeview/
│       ├── __init__.py     # makes the classes easy to import, holds the version
│       ├── grading.py      # GradingScheme (term and part weights)
│       ├── student.py      # Student
│       ├── class_record.py # ClassRecord
│       ├── grouping.py     # Group, Grouper, RandomGrouper, BalancedGrouper, LevelGrouper
│       ├── report.py       # Report, TextReport, ChartReport, ComponentChartReport, GroupReport
│       └── utils.py        # helper functions
├── tests/                 # unit tests for each module
├── docs/                  # use cases and sequence diagram
├── outputs/               # reports and charts made by demo.py
├── demo.py
├── sample_class_record.csv
├── pyproject.toml
├── setup.py
├── requirements.txt
├── LICENSE
└── README.md
```

## Sample data

`sample_class_record.csv` is a **made-up class record** of 30 students, created only to show how gradeview works. The names, ID numbers and scores are not real, so no real student's grades are shared. It has a Midterm and a Final term with 13 score columns each: attendance, 3 recitations, 4 quizzes, 3 assignments, a PIT and a major exam. Two cells are empty on purpose (Student 07's midterm quiz 2 and Student 19's final assignment 2) to show how missing scores are handled.

## Contributors

| Member | Role | Main work |
|---|---|---|
| Añabieza, Shaira Marqueza T. | Group leader | Repository, GradingScheme (term and part weights), sample class record, documentation, sequence diagram, setup files, reviewing pull requests |
| Abragan, Ira Marie T. | Student class | Scores per term and part, term grades, final rating, weakest part |
| Catanus, Baby Grace L. | ClassRecord class | Reading the two-term class record with the HPS row, class average per term and part |
| Fiola, Hopelyn Grace B. | Reports | Saving reports, ComponentChartReport, GroupReport, sample outputs |
| Lauzon, Angel Janelle M. | Grouping and demo | Grouping module, demo.py |

## License

MIT License. See [LICENSE](https://github.com/anabiezashairamarqueza-ui/gradeview/blob/main/LICENSE).
