-- Databricks notebook source
-- MAGIC %md
-- MAGIC # Databricks Coding Challenge - SQL

-- COMMAND ----------

-- MAGIC %md
-- MAGIC
-- MAGIC ## Note: All questions must be solved using SQL
-- MAGIC
-- MAGIC **Problem Statement**  
-- MAGIC A streaming platform records both **viewership** and **subscription** details using the two tables described below.  
-- MAGIC
-- MAGIC ---
-- MAGIC
-- MAGIC ### 1. Viewership table
-- MAGIC
-- MAGIC | Column      | Description                                   |
-- MAGIC |------------|-----------------------------------------------|
-- MAGIC | id         | Primary key for each view event               |
-- MAGIC | user_id    | Identifier for the user who viewed the content |
-- MAGIC | content_id | Identifier for the content that was viewed    |
-- MAGIC | view_date  | Date on which the view occurred               |
-- MAGIC | watch_time | Number of minutes the content was watched     |
-- MAGIC
-- MAGIC ---
-- MAGIC
-- MAGIC ### 2. Subscriptions table
-- MAGIC
-- MAGIC | Column         | Description                                              |
-- MAGIC |----------------|----------------------------------------------------------|
-- MAGIC | user_id        | Primary key, unique identifier for the user              |
-- MAGIC | plan_type      | Type of subscription (Free, Basic, Premium)             |
-- MAGIC | signup_date    | Date on which the user subscribed                        |
-- MAGIC | renewal_status | Indicates whether the user renewed the subscription (Yes/No) |
-- MAGIC

-- COMMAND ----------

-- DBTITLE 1,Code Setup - Execute below
-- MAGIC %python
-- MAGIC
-- MAGIC # Sample Data for viewership Table
-- MAGIC viewership_data = [
-- MAGIC     (1, 101, 'M101', '2024-01-01', 30),
-- MAGIC     (2, 102, 'M102', '2024-01-01', 50),
-- MAGIC     (3, 101, 'M103', '2024-01-02', 90),
-- MAGIC     (4, 103, 'M101', '2024-01-01', 120),
-- MAGIC     (5, 101, 'M104', '2024-01-03', 10),
-- MAGIC     (6, 104, 'M105', '2024-01-01', 200),
-- MAGIC     (7, 105, 'M106', '2024-01-02', 80),
-- MAGIC     (8, 102, 'M107', '2024-01-02', 30),
-- MAGIC     (9, 102, 'M101', '2024-01-03', 40),
-- MAGIC     (10, 103, 'M103', '2024-01-03', 60),
-- MAGIC     (11, 102, 'M102', '2024-01-02', 70),
-- MAGIC ]
-- MAGIC
-- MAGIC viewership_columns = ["id", "user_id", "content_id", "view_date", "watch_time"]
-- MAGIC viewership_df = spark.createDataFrame(viewership_data, viewership_columns)
-- MAGIC viewership_df.createOrReplaceTempView("viewership")
-- MAGIC
-- MAGIC # Sample Data for Subscriptions Table
-- MAGIC subs_data = [
-- MAGIC     (101, 'Free', '2023-12-01', 'No'),
-- MAGIC     (102, 'Basic', '2023-11-15', 'Yes'),
-- MAGIC     (103, 'Premium', '2023-10-20', 'No'),
-- MAGIC     (104, 'Basic', '2023-09-01', 'Yes'),
-- MAGIC     (105, 'Free', '2023-12-10', 'No')
-- MAGIC ]
-- MAGIC
-- MAGIC subs_columns = ["user_id", "plan_type", "signup_date", "renewal_status"]
-- MAGIC subs_df = spark.createDataFrame(subs_data, subs_columns)
-- MAGIC subs_df.createOrReplaceTempView("subscriptions")

-- COMMAND ----------

-- DBTITLE 1,Code Setup - Execute below
select * from viewership;

-- COMMAND ----------

-- DBTITLE 1,Code Setup - Execute below
select * from subscriptions

-- COMMAND ----------

-- MAGIC %md
-- MAGIC ### Question 1 (30 points) :
-- MAGIC
-- MAGIC Identify all users on the **'Free'** subscription plan who have watched content on **more than one distinct day**.
-- MAGIC
-- MAGIC Return the following fields:
-- MAGIC - `user_id`
-- MAGIC - `number_of_days_viewed`
-- MAGIC

-- COMMAND ----------

SELECT v.user_id, COUNT(DISTINCT view_date) AS number_of_days_viewed
FROM viewership v
JOIN subscriptions s ON v.user_id = s.user_id
WHERE s.plan_type = 'Free'
GROUP BY v.user_id
HAVING COUNT(DISTINCT view_date) > 1;

-- COMMAND ----------

-- MAGIC %md
-- MAGIC ### Question 2 :
-- MAGIC
-- MAGIC Write a query that, for each user, identifies the **most recent** piece of content they watched.
-- MAGIC
-- MAGIC Return the following columns:
-- MAGIC - `user_id`
-- MAGIC - `content_id`
-- MAGIC - `view_date`

-- COMMAND ----------

SELECT user_id, content_id, view_date
FROM (
    SELECT *, 
           ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY view_date DESC) AS rn
    FROM viewership
) latest
WHERE rn = 1;

-- COMMAND ----------

-- MAGIC %md
-- MAGIC ### Question 3 (40 points):
-- MAGIC
-- MAGIC For each `plan_type` and `view_date`, identify the user who had the **maximum watch_time** on that day.
-- MAGIC
-- MAGIC Return the following columns:  
-- MAGIC - `view_date`  
-- MAGIC - `plan_type`  
-- MAGIC - `user_id`  
-- MAGIC - `content_id`  
-- MAGIC - `watch_time`  
-- MAGIC
-- MAGIC If multiple users share the same maximum `watch_time` for a given `plan_type` and `view_date`, choose the user with the **smallest `user_id`**.
-- MAGIC
-- MAGIC Expected Output: one row per (`plan_type`, `view_date`) with the top watcher.
-- MAGIC
-- MAGIC
-- MAGIC | view_date  | plan_type | user_id | content_id | watch_time |
-- MAGIC |------------|-----------|---------|------------|------------|
-- MAGIC | 2024-01-01 | Free      | 101     | M101       | 30         |
-- MAGIC | 2024-01-01 | Basic     | 104     | M105       | 200        |
-- MAGIC | 2024-01-01 | Premium   | 103     | M101       | 120        |
-- MAGIC | 2024-01-02 | Free      | 105     | M106       | 80         |
-- MAGIC | 2024-01-02 | Basic     | 102     | M107       | 30         |
-- MAGIC | 2024-01-03 | Free      | 101     | M104       | 10         |
-- MAGIC | 2024-01-03 | Premium   | 103     | M103       | 60         |
-- MAGIC | 2024-01-03 | Basic     | 102     | M101       | 40         |

-- COMMAND ----------

WITH joined_data AS (
    SELECT
        v.view_date,
        v.user_id,
        v.content_id,
        v.watch_time,
        s.plan_type
    FROM viewership v
    JOIN subscriptions s
        ON v.user_id = s.user_id
),
ranked_data AS (
    SELECT *,
           ROW_NUMBER() OVER (
               PARTITION BY plan_type, view_date
               ORDER BY watch_time DESC, user_id ASC
           ) AS rank
    FROM joined_data
)
SELECT
    view_date,
    plan_type,
    user_id,
    content_id,
    watch_time
FROM ranked_data
WHERE rank = 1
ORDER BY plan_type, view_date;

-- COMMAND ----------

-- MAGIC %md
-- MAGIC