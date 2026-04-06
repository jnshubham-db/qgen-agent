# Output: Evaluation Notebook

Generate a Databricks notebook in Python source format (`.py`). Save it to the candidate's workspace folder.

## Concrete example

Below is a complete example notebook for a candidate named Jay, rubric set 2, with Python as the second section. Replace the values with the actual evaluation results — but keep the exact structure, cell order, variable names, and dict format.

Every `# COMMAND ----------` starts a new cell. Every `# MAGIC %md` cell renders as markdown.

---

```python
# Databricks notebook source

# COMMAND ----------

# MAGIC %md
# MAGIC # Interview Evaluation Report
# MAGIC
# MAGIC | Field | Value |
# MAGIC |-------|-------|
# MAGIC | **Candidate** | Jay |
# MAGIC | **Date** | 2026-03-14 |
# MAGIC | **Rubric Set** | Set 2 |
# MAGIC | **Final Score** | **62/100** |

# COMMAND ----------

# MAGIC %md
# MAGIC ## Overall Summary
# MAGIC
# MAGIC **Overall Feedback**
# MAGIC
# MAGIC Jay demonstrated solid SQL fundamentals with correct use of window functions and joins, but struggled with Python pair-finding logic and missed several Spark optimizations. Not ready for a senior data engineering role without improvement in optimization techniques.
# MAGIC
# MAGIC **Strengths**
# MAGIC
# MAGIC Strong SQL skills across all three questions including DENSE_RANK and subqueries. Clean code structure and readable formatting throughout.
# MAGIC
# MAGIC **Weaknesses**
# MAGIC
# MAGIC Python pair-finding solution has structural errors producing wrong output. Spark section missed most optimizations — UDF not removed, coalesce not addressed, no predicate pushdown applied.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Section Scores
# MAGIC
# MAGIC | Section | Score | Weight | Weighted |
# MAGIC |---------|-------|--------|----------|
# MAGIC | SQL | 100/100 | 30% | 30.0 |
# MAGIC | Python | 45/100 | 30% | 13.5 |
# MAGIC | Spark | 50/100 | 40% | 20.0 |
# MAGIC | **Final (ceil)** | | | **64** |

# COMMAND ----------

# MAGIC %md
# MAGIC ---
# MAGIC ## Editable Scores
# MAGIC
# MAGIC Modify `ObtainedPoints` below to adjust scores. Then run the recalculation cell.

# COMMAND ----------

# SQL scores — edit ObtainedPoints as needed
sql_scores = [
    {"questionNumber": 1, "MaxPoints": 30, "ObtainedPoints": 30, "Comments": "Correct JOIN + HAVING for free-plan multi-day viewers."},
    {"questionNumber": 2, "MaxPoints": 30, "ObtainedPoints": 30, "Comments": "Correct DENSE_RANK with QUALIFY for most recent content per user."},
    {"questionNumber": 3, "MaxPoints": 40, "ObtainedPoints": 40, "Comments": "Correct CTE + ROW_NUMBER with proper tie-breaking."},
]

# COMMAND ----------

# Python scores — edit ObtainedPoints as needed
python_scores = [
    {"questionNumber": 1, "MaxPoints": 30, "ObtainedPoints": 20, "Comments": "Partial: masks first/last chars but frequency logic for single-occurrence chars is wrong."},
    {"questionNumber": 2, "MaxPoints": 30, "ObtainedPoints": 25, "Comments": "Uses formula instead of recursion as requested. Output correct, but approach doesn't match rubric."},
    {"questionNumber": 3, "MaxPoints": 40, "ObtainedPoints": 0, "Comments": "Code has structural errors, does not produce correct output for unique pairs."},
]

# COMMAND ----------

# Spark scores — edit ObtainedPoints as needed
spark_scores = [
    {"questionNumber": 1, "MaxPoints": 16.67, "ObtainedPoints": 16.67, "Comments": "Explicit schema provided for CSV read."},
    {"questionNumber": 2, "MaxPoints": 16.67, "ObtainedPoints": 0, "Comments": "Still uses multiple union() instead of reading directory/array of paths."},
    {"questionNumber": 3, "MaxPoints": 16.67, "ObtainedPoints": 0, "Comments": "coalesce(1) still present in code, not removed."},
    {"questionNumber": 4, "MaxPoints": 16.67, "ObtainedPoints": 16.67, "Comments": "Replaced multiple withColumn() calls with withColumns/select."},
    {"questionNumber": 5, "MaxPoints": 16.67, "ObtainedPoints": 0, "Comments": "Still using Python UDF for label column instead of built-in when()."},
    {"questionNumber": 6, "MaxPoints": 16.67, "ObtainedPoints": 16.67, "Comments": "Added broadcast() hint for small lookup table join."},
    {"questionNumber": 7, "MaxPoints": 16.67, "ObtainedPoints": 0, "Comments": "Filter applied after join, not before — no predicate pushdown."},
    {"questionNumber": 8, "MaxPoints": 16.67, "ObtainedPoints": 0, "Comments": "Unnecessary repartition before write not removed."},
]

# COMMAND ----------

# Recalculate scores — run after editing any scores above
import math

def section_score(items):
    """Sum ObtainedPoints (clamped to [0, MaxPoints] each), cap total at 100."""
    total = sum(min(max(item["ObtainedPoints"], 0), item["MaxPoints"]) for item in items)
    return min(total, 100)

sql_total   = section_score(sql_scores)
py_total    = section_score(python_scores)
spark_total = section_score(spark_scores)

final = math.ceil(min(sql_total * 0.30 + py_total * 0.30 + spark_total * 0.40, 100))

print(f"SQL:         {sql_total:.1f}/100")
print(f"Python:      {py_total:.1f}/100")
print(f"Spark:       {spark_total:.1f}/100")
print(f"Final Score: {final}/100")

# COMMAND ----------

# MAGIC %md
# MAGIC ---
# MAGIC ## SQL — Detailed Breakdown
# MAGIC
# MAGIC **Q1** — 30/30 points
# MAGIC
# MAGIC *Criteria:* Filters/Joins: free plan users watching multiple days.
# MAGIC
# MAGIC *Comments:* Correct JOIN + HAVING for free-plan multi-day viewers. Clean query structure.
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC **Q2** — 30/30 points
# MAGIC
# MAGIC *Criteria:* Window function: most recent content per user.
# MAGIC
# MAGIC *Comments:* Correct DENSE_RANK with QUALIFY. Output matches expected results.
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC **Q3** — 40/40 points
# MAGIC
# MAGIC *Criteria:* Window functions + subqueries: most watching users.
# MAGIC
# MAGIC *Comments:* Correct CTE + ROW_NUMBER with proper tie-breaking by user_id.

# COMMAND ----------

# MAGIC %md
# MAGIC ---
# MAGIC ## Python — Detailed Breakdown
# MAGIC
# MAGIC **Q1** — 20/30 points
# MAGIC
# MAGIC *Criteria:* Mask every character with '*'.
# MAGIC
# MAGIC *Comments:* Partial: masks first/last chars but frequency logic for single-occurrence chars is wrong. Awarded 20 pts for partial masking (Partial_marking: 20 pts for "Mask word except first and last character").
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC **Q2** — 25/30 points
# MAGIC
# MAGIC *Criteria:* Sum of first n natural numbers.
# MAGIC
# MAGIC *Comments:* Uses formula n*(n+1)/2 instead of recursion. Output correct. No rubric bonus for method, full credit minus 5 for not matching requested approach.
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC **Q3** — 0/40 points
# MAGIC
# MAGIC *Criteria:* Unique pairs summing to target.
# MAGIC
# MAGIC *Comments:* Code has structural errors: loop variable used as index, missing set for duplicate tracking. Does not produce correct output.

# COMMAND ----------

# MAGIC %md
# MAGIC ---
# MAGIC ## Spark — Detailed Breakdown
# MAGIC
# MAGIC **Q1** — 16.67/16.67 points
# MAGIC
# MAGIC *Criteria:* Explicit schema instead of inferSchema.
# MAGIC
# MAGIC *Comments:* Provided StructType schema for CSV read. Correct.
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC **Q2** — 0/16.67 points
# MAGIC
# MAGIC *Criteria:* Read directory/array of file paths vs multiple union().
# MAGIC
# MAGIC *Comments:* Still uses 3 separate read + union() calls instead of glob or array path.
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC **Q3** — 0/16.67 points
# MAGIC
# MAGIC *Criteria:* Remove coalesce.
# MAGIC
# MAGIC *Comments:* coalesce(1) still present, not removed.
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC **Q4** — 16.67/16.67 points
# MAGIC
# MAGIC *Criteria:* Use withColumns/select() vs multiple withColumn().
# MAGIC
# MAGIC *Comments:* Consolidated into select() chain. Correct.
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC **Q5** — 0/16.67 points
# MAGIC
# MAGIC *Criteria:* Avoid UDFs.
# MAGIC
# MAGIC *Comments:* Still using @udf decorator for label function. Should use F.when().
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC **Q6** — 16.67/16.67 points
# MAGIC
# MAGIC *Criteria:* Broadcast join for small lookup tables.
# MAGIC
# MAGIC *Comments:* Added broadcast(lookup_df) hint. Correct.
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC **Q7** — 0/16.67 points
# MAGIC
# MAGIC *Criteria:* Filter before join (predicate pushdown).
# MAGIC
# MAGIC *Comments:* Filter applied after the join, not pushed down before it.
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC **Q8** — 0/16.67 points
# MAGIC
# MAGIC *Criteria:* Remove unnecessary repartition while write.
# MAGIC
# MAGIC *Comments:* repartition(10) still present before write. Not removed.

# COMMAND ----------

# MAGIC %md
# MAGIC ---
# MAGIC ## Export Results to CSV

# COMMAND ----------

# Run this cell to export results as CSV
import csv

candidate_name = "Jay"
rubric_set     = "Set 2"
eval_date      = "2026-03-14"

rows = []
for section_name, items in [("SQL", sql_scores), ("Python", python_scores), ("Spark", spark_scores)]:
    for item in items:
        clamped = min(max(item["ObtainedPoints"], 0), item["MaxPoints"])
        rows.append({
            "candidate":       candidate_name,
            "rubric_set":      rubric_set,
            "evaluation_date": eval_date,
            "section":         section_name,
            "question_number": item["questionNumber"],
            "max_points":      item["MaxPoints"],
            "obtained_points": clamped,
            "comments":        item.get("Comments", ""),
        })

rows.append({
    "candidate":       candidate_name,
    "rubric_set":      rubric_set,
    "evaluation_date": eval_date,
    "section":         "FINAL",
    "question_number": "",
    "max_points":      100,
    "obtained_points": final,
    "comments":        "",
})

local_path = f"/tmp/{candidate_name.replace(' ', '_')}_evaluation_{eval_date}.csv"
dbfs_path  = f"dbfs:/FileStore/interview_results/{candidate_name.replace(' ', '_')}_evaluation_{eval_date}.csv"

with open(local_path, "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)

try:
    from pyspark.dbutils import DBUtils
    dbutils = DBUtils(spark)
    dbutils.fs.cp(f"file:{local_path}", dbfs_path)
    print(f"CSV saved to: {dbfs_path}")
    print(f"Download at: /files/interview_results/{candidate_name.replace(' ', '_')}_evaluation_{eval_date}.csv")
except Exception:
    print(f"CSV saved locally to: {local_path}")
```

---

## Key rules for generating this notebook

1. **Use the exact variable names**: `sql_scores`, `python_scores` (or `scala_scores`), `spark_scores`. Not `sql_score`, not `spark_results`, not custom names.

2. **Every score entry must be a dict with exactly these 4 keys**: `questionNumber`, `MaxPoints`, `ObtainedPoints`, `Comments`. No exceptions, no alternative formats. This applies to ALL sections including Spark — even when Spark has 6-8 questions with `MaxPoints` like `16.67`.

3. **questionNumber must match the rubric key** (1, 2, 3, ...). Do not use descriptive names like `"Schema"` or `"Broadcast"`.

4. **The recalculation cell must be included verbatim** (only changing `python_scores`/`scala_scores` to match the actual section).

5. **The CSV export cell must be included verbatim** (only changing the candidate_name, rubric_set, eval_date, and section variable name).

6. **Spark questions are all-or-nothing when `Partial_marking` is `[]`**. Award the full `MaxPoints` if the optimization is correctly applied, or `0` if it is not. Do not invent partial credit.

## If the exam uses Scala instead of Python

Replace `python_scores` with `scala_scores` in the editable score cell, the recalculation cell, and the CSV export cell. Replace "Python" with "Scala" in all markdown cells.
