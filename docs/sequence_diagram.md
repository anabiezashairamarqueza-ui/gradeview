# Sequence diagram

This diagram shows **the order** in which the classes and methods are called when a teacher uses gradeview, from loading the class record to saving the reports. Read it from top to bottom. A plain text version is in [sequence_diagram.txt](sequence_diagram.txt).

```mermaid
sequenceDiagram
    actor Teacher
    participant GS as GradingScheme
    participant CR as ClassRecord
    participant S as Student
    participant BG as BalancedGrouper
    participant G as Group
    participant R as TextReport / ChartReport

    Note over Teacher,R: 1. Set the weights and load the class record
    Teacher->>GS: GradingScheme(weights, term_weights)
    GS-->>Teacher: scheme (both sets of weights checked to add up to 100)
    Teacher->>CR: ClassRecord.from_csv(path, course, scheme)
    loop each score column
        CR->>GS: find_column(column_name)
        GS-->>CR: (term, part), e.g. ("midterm", "quizzes")
    end
    loop each student row
        CR->>S: Student(name, id, scheme)
        loop each score
            CR->>S: add_score(term, part, score, HPS)
        end
        CR->>CR: add_student(student)
    end
    CR-->>Teacher: record

    Note over Teacher,R: 2. Compute the results
    Teacher->>CR: class_average()
    loop each student
        CR->>S: average()
        loop each term (midterm, final)
            S->>S: term_grade(term)
            S->>GS: compute(part averages of the term)
            GS-->>S: term grade
        end
        S->>GS: compute_final(term grades)
        GS-->>S: final rating
        S-->>CR: final rating
    end
    CR-->>Teacher: class average

    Note over Teacher,R: 3. Make balanced groups
    Teacher->>BG: BalancedGrouper(record, 6)
    Teacher->>BG: make_groups()
    BG->>CR: get_students()
    BG->>BG: rank students (uses Student.__lt__)
    loop each student, in snake order
        BG->>G: add_member(student)
    end
    BG-->>Teacher: list of groups

    Note over Teacher,R: 4. Save the reports
    Teacher->>R: TextReport(record).save("outputs/class_report.txt")
    R->>CR: class_average(), component_averages(), top_students(), failing_students()
    R-->>Teacher: text file saved
    Teacher->>R: ChartReport(record).save("outputs/final_ratings.png")
    R->>S: average() for each student
    R-->>Teacher: chart saved
```
