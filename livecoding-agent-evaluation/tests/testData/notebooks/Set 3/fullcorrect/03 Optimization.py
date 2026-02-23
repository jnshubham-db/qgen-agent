# Databricks notebook source
# MAGIC %md
# MAGIC # Databricks Coding Challenge - Spark Optimization

# COMMAND ----------

# MAGIC %md **Question 1 (25 points):**
# MAGIC
# MAGIC Identify the performance bottleneck in the code below and optimize the following code. Correct any errors it may contain.

# COMMAND ----------

# DBTITLE 1,Solution
## Answer

from pyspark.sql.functions import pandas_udf
import pandas as pd
from pyspark.sql.functions import udf, col
from pyspark.sql.types import DoubleType

df = spark.range(0, 5000000).withColumn("value", col("id").cast("double")).drop("id")

# Inbuilt functions instead of udf
df_good = df.withColumn("result", col('value') ** 2)
df_good.show()


# COMMAND ----------

# MAGIC %md
# MAGIC **Question 2 (25 points):**
# MAGIC
# MAGIC The below process for reading JSON data is inefficient and can lead to performance overhead, requiring optimization to improve read efficiency.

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

# COMMAND ----------

# DBTITLE 1,Solution
##Answer

from pyspark.sql.types import StructType, StructField, StringType, ArrayType

schema = StructType([
    StructField("user", StructType([
        StructField("id", StringType()),
        StructField("tags", ArrayType(StringType()))
    ])),
    StructField("timestamp", StringType())
])

path = "/Volumes/workspace/default/interview_volume/sample_nested.json"
df_good = spark.read.schema(schema).json(path)
df_good.printSchema()
df_good.show()

# COMMAND ----------

# MAGIC %md
# MAGIC **Question 3 (50 points):**
# MAGIC
# MAGIC Below query ends up with `BroadcastNestedLoopJoin`. 
# MAGIC - Explain why `BroadcastNestedLoopJoin` is a performance bottleneck. (20)
# MAGIC - Optimize the query to avoid it. (30)

# COMMAND ----------

# DBTITLE 1,Solution
##Answer
from pyspark.sql import functions as F
from pyspark.sql import SparkSession
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, broadcast

# Create large table (10M rows)
large_df = spark.range(1, 10_000_000).withColumn("key", (col("id") % 1000))

# Create small table (1K rows)
small_df = spark.range(1, 1000).withColumn("key", (col("id") % 100))

# First join: key equality
join1 = large_df.join(F.broadcast(small_df), "key")

# Get unmatched keys using left anti join
unmatched_large = large_df.join(join1.select("key"), "key", "left_anti")

# Second join: id equality on unmatched data
join2 = unmatched_large.join(F.broadcast(small_df), "id")

# Combine results
optimized_result = join1.union(join2)

optimized_result.explain()

# COMMAND ----------

optimized_result.count()