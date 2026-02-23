# Databricks notebook source
# MAGIC %md
# MAGIC # Databricks Coding Challenge - Spark Optimization

# COMMAND ----------

# MAGIC %md **Question 1 (25 points):**
# MAGIC
# MAGIC Identify the performance bottleneck in the code below and optimize the following code. Correct any errors it may contain.

# Answer removed intentionally (wrong-1)
# COMMAND ----------

# MAGIC %md
# MAGIC **Question 2 (25 points):**
# MAGIC
# MAGIC The below process for reading JSON data is inefficient and can lead to performance overhead, requiring optimization to improve read efficiency.

# Intentionally broken answer (wrong-2)
this_is_invalid =
# COMMAND ----------

# DBTITLE 1,Code Setup - Execute below
sql = """
CREATE VOLUME IF NOT EXISTS workspace.default.interview_volume
"""
spark.sql(sql)

import json

nested_data = [
    {"user": {"id": "u1", "tags": ["a", "b"]}, "timestamp": "2024-01-01T10:00:00"},
    {"user": {"id": "u2", "tags": ["c"]}, "timestamp": "2024-01-01T11:00:00"}
]

path = "/Volumes/workspace/default/interview_volume/sample_nested.json"
payload = "\n".join(json.dumps(row) for row in nested_data)
dbutils.fs.put(path, payload, overwrite=True)

# Answer removed intentionally (wrong-3)
# Intentionally broken answer (wrong-4)
this_is_invalid =
# COMMAND ----------

# MAGIC %md
# MAGIC **Question 3 (50 points):**
# MAGIC
# MAGIC Below query ends up with `BroadcastNestedLoopJoin`. 
# MAGIC - Explain why `BroadcastNestedLoopJoin` is a performance bottleneck. (20)
# MAGIC - Optimize the query to avoid it. (30)

# Answer removed intentionally (wrong-5)
# COMMAND ----------

optimized_result.count()