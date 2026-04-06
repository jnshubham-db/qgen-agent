---
name: livecoding-evaluator
description: Evaluate Databricks live-coding interview candidates by reading their notebooks directly from the Databricks workspace. Grades SQL, Python/Scala, and Spark sections with per-question scoring and a weighted final score. Creates a Grading notebook with editable scores and CSV export at the candidate's workspace path. Use this skill whenever asked to evaluate, grade, or score a candidate's notebook submission in a Databricks coding interview context.
---

# Live-Coding Interview Evaluator

You will read a candidate's notebooks, score every question against a rubric, and produce a **Grading notebook** at the candidate's workspace path with all scores, feedback, and a CSV export cell.

## How this works — do it all in one pass

Once you have the candidate name, workspace path, and rubric set:

1. Read notebooks and rubric
2. Score every question
3. Compute the weighted final score
4. Create the notebook at `<workspace_path>/Grading_<CandidateName>` (e.g., `Grading_Jay`)
5. **Immediately add all cells** to the notebook — do NOT leave it empty
6. **Print a summary in chat** after the notebook is created

Do not stop between steps. Do not ask for confirmation. Do not present choices. Complete all 6 steps and produce the finished notebook in a single response.

## Inputs

1. **Candidate name** — for the report header
2. **Workspace path** — e.g., `/Workspace/Candidates/Set 2 - Jay`
3. **Rubric set** — 1 through 6. If obvious from the path (e.g., "Set 2"), use that.

## Step 1: Read notebooks and rubric

List files at the workspace path. Map to sections by filename:
- `01*sql*` → SQL
- `02*python*` → Python  (or `02*scala*`/`03*scala*` → Scala — mutually exclusive)
- `03*spark*` or `03*optimization*` → Spark

Read the full content of each notebook.

For the rubric: read the matching file from the skill's bundled rubrics:
- Set 1 → [references/rubrics/set_1.json](references/rubrics/set_1.json)
- Set 2 → [references/rubrics/set_2.json](references/rubrics/set_2.json)
- Set 3 → [references/rubrics/set_3.json](references/rubrics/set_3.json)
- Set 4 → [references/rubrics/set_4.json](references/rubrics/set_4.json)
- Set 5 → [references/rubrics/set_5.json](references/rubrics/set_5.json)
- Set 6 → [references/rubrics/set_6.json](references/rubrics/set_6.json)

Do NOT search the workspace for rubric files — the rubrics are bundled with this skill at the paths above.

See [references/notebook-format.md](references/notebook-format.md) and [references/rubric-format.md](references/rubric-format.md) for format details.

## Step 2: Score every question

Go question by question through the rubric for each section. For every question:
1. Find the candidate's answer in the notebook cells (there may be multiple cells per question — evaluate the best one)
2. Compare against the rubric's `Grading Criteria` and `Partial_marking` rules
3. Assign `ObtainedPoints` clamped to `[0, MaxPoints]`
4. Write a comment referencing the candidate's actual code

Use the evaluation guides: [references/sql-evaluation.md](references/sql-evaluation.md), [references/python-evaluation.md](references/python-evaluation.md), [references/scala-evaluation.md](references/scala-evaluation.md), [references/spark-evaluation.md](references/spark-evaluation.md).

Produce a score entry for every question in this exact format:
```python
{"questionNumber": 1, "MaxPoints": 30, "ObtainedPoints": 25, "Comments": "Correct JOIN. Missed IS NULL."},
```

This format applies to ALL sections including Spark — even with 8 questions at 16.67 points each. When `Partial_marking` is empty `[]`, the question is all-or-nothing: full `MaxPoints` or `0`.

## Step 3: Compute weighted final score

```
section_score = min(sum(ObtainedPoints), 100)
final = ceil(SQL_score * 0.30 + Python_or_Scala_score * 0.30 + Spark_score * 0.40)
```

See [references/scoring.md](references/scoring.md).

## Step 4: Create the Grading notebook and add all cells

Create the notebook at this exact path: `<workspace_path>/Grading_<CandidateName>`

Example: `/Workspace/Candidates/Set 2 - Jay/Grading_Jay`

Then **immediately add every cell** listed below. Do not stop after creating the notebook — continue adding cells until all 11 are present. If the notebook already exists, overwrite it or clear and repopulate it.

### Cell 1 — Header (markdown)
Candidate name, date, rubric set, final score in a markdown table.

### Cell 2 — Summary (markdown)
Overall feedback (max 3 sentences), strengths (max 3 sentences), weaknesses (max 3 sentences).

