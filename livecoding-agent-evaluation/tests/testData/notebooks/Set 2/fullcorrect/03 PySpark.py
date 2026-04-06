# Databricks notebook source
# MAGIC %md
# MAGIC
# MAGIC # Databricks Coding Challenge – Spark Optimization
# MAGIC
# MAGIC **Dataset**
# MAGIC
# MAGIC - **Path**: `/databricks-datasets/airlines/`  
# MAGIC - **Description**: Historical U.S. flight delay data, including carrier, route, and delay information. 
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC ## Optimize the Code
# MAGIC
# MAGIC Your task is to **optimize the PySpark code provided below**.
# MAGIC
# MAGIC **Objective:**
# MAGIC
# MAGIC - Assign the final transformed DataFrame to `finalDF`.  
# MAGIC - Write the result to `outputPath`.  
# MAGIC - Do **not** use any intermediate DataFrames or `createOrReplaceTempView`.  
# MAGIC - The final write operation must **not** rely on caching.  
# MAGIC
# MAGIC **Hint:** There are at least **six** possible optimizations that can be applied to the given code. 

# COMMAND ----------

# DBTITLE 1,Question
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, avg, udf, abs, length
from pyspark.sql.types import StringType
import pyspark.sql.functions as F


df = spark.read.csv("/databricks-datasets/airlines/part-00000", header=True, inferSchema=True).union(spark.read.csv("/databricks-datasets/airlines/part-00002", header=True, inferSchema=True)).union(spark.read.csv("/databricks-datasets/airlines/part-00003", header=True, inferSchema=True)).union(spark.read.csv("/databricks-datasets/airlines/part-00004", header=True, inferSchema=True))

df = df.coalesce(1)

@udf(returnType=StringType())
def delay_label(dep_delay):
    if dep_delay is None:
        return "Unknown"
    try:
        delay = float(dep_delay)
        if delay <= 0:
            return "On Time"
        elif delay <= 15:
            return "Slight Delay"
        else:
            return "Delayed"
    except:
        return "Unknown"

df = df.withColumn( "DepDelay", F.expr("try_cast(DepDelay as float)") )

df = df.withColumn("DepDelayAbs", abs(col("DepDelay"))) \
       .withColumn("DepDelayDouble", col("DepDelay") * 2) \
       .withColumn("DepDelaySquared", col("DepDelay") * col("DepDelay")) \
       .withColumn("CarrierLen", length(col("UniqueCarrier"))) \
       .withColumn("IsDelayed", (col("DepDelay") > 15).cast("int"))

finalDF = df.withColumn("delay_category", delay_label("DepDelay"))

carrier_lookup = spark.createDataFrame([
    ("AA", "American Airlines"),
    ("DL", "Delta Air Lines"),
    ("UA", "United Airlines"),
    ("WN", "Southwest Airlines")
], ["carrier_code", "carrier_name"])

joinedDF = finalDF.join(carrier_lookup, finalDF.UniqueCarrier == carrier_lookup.carrier_code, how="inner")
joinedDF = joinedDF.filter(col("DepDelay") > 10)

joinedDF.groupBy("carrier_name").agg(avg("DepDelay")).show()
joinedDF.groupBy("carrier_name").agg(avg("DepDelay")).collect()

display(joinedDF)

# COMMAND ----------

# MAGIC %md
# MAGIC ###Solution

# COMMAND ----------

# DBTITLE 1,Solution
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, avg, abs, length, when, broadcast
from pyspark.sql.types import StructType, StructField, StringType, IntegerType, FloatType
import pyspark.sql.functions as F

# Define schema explicitly 
schema = StructType([
    StructField("Year", IntegerType(), True),
    StructField("Month", IntegerType(), True),
    StructField("DayofMonth", IntegerType(), True),
    StructField("DayOfWeek", IntegerType(), True),
    StructField("DepTime", StringType(), True),
    StructField("CRSDepTime", StringType(), True),
    StructField("ArrTime", StringType(), True),
    StructField("CRSArrTime", StringType(), True),
    StructField("UniqueCarrier", StringType(), True),
    StructField("FlightNum", StringType(), True),
    StructField("TailNum", StringType(), True),
    StructField("ActualElapsedTime", StringType(), True),
    StructField("CRSElapsedTime", StringType(), True),
    StructField("AirTime", StringType(), True),
    StructField("ArrDelay", StringType(), True),
    StructField("DepDelay", StringType(), True),
    StructField("Origin", StringType(), True),
    StructField("Dest", StringType(), True),
    StructField("Distance", StringType(), True),
    StructField("TaxiIn", StringType(), True),
    StructField("TaxiOut", StringType(), True),
    StructField("Cancelled", StringType(), True),
    StructField("CancellationCode", StringType(), True),
    StructField("Diverted", StringType(), True),
    StructField("CarrierDelay", StringType(), True),
    StructField("WeatherDelay", StringType(), True),
    StructField("NASDelay", StringType(), True),
    StructField("SecurityDelay", StringType(), True),
    StructField("LateAircraftDelay", StringType(), True)
])

# Read All Files in Directory Instead of Multiple .union()

files_to_read = ["/databricks-datasets/airlines/part-00000","/databricks-datasets/airlines/part-00002","/databricks-datasets/airlines/part-00003","/databricks-datasets/airlines/part-00004"]
df = spark.read.csv(files_to_read, schema=schema, header=True)

# Avoid coalesce
df = df.coalesce(1)

#  Cast necessary column
df = df.withColumn( "DepDelay", F.expr("try_cast(DepDelay as float)") )

#  Use built-in expressions instead of UDF
df = df.withColumn(
    "delay_category",
    when(col("DepDelay").isNull(), "Unknown")
    .when(col("DepDelay") <= 0, "On Time")
    .when(col("DepDelay") <= 15, "Slight Delay")
    .otherwise("Delayed")
)

#  For Spark 3.4+: Use withColumns to add multiple new columns
df = df.withColumns({
    "DepDelayAbs": abs(col("DepDelay")),
    "DepDelayDouble": col("DepDelay") * 2,
    "DepDelaySquared": col("DepDelay") * col("DepDelay"),
    "CarrierLen": length(col("UniqueCarrier")),
    "IsDelayed": (col("DepDelay") > 15).cast("int")
})

# For Spark 3.2: Use select + alias
# df = df.select(
#     "*",
#     abs(col("DepDelay")).alias("DepDelayAbs"),
#     (col("DepDelay") * 2).alias("DepDelayDouble"),
#     (col("DepDelay") * col("DepDelay")).alias("DepDelaySquared"),
#     length(col("UniqueCarrier")).alias("CarrierLen"),
#     (col("DepDelay") > 15).cast("int").alias("IsDelayed")
# )

#  Filter before join to reduce data shuffle
filtered_df = df.filter(col("DepDelay") > 10)

#  Broadcast small dimension table for efficient join
carrier_lookup = spark.createDataFrame([
    ("AA", "American Airlines"),
    ("DL", "Delta Air Lines"),
    ("UA", "United Airlines"),
    ("WN", "Southwest Airlines")
], ["carrier_code", "carrier_name"])

joined_df = filtered_df.join(
    broadcast(carrier_lookup),
    filtered_df.UniqueCarrier == carrier_lookup.carrier_code,
    "inner"
)

#  Avoid unassigned repeated actions like show() collect()

#  Trigger action only when needed
display(joined_df)