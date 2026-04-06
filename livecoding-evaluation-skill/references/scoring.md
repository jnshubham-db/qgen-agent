# Scoring Formula

## Section weights

| Section | Weight |
|---------|--------|
| SQL | 30% |
| Python **or** Scala | 30% |
| Spark | 40% |

Python and Scala are mutually exclusive — only one is active per exam. The weights always sum to 100%.

## Per-section score

For each section:

1. Clamp each question's ObtainedPoints to `[0, MaxPoints]`
2. Sum the clamped ObtainedPoints across all questions
3. Cap the section score at 100

```
section_score = min(sum(max(0, min(ObtainedPoints, MaxPoints)) for each question), 100)
```

Raw obtained points are used directly — NOT as a percentage. If a section has 120 total max points and the candidate earns 95, the section score is 95 (not 79%).

## Final score

```
final_score = ceil(SQL_score × 0.30 + (Python or Scala)_score × 0.30 + Spark_score × 0.40)
```

The final score is capped at 100 and rounded up (ceiling).

## Example

| Section | Obtained | Max | Section Score | Weight | Weighted |
|---------|----------|-----|---------------|--------|----------|
| SQL | 75 | 100 | 75 | 0.30 | 22.5 |
| Python | 60 | 100 | 60 | 0.30 | 18.0 |
| Spark | 80 | 100 | 80 | 0.40 | 32.0 |
| **Final** | | | | | **ceil(72.5) = 73** |

## Point clamping at every stage

- Per-question: `ObtainedPoints = max(0, min(ObtainedPoints, MaxPoints))`
- Per-section: `section_score = min(sum, 100)`
- Final: `final_score = ceil(min(weighted_sum, 100))`

Never let a negative partial marking deduction push a question below 0, and never let a section score exceed 100.