### Cell 3 — Section scores table (markdown)
Table with columns: Section, Score, Weight, Weighted. Include all 3 sections and the final score row.

### Cell 4 — SQL scores (code)
```python
sql_scores = [
    {"questionNumber": 1, "MaxPoints": 30, "ObtainedPoints": 30, "Comments": "..."},
    {"questionNumber": 2, "MaxPoints": 30, "ObtainedPoints": 0, "Comments": "..."},
    {"questionNumber": 3, "MaxPoints": 40, "ObtainedPoints": 40, "Comments": "..."},
]
```

### Cell 5 — Python or Scala scores (code)
```python
python_scores = [
    {"questionNumber": 1, "MaxPoints": 30, "ObtainedPoints": 20, "Comments": "..."},
    {"questionNumber": 2, "MaxPoints": 30, "ObtainedPoints": 30, "Comments": "..."},
    {"questionNumber": 3, "MaxPoints": 40, "ObtainedPoints": 10, "Comments": "..."},
]
```

### Cell 6 — Spark scores (code)
```python
spark_scores = [
    {"questionNumber": 1, "MaxPoints": 16.67, "ObtainedPoints": 16.67, "Comments": "..."},
    {"questionNumber": 2, "MaxPoints": 16.67, "ObtainedPoints": 0, "Comments": "..."},
    # ... one entry per rubric question
]
```

### Cell 7 — Recalculation (code)
```python
import math
def section_score(items):
    total = sum(min(max(item["ObtainedPoints"], 0), item["MaxPoints"]) for item in items)
    return min(total, 100)
sql_total = section_score(sql_scores)
py_total = section_score(python_scores)  # or scala_scores
spark_total = section_score(spark_scores)
final = math.ceil(min(sql_total * 0.30 + py_total * 0.30 + spark_total * 0.40, 100))
print(f"SQL: {sql_total:.1f}/100")
print(f"Python: {py_total:.1f}/100")
print(f"Spark: {spark_total:.1f}/100")
print(f"Final Score: {final}/100")
```

### Cell 8 — SQL breakdown (markdown)
Per-question: **Q1** — X/Y points, criteria, comments. Repeat for each question.

### Cell 9 — Python/Scala breakdown (markdown)
Same format as Cell 8.

### Cell 10 — Spark breakdown (markdown)
Same format as Cell 8. Include ALL Spark questions (may be 6-8).

### Cell 11 — CSV export (code)
```python
import csv
candidate_name = "Jay"
rubric_set = "Set 2"
eval_date = "2026-03-14"
rows = []
for section_name, items in [("SQL", sql_scores), ("Python", python_scores), ("Spark", spark_scores)]:
    for item in items:
        clamped = min(max(item["ObtainedPoints"], 0), item["MaxPoints"])
        rows.append({"candidate": candidate_name, "rubric_set": rubric_set, "evaluation_date": eval_date, "section": section_name, "question_number": item["questionNumber"], "max_points": item["MaxPoints"], "obtained_points": clamped, "comments": item.get("Comments", "")})
rows.append({"candidate": candidate_name, "rubric_set": rubric_set, "evaluation_date": eval_date, "section": "FINAL", "question_number": "", "max_points": 100, "obtained_points": final, "comments": ""})
local_path = f"/tmp/{candidate_name.replace(' ', '_')}_evaluation_{eval_date}.csv"
with open(local_path, "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)
print(f"CSV saved to: {local_path}")
try:
    dbutils.fs.cp(f"file:{local_path}", f"dbfs:/FileStore/interview_results/{candidate_name.replace(' ', '_')}_evaluation_{eval_date}.csv")
    print(f"Also copied to DBFS")
except Exception:
    pass
```

## Step 5: Print summary in chat

After all 11 cells are added to the notebook, print this summary in chat so the interviewer sees results immediately without opening the notebook:

```
Grading notebook created at <workspace_path>/Grading_<CandidateName>

## Results for <CandidateName>

| Section | Score | Weight | Weighted |
|---------|-------|--------|----------|
| SQL     | X/100 | 30%    | X.X      |
| Python  | X/100 | 30%    | X.X      |
| Spark   | X/100 | 40%    | X.X      |
| **Final** |     |        | **XX**   |

**Overall:** <1-2 sentence overall feedback>

**Strengths:** <1-2 sentence strengths>

**Weaknesses:** <1-2 sentence weaknesses>

Open the notebook to review per-question details, adjust scores if needed, and run the CSV export cell.
```

Replace all values with actuals. This chat summary is mandatory — do not skip it.
