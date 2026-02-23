# Databricks notebook source
# MAGIC
# MAGIC %md
# MAGIC
# MAGIC # Databricks Coding Challenge - SQL
# MAGIC ### Note: All questions should be done using SQL language
# MAGIC
# MAGIC **Problem Statement:**
# MAGIC A travel agency facilitates hotel bookings for users. Users can reserve hotels through the agency, and depending on the preferences of both the user and the hotel, the booking may either be successfully completed or canceled by either party. To manage these bookings efficiently, the agency utilizes the following tables:
# MAGIC
# MAGIC
# MAGIC 1. **Bookings Table:**
# MAGIC     * Id: Primary key for the bookings.
# MAGIC     * User_Id: Foreign key referencing Entity.Id.
# MAGIC     * Hotel_Id: Foreign key referencing the hotel's table.
# MAGIC     * Status: Either "completed" or "cancelled".
# MAGIC     * BookingDate: The date the booking was requested.
# MAGIC 2. **Entity Table:**
# MAGIC     * Id: Primary key for hotels and users.
# MAGIC     * Role: whether the entity is user or hotel.
# MAGIC     * deny_listed: Indicates if the entity is prohibited (YES or NO).

# COMMAND ----------

# DBTITLE 1,Code Setup: Execute below
data1 = [
    (1, 1, 10, 1, 'completed', '2013-10-01'),
    (2, 2, 11, 1, 'cancelled_by_hotel', '2013-10-01'),
    (3, 3, 12, 6, 'completed', '2013-10-01'),
    (4, 4, 13, 6, 'cancelled_by_user', '2013-10-01'),
    (5, 1, 10, 1, 'completed', '2013-10-02'),
    (6, 2, 11, 6, 'completed', '2013-10-02'),
    (7, 3, 12, 6, 'completed', '2013-10-02'),
    (8, 2, 12, 12, 'completed', '2013-10-03'),
    (9, 3, 10, 12, 'completed', '2013-10-03'),
    (10, 4, 13, 12, 'cancelled_by_hotel', '2013-10-03')
]

columns = ["id", "user_id", "hotel_id", "city_id", "status", "booking_date"]

booking_df = spark.createDataFrame(data1, columns)
booking_df.createOrReplaceTempView("bookings")

# COMMAND ----------

# DBTITLE 1,Code Setup: Execute below
data2 = [
    (1, 'No', 'user'),
    (2, 'Yes', 'user'),
    (3, 'No', 'user'),
    (4, 'No', 'user'),
    (10, 'No', 'hotel'),
    (11, 'No', 'hotel'),
    (12, 'No', 'hotel'),
    (13, 'No', 'hotel')
]

columns2 = ["id", "deny_listed", "role"]

entity_df = spark.createDataFrame(data2, columns2)
entity_df.createOrReplaceTempView("entity")

# COMMAND ----------

# DBTITLE 1,Code Setup: Execute below
# MAGIC %sql
# MAGIC select * from bookings

# COMMAND ----------

# DBTITLE 1,Code Setup: Execute below
# MAGIC %sql
# MAGIC select * from entity

# COMMAND ----------

# MAGIC %md
# MAGIC ### Question 1 (30 points): 
# MAGIC Identify which users have been denylisted using appropriate SQL join

# COMMAND ----------

# DBTITLE 1,Code
# MAGIC %sql
# MAGIC
# MAGIC -- Code here
# MAGIC
# MAGIC

# COMMAND ----------

# MAGIC %sql
# MAGIC
# MAGIC SELECT distinct(user_id) FROM bookings 
# MAGIC INNER JOIN entity ON bookings.user_id = entity.id
# MAGIC WHERE entity.deny_listed = 'Yes'

# COMMAND ----------

# MAGIC %md
# MAGIC ### Question 2 (30 points): 
# MAGIC Retrieve the latest two bookings for each user_id along with the corresponding hotels.

# COMMAND ----------

# DBTITLE 1,code here
# MAGIC %sql
# MAGIC -- Code below
# MAGIC
# MAGIC

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT * from
# MAGIC (SELECT hotel_id,booking_date, row_number() OVER (order by booking_date DESC) as row_num
# MAGIC FROM bookings) book
# MAGIC WHERE row_num <= 2

# COMMAND ----------

# MAGIC %md
# MAGIC ### Question 3 (40 points): 
# MAGIC Calculate the daily cancellation rate of bookings, considering only records where users and hotels are both not denylisted. Please round the cancellation rate to two decimal places.
# MAGIC
# MAGIC **Note**: the daily cancellation rate is defined as the total number of cancelled bookings divided by the total number of bookings

# COMMAND ----------

# DBTITLE 1,Code below
# MAGIC %sql
# MAGIC
# MAGIC -- Code below
# MAGIC
# MAGIC

# COMMAND ----------

# MAGIC %sql
# MAGIC
# MAGIC SELECT 
# MAGIC   booking_date, 
# MAGIC   ROUND(
# MAGIC     SUM(int(status != 'completed')) / COUNT(status), 
# MAGIC     2
# MAGIC   ) AS `Cancellation Rate`
# MAGIC FROM 
# MAGIC   bookings 
# MAGIC WHERE 
# MAGIC   hotel_id NOT IN (
# MAGIC     SELECT 
# MAGIC       id 
# MAGIC     FROM 
# MAGIC       entity 
# MAGIC     WHERE 
# MAGIC       deny_listed = 'Yes'
# MAGIC   ) 
# MAGIC   AND user_id NOT IN (
# MAGIC     SELECT 
# MAGIC       id 
# MAGIC     FROM 
# MAGIC       entity 
# MAGIC     WHERE 
# MAGIC       deny_listed = 'Yes'
# MAGIC   ) 
# MAGIC GROUP BY 
# MAGIC   booking_date