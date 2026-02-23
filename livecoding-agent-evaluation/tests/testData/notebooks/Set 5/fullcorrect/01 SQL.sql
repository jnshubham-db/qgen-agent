-- Databricks notebook source
-- MAGIC %md 
-- MAGIC
-- MAGIC # Databricks Coding Challenge - SQL
-- MAGIC ##### Note: All questions should be done using SQL language

-- COMMAND ----------

-- MAGIC %md 
-- MAGIC
-- MAGIC ### Part A: Understanding the data set 
-- MAGIC
-- MAGIC Use the **`nyctaxi` trips** dataset (available as `samples.nyctaxi.trips`) for these three SQL practice questions. Each question increases in complexity and can be run in Databricks SQL.
-- MAGIC
-- MAGIC **Dataset info:**
-- MAGIC
-- MAGIC - **Table**: `samples.nyctaxi.trips`  
-- MAGIC
-- MAGIC | Column                | Type      | Description                                  |
-- MAGIC |-----------------------|-----------|----------------------------------------------|
-- MAGIC | `tpep_pickup_datetime`  | timestamp | Trip pickup timestamp                         |
-- MAGIC | `tpep_dropoff_datetime` | timestamp | Trip dropoff timestamp                        |
-- MAGIC | `trip_distance`         | double    | Distance of the trip (in miles)              |
-- MAGIC | `fare_amount`           | double    | Total fare charged for the trip              |
-- MAGIC | `pickup_zip`            | integer   | ZIP code of the pickup location              |
-- MAGIC | `dropoff_zip`           | integer   | ZIP code of the dropoff location             |

-- COMMAND ----------

-- MAGIC %md
-- MAGIC
-- MAGIC ### Question 1 (30 points):
-- MAGIC
-- MAGIC Using the `samples.nyctaxi.trips` table, write a SQL query to find the average fare amount for each `pickup_zip`.
-- MAGIC Return two columns: `pickup_zip` and `avg_fare_amount`, ordered by `avg_fare_amount` in descending order.

-- COMMAND ----------

-- Code here
SELECT
  pickup_zip,
  AVG(fare_amount) AS avg_fare_amount
FROM samples.nyctaxi.trips
GROUP BY pickup_zip
ORDER BY avg_fare_amount DESC;

-- COMMAND ----------

-- MAGIC %md
-- MAGIC ### Question 2 (30 points): 
-- MAGIC For each trip in the `samples.nyctaxi.trips` dataset, display the pickup **date** (from `tpep_pickup_datetime`), the trip distance, and the distance rank for that day, where rank **1** represents the longest trip on that date.

-- COMMAND ----------

SELECT
  TO_DATE(tpep_pickup_datetime) AS trip_date,
  trip_distance,
  RANK() OVER (
    PARTITION BY TO_DATE(tpep_pickup_datetime)
    ORDER BY trip_distance DESC
  ) AS distance_rank
FROM samples.nyctaxi.trips;

-- COMMAND ----------

-- MAGIC %md 
-- MAGIC
-- MAGIC ### Question 3 (40 points)
-- MAGIC Find all trips whose trip distance is greater than the **average trip distance for their pickup day**
-- MAGIC

-- COMMAND ----------

SELECT
  t.*
FROM samples.nyctaxi.trips AS t
WHERE t.trip_distance >
  (
    SELECT AVG(t2.trip_distance)
    FROM samples.nyctaxi.trips AS t2
    WHERE TO_DATE(t2.tpep_pickup_datetime) = TO_DATE(t.tpep_pickup_datetime)
  );