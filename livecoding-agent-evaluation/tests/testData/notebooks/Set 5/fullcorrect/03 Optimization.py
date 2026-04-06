# Databricks notebook source
# MAGIC %md
# MAGIC
# MAGIC
# MAGIC # Databricks Coding Challenge – Spark Optimization (NYC Taxi)
# MAGIC
# MAGIC ## Dataset
# MAGIC
# MAGIC Use the NYC Taxi trips sample dataset (already available in Databricks):
# MAGIC
# MAGIC - **Table**: `samples.nyctaxi.trips`  
# MAGIC
# MAGIC | Column                | Type      | Description                                  |
# MAGIC |-----------------------|-----------|----------------------------------------------|
# MAGIC | `tpep_pickup_datetime`  | timestamp | Trip pickup timestamp                         |
# MAGIC | `tpep_dropoff_datetime` | timestamp | Trip dropoff timestamp                        |
# MAGIC | `trip_distance`         | double    | Distance of the trip (in miles)              |
# MAGIC | `fare_amount`           | double    | Total fare charged for the trip              |
# MAGIC | `pickup_zip`            | integer   | ZIP code of the pickup location              |
# MAGIC | `dropoff_zip`           | integer   | ZIP code of the dropoff location             |
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC ## Business Requirement
# MAGIC
# MAGIC For the year **2016**, compute **daily revenue metrics per pickup area (pickup_zip)**:
# MAGIC
# MAGIC - `total_trips`
# MAGIC - `total_fare_amount`
# MAGIC - `avg_trip_distance`
# MAGIC
# MAGIC Additionally:
# MAGIC
# MAGIC - **Exclude invalid records**, such as:
# MAGIC   - `trip_distance <= 0`
# MAGIC   - `fare_amount < 0`
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC ### Given (Intentionally Inefficient) Code
# MAGIC
# MAGIC Your goal is to **rewrite and optimize** the PySpark code below.
# MAGIC
# MAGIC As you rewrite the code, **identify and implement at least 5 performance optimizations**.
# MAGIC

# COMMAND ----------

# DBTITLE 1,Execute below - Code Setup
catalog_name = 'workspace'
schema_name = 'default'
volume_name = 'nyc_taxi'

full_volume_name = f'{catalog_name}.{schema_name}.{volume_name}'
df_output_path = f'dbfs:/Volumes/{catalog_name}/{schema_name}/{volume_name}/nyc_taxis'

spark.sql(f"create volume if not exists {full_volume_name}")

finalPath = df_output_path


# COMMAND ----------

# MAGIC %md
# MAGIC
# MAGIC ### Question 1: 
# MAGIC
# MAGIC The code is intended to read 2016 data from the `samples.nyctaxi.trips` table while excluding invalid records where `trip_distance <= 0` and `fare_amount < 0`. 
# MAGIC
# MAGIC The below solution is inefficient. Briefly explain what makes it inefficient, and then provide an optimized version of the code that:
# MAGIC - Filters only 2016 data.
# MAGIC - Excludes invalid records.
# MAGIC - Selects only the required columns
# MAGIC

# COMMAND ----------

# DBTITLE 1,Optimize Me
from pyspark.sql import functions as F

tripsDF = spark.read.table("samples.nyctaxi.trips")

allTrips = tripsDF.collect()

allTrips2016 = []
for r in allTrips:
    if r.tpep_pickup_datetime.year == 2016:
        if r.trip_distance > 0 and r.fare_amount >= 0:
            allTrips2016.append(r)

df2016 = spark.createDataFrame(allTrips2016)

# COMMAND ----------

# DBTITLE 1,Solution
#Solution
from pyspark.sql import functions as F

# Read once from the source table (lazy)
tripsDF = spark.read.table("samples.nyctaxi.trips")

# Column pruning + predicate pushdown + data-quality filters:
#    
#   1. - Filter to 2016.
#   2. - Only required columns.
#   3. - All work is done with Spark DataFrames. 
#   4. - Exclude invalid rows (distance <= 0, negative fare).
filteredDF = (
    tripsDF
    .select(
        "pickup_zip",           
        "tpep_pickup_datetime",
        "fare_amount",
        "trip_distance"
    )
    .where(F.year("tpep_pickup_datetime") == 2016)
    .where(
        (F.col("trip_distance") > 0) &
        (F.col("fare_amount") >= 0) 
    )
)

# COMMAND ----------

# MAGIC %md
# MAGIC ### Question 2:
# MAGIC In continuation of the above code, explain whether the `repartition` operation used below could become a performance bottleneck and why?
# MAGIC
# MAGIC Additionally, describe how you would `write` to the target Delta table so that only data for the `specified year i.e 2016` is `overwritten`, given that the target table contains data for multiple years and is partitioned by year. 

# COMMAND ----------

# DBTITLE 1,Optimize Me
df2016 = df2016.withColumn("pickup_date", F.to_date("tpep_pickup_datetime"))

df2016.createOrReplaceTempView("trips_2016")

# No need to change the transformation logic
aggDF = spark.sql("""
  SELECT
    pickup_zip,
    pickup_date,
    COUNT(*) AS total_trips,
    SUM(fare_amount) AS total_fare_amount,
    AVG(trip_distance) AS avg_trip_distance
  FROM trips_2016
  GROUP BY pickup_zip, pickup_date
""")

# Repartition
aggDF = aggDF.repartition(5000)

# Write output 
aggDF.write.mode("overwrite").format("delta").save(finalPath)

# COMMAND ----------

# MAGIC %md
# MAGIC ###Solution

# COMMAND ----------

# DBTITLE 1,Solution
#Solution

# Derive pickup_date 
withDateDF = filteredDF.withColumn(
    "pickup_date",
    F.to_date("tpep_pickup_datetime")
)

# Aggregate by pickup_area and pickup_date using DataFrame API
finalDF = (
    withDateDF
    .groupBy("pickup_zip", "pickup_date")
    .agg(
        F.count("*").alias("total_trips"),
        F.sum("fare_amount").alias("total_fare_amount"),
        F.avg("trip_distance").alias("avg_trip_distance"),
    )
)

# 5)  Reasonable partitioning before write if needed.
#    For example, partition by date to balance files.
#    Avoid extreme repartition values like repartition(5000).
# finalDF = finalDF.repartition("pickup_date")

# 6) Write result as partitioned Delta - To guarantee that only 2016 data is replaced, you should use a selective overwrite mechanism such as replaceWhere with a predicate like pickup_date >= '2016-01-01' AND pickup_date < '2017-01-01'
(
    finalDF
    .write
    .mode("overwrite")
    .format("delta")
    .option("replaceWhere", "pickup_date >= '2016-01-01' AND pickup_date < '2017-01-01'")
    .partitionBy("pickup_date")  
    .save(finalPath)
)
