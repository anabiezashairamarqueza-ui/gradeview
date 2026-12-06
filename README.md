# gradeview

A Python library for analyzing student grades. Load a class record from a CSV file, then get averages, letter grades (A–F), Philippine grades (1.0–5.0), top students, students below passing, and a bar chart.

Built for the DS212 Object-Oriented Programming final project (DS2B-G5).

## Installation

You need Python 3.8 or newer. Install gradeview straight from GitHub:

```bash
pip install git+https://github.com/anabiezashairamarqueza-ui/gradeview.git
```

Or download the code and install it from the project folder:

```bash
git clone https://github.com/anabiezashairamarqueza-ui/gradeview.git
cd gradeview
pip install .
```

The only other library it needs is matplotlib, which pip installs for you (it is also listed in `requirements.txt`).

## Quick start

```python
from gradeview import ClassRecord, TextReport, ChartReport

record = ClassRecord.from_csv("sample_scores.csv", "DS212")

print(record.class_average())     # average of the whole class
print(record.top_students(3))     # the 3 highest averages
print(record.failing_students())  # students below 75

top = record.top_students(1)[0]
print(top.letter_grade(), top.ph_grade())  # e.g. B 1.75
print(top.highest_score(), top.lowest_score())

print(record.find_student("UCI-MAT-001"))  # look up a student by ID
print(record.grade_distribution())         # how many got A, B, C, D, F
print(record.passing_rate())               # percent of students passing

TextReport(record).generate()     # prints a summary
ChartReport(record).generate()    # draws a bar chart
```

Helper functions are in `gradeview.utils`:

```python
from gradeview import ph_remark, is_valid_score

ph_remark(1.75)        # "Passed"
ph_remark(3.25)        # "Conditional"
is_valid_score("85")   # True
```

The CSV needs a `name` column and a `student_id` column. Every other column is treated as a score from 0 to 100.

## Running the demo and the tests

```bash
python demo.py                          # prints a full report and shows a chart
python -m unittest discover -s tests -v # runs all the unit tests
```

In Google Colab, use `%run demo.py` so the chart appears.

## Project structure

```
gradeview/
├── gradeview/
│   ├── __init__.py       # makes the classes easy to import
│   ├── student.py        # Student class
│   ├── class_record.py   # ClassRecord class
│   ├── report.py         # Report, TextReport, ChartReport
│   └── utils.py          # helper functions
├── tests/                # unit tests for each part
├── demo.py               # demonstration script
├── sample_scores.csv     # sample data
├── pyproject.toml        # setup file for pip install
├── requirements.txt
├── LICENSE
└── README.md
```

## Sample data

`sample_scores.csv` contains real, anonymized grades of the first 20 students in the Mathematics class of the UCI Student Performance dataset. The original grades use Portugal's 0–20 scale, so we multiplied them by 5 to get scores from 0 to 100. The columns `period1`, `period2` and `final` are the first-period, second-period and final grades (G1, G2 and G3 in the original data). The students had no names in the dataset, so they are labeled Student 01 to Student 20.

Note: in Portugal the passing grade is 10 out of 20 (50 out of 100), while gradeview uses 75 by default, so most of these students show up as below passing.

Source: Cortez, P. (2008). *Student Performance* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5TG7T (licensed under CC BY 4.0).

## Class diagram

```mermaid
classDiagram
  class Student {
    -_name : str
    -_student_id : str
    -_scores : list
    +get_name() str
    +get_scores() list
    +add_score(score)
    +average() float
    +letter_grade() str
    +ph_grade() float
    +highest_score() float
    +lowest_score() float
    +__repr__() str
    +__eq__(other) bool
    +__lt__(other) bool
  }
  class ClassRecord {
    -_course_name : str
    -_students : list
    +from_csv(path)$ ClassRecord
    +add_student(student)
    +class_average() float
    +top_students(n) list
    +failing_students() list
    +passing_rate() float
    +find_student(student_id) Student
    +grade_distribution() dict
    +__len__() int
  }
  class Report {
    #_record : ClassRecord
    +generate()
  }
  class TextReport {
    +generate()
  }
  class ChartReport {
    +generate()
  }
  ClassRecord "1" *-- "many" Student : contains
  Report o-- ClassRecord : uses
  Report <|-- TextReport
  Report <|-- ChartReport
```

## OOP concepts used

| Concept | Where |
|---|---|
| Encapsulation | `Student` and `ClassRecord` keep their data private (`_scores`, `_students`) behind getter methods |
| Inheritance | `TextReport` and `ChartReport` inherit from `Report` |
| Polymorphism | Each report overrides `generate()` in its own way |
| Dunder methods | `__repr__`, `__eq__`, `__lt__`, `__len__` |
| Composition | A `ClassRecord` contains many `Student` objects |

## Contributors

DS2B-G5:

| Member | Role |
|---|---|
| Añabieza, Shaira Marqueza | Group leader: repository setup, real data, `ph_grade()`, setup files, README, integration test |
| Abragan, Ira Marie | `Student` class: `highest_score()`, `lowest_score()`, Student tests |
| Catanus, Baby Grace | `ClassRecord` class: `passing_rate()`, `find_student()`, `grade_distribution()`, ClassRecord tests |
| Fiola, Hopelyn Grace | `Report` classes: chart title and readable chart labels, Report tests |
| Lauzon, Angel Janelle | `demo.py`, helper functions in `utils.py`, utils tests |

## License

MIT
