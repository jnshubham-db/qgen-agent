# Accessing Candidate Notebooks from Databricks Workspace

The core advantage of this skill in Databricks Assistant is that notebooks are read **directly from the workspace** — no DBC download, no file upload, no conversion needed.

## How notebooks are organized

After a candidate completes their interview session, their notebooks live in the Databricks workspace at a path like:

```
/Shared/Interviews/<CandidateName>/
├── 01-SQL
├── 02-Python      (or 02-Scala)
└── 03-Spark
```

The exact path depends on how the interview was administered. Common patterns:

| Scenario | Workspace path |
|----------|---------------|
| Standard shared folder | `/Shared/Interviews/<CandidateName>/` |
| Interviewer's personal folder | `/Users/<interviewer_email>/Interviews/<CandidateName>/` |
| Custom dest dir | `<dest_dir>/<CandidateName>/` |

If the interviewer doesn't provide a path, ask: "Where are the candidate's notebooks in the workspace?"

## Reading notebook content

In Databricks Assistant, use the workspace file browser or workspace API to read notebook content. The notebooks will be in Python export format (`.py`), with cells separated by `# COMMAND ----------`.

If accessing via the Databricks SDK or API:

```python
# Using Databricks SDK
from databricks.sdk import WorkspaceClient

w = WorkspaceClient()
# List notebooks in the candidate's folder
objects = list(w.workspace.list("/Shared/Interviews/JohnDoe"))

# Download notebook content
with w.workspace.download("/Shared/Interviews/JohnDoe/01-SQL") as f:
    content = f.read().decode("utf-8")
```

## Mapping notebooks to sections

Once you have the list of notebook paths, match them to evaluation sections using filename patterns:

```
01*sql*        → SQL section
02*python*     → Python section
02*scala*      → Scala section  (mutually exclusive with Python)
03*scala*      → Scala section  (alternative position)
03*spark*      → Spark section
03*optimiz*    → Spark section  (alternative naming)
```

Use case-insensitive matching. For example:
- `01-SQL-Assessment` → SQL
- `02-Python-Questions` → Python
- `03-Spark-Optimization` → Spark

## What to do if notebooks are not found

If the expected notebooks are not at the provided path:

1. Check if there's a subdirectory with the candidate's name
2. Ask the interviewer to confirm the exact workspace path
3. Check alternate common paths (`/Shared/`, `/Users/`, custom paths)

Do not proceed with the evaluation if notebook content cannot be retrieved — the rubric mapping depends on all active sections being readable.

## No DBC needed

The legacy workflow required exporting notebooks as a `.dbc` archive and uploading it. Working natively in Databricks Assistant eliminates this step entirely. The notebooks are already in the workspace from the interview session — just read them directly.
