# How gradeview is used: use cases

gradeview is made for **teachers and class advisers in the Philippines** who keep their class record in Excel or Google Sheets. They save it as a CSV file, and gradeview does the computing, grouping and reporting for them.

## Who uses it

| User | What they need |
|---|---|
| Subject teacher | Compute final grades from many class record entries without formula mistakes |
| Class adviser | See which students are at risk and in which part they are weak |
| Program head or coordinator | Compare how a whole class did in each part of the grading |
| Student organizations and tutors | Form fair study groups or tutoring groups |

## Use case 1: Computing term grades and the final rating (best use case)

**Situation:** A teacher has 30 students. In each term (Midterm and Final), every student has attendance, 3 recitations, 4 quizzes, 3 assignments, a PIT and a major exam, all with different highest possible scores. That is 26 scores per student. Computing the midterm grade, final term grade and final rating by hand or with long spreadsheet formulas takes hours and is easy to get wrong.

**With gradeview:**

```python
from gradeview import ClassRecord, GradingScheme, TextReport

scheme = GradingScheme(
    {"attendance": 10, "recitation": 10, "quizzes": 20, "assignments": 10, "pit": 20, "major_exam": 30},
    {"midterm": 50, "final": 50},
)
record = ClassRecord.from_csv("my_class_record.csv", "DS212", scheme)
TextReport(record).save("final_ratings.txt")
```

Every score is turned into a percent using the HPS row, each part is averaged, the part weights give the midterm grade and the final term grade, and the term weights give the final rating. Each student also gets a letter grade and a USTP grade (1.0 to 5.0) with the remark Passed, Conditional or Failed, for each term and for the final rating.

**Why this is the best use case:** it is the job every teacher has to do every term, it has the most steps where mistakes happen, and gradeview follows the same weights and the USTP grading table every time.

## Use case 2: Finding students who need help, early

**Situation:** The midterm is done but the final term has not started. The adviser wants to know who is at risk of failing and what to help them with.

```python
for student in record.failing_students():
    print(student.get_name(), student.term_grade("midterm"), "weakest part:", student.weakest_component())
```

Before the final term has any scores, the final rating is simply the midterm grade, so this works in the middle of the semester. Each student below 75 is listed with the part they are weakest in, such as the major exam or quizzes, so the teacher knows what kind of help to give before the final term.

## Use case 3: Fair groups for a group project (intelligent grouping)

**Situation:** A teacher needs 6 groups for a project. Random groups can put all the strong students together. In our sample class, random groups had averages up to **9.8 points apart**.

```python
from gradeview import BalancedGrouper, GroupReport

grouper = BalancedGrouper(record, 6)
groups = grouper.make_groups()
GroupReport(record, groups, "Project groups").save("project_groups.txt")
```

BalancedGrouper ranks the students and deals them out in a snake order, so every group gets a mix of high, middle and low performers. In the sample class, the group averages were only **1.71 points apart**.

## Use case 4: Remediation and enrichment groups

**Situation:** Before the final exam, the teacher wants to give a review session for students who are struggling and harder exercises for students who are ahead.

```python
from gradeview import LevelGrouper

groups = LevelGrouper(record, 3).make_groups()
```

Group 1 has the highest grades and the last group has the lowest, so each group can get the lesson it needs.

## Use case 5: Random groups for activities and recitation

**Situation:** The teacher wants quick random groups for a class activity, and wants to be able to make the same groups again later.

```python
from gradeview import RandomGrouper

groups = RandomGrouper(record, 5, seed=2026).make_groups()
```

Using the same seed gives the same groups again.

## Use case 6: Seeing which part and term is hardest for the class

**Situation:** The coordinator wants to know if the class struggled more with the major exams than with quizzes, and if the class improved after the midterm.

```python
from gradeview import ComponentChartReport

print(record.term_averages())         # {"midterm": 78.39, "final": 80.23}
print(record.component_averages())
ComponentChartReport(record).save("component_averages.png")
```

In the sample class, the major exam had the lowest class average (72.38), and the class improved from 78.39 in the midterm to 80.23 in the final term. This tells the teacher to review how the major exams were prepared or taught.

## What gradeview does not do

- It does not connect to the USTP portal or any school system. The teacher still enters the grades there.
- It does not store or upload grades. The CSV file stays on the teacher's computer.
- It does not decide grades on its own. The teacher sets the weights and checks the results.
