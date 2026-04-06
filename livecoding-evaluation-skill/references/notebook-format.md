# Notebook Format and Parsing Rules

## Databricks notebook structure

Notebooks are in Databricks Python export format. Cells are separated by:

```
# COMMAND ----------
```

Two cell types exist:

1. **Markdown cells** — contain `# MAGIC %md` followed by rendered markdown. Question headings appear here (e.g., `## Question 1`, `### Question 2`).
2. **Code cells** — contain the candidate's code (SQL, Python, Scala, or PySpark).

## Question-to-answer mapping

Questions are identified by markdown cells containing a heading with the word "Question".

**Critical rule**: Between one question heading and the NEXT question heading, there may be MULTIPLE code cells. The candidate may have written their answer in ANY of these cells. All code cells between two consecutive question headings belong to that question's answer.

For each question:
- Examine EVERY code cell before the next question heading
- If a valid, substantive answer exists in ANY of those cells, evaluate the BEST answer found
- Only award 0 points if NONE of the cells contain a valid answer

### Cells to ignore when marking as unanswered

Do NOT mark a question as unanswered when these appear alongside a cell with the actual implementation:
- Placeholder comments only: `# Code here`, `-- Code below`, `// Code here`
- Empty initializations: `output = {}`, `output = []`, `result = None`
- Cells titled "Code here", "Your answer", or similar placeholders

### Common answer cell labels

Candidate answers may appear in cells titled:
- `Code here` / `Solution` / `ANSWER`
- `Optimize Me` (Spark — candidate may have edited the original cell directly)
- Any untitled code cell between two questions

For Spark notebooks: when an "Optimize Me" cell shows original unoptimized code and a separate "Solution" cell shows the optimized version, evaluate the Solution cell. If the candidate wrote their optimization directly in the "Optimize Me" cell, evaluate that instead.

## Rubric-to-question alignment

The rubric and notebook share the SAME sequential question ordering:
- Rubric key `"1"` → FIRST question in the notebook
- Rubric key `"2"` → SECOND question in the notebook
- Rubric key `"3"` → THIRD question in the notebook
- And so on

Match each rubric entry to the notebook question at the same ordinal position — do not match by question text or topic.

## Example cell structure

```python
# MAGIC %md
# ## Question 1
# Write a SQL query to find the top 5 customers by spend.

# COMMAND ----------
# Code here

# COMMAND ----------
SELECT customer_id, SUM(amount) AS total_spend
FROM orders
GROUP BY customer_id
ORDER BY total_spend DESC
LIMIT 5

# COMMAND ----------
# MAGIC %md
# ## Question 2
# ...
```

In this example, both code cells belong to Question 1. The first cell is a placeholder (`# Code here`) — it should be ignored. The second cell contains the candidate's actual answer and should be evaluated.
