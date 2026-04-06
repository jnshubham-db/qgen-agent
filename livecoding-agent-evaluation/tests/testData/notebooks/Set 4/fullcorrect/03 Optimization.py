# Databricks notebook source
# MAGIC %md
# MAGIC # Databricks Coding Challenge - Spark Optimization

# COMMAND ----------

# MAGIC %md
# MAGIC ### Question 1: 
# MAGIC
# MAGIC You are working with a large JSON dataset that contains user details such as **ID**, **name**, **age**, **city**, and **purchase history**.
# MAGIC
# MAGIC Your objective is to **apply, adjust, or remove optimization techniques** in order to **reduce the execution time** of the PySpark workload. 
# MAGIC
# MAGIC **Hint:**  
# MAGIC Identify parts of the pipeline where you can:  
# MAGIC - Define or refine **partitioning** strategies. 
# MAGIC - Use **broadcast joins** effectively for smaller reference data. 
# MAGIC

# COMMAND ----------

# DBTITLE 1,Code Setup - Execute Below
user_data = [
    {"id": 1, "name": "Alice", "age": 30, "city": "New York", "purchases": [100, 200, 300]},
    {"id": 2, "name": "Bob", "age": 25, "city": "Los Angeles", "purchases": [150, 250]},
    {"id": 3, "name": "Charlie", "age": 35, "city": "Chicago", "purchases": [120, 220, 320]},
    {"id": 4, "name": "Diana", "age": 28, "city": "New York", "purchases": [110, 210]},
    {"id": 5, "name": "Eve", "age": 32, "city": "Los Angeles", "purchases": [130, 230, 330]},
    {"id": 6, "name": "Frank", "age": 40, "city": "Chicago", "purchases": [140, 240, 340]},
    {"id": 7, "name": "Grace", "age": 29, "city": "New York", "purchases": [160, 260]},
    {"id": 8, "name": "Heidi", "age": 31, "city": "Los Angeles", "purchases": [170, 270, 370]},
    {"id": 9, "name": "Ivan", "age": 33, "city": "Chicago", "purchases": [180, 280, 380]},
    {"id": 10, "name": "Judy", "age": 27, "city": "New York", "purchases": [190, 290]}
]

city_population = [
    {"city": "New York", "population": 8500000},
    {"city": "Los Angeles", "population": 3970000},
    {"city": "Chicago", "population": 2700000}
]

user_df = spark.createDataFrame(user_data)
city_df = spark.createDataFrame(city_population)

# COMMAND ----------

# DBTITLE 1,Optimize Me
from pyspark.sql.functions import col, count, avg, broadcast
import time
# Show the initial DataFrames
print("User DataFrame:")
user_df.show()
print("City Population DataFrame:")
city_df.show()

# Measure the time taken for complex operations
start_time = time.time()

# Filter the DataFrame to include only users older than 30
filtered_df = user_df.filter(col("age") > 30)
filtered_df=broadcast(filtered_df.repartition(10))

# Group by city and count the number of users in each city
grouped_df = filtered_df.groupBy("city").agg(count("*").alias("user_count"))

# Calculate the average age of users in each city
avg_age_df = filtered_df.groupBy("city").agg(avg("age").alias("avg_age"))

# Join the grouped and average age DataFrames
result_df = grouped_df.join(broadcast(avg_age_df), on="city")

# Use broadcast join for the city population DataFrame
final_result_df = result_df.join(city_df, on="city")

# Show the final result
print("Final Result DataFrame:")
final_result_df.show()

# Calculate the time taken
end_time = time.time()
print(f"Time taken: {end_time - start_time:.2f} seconds")


# COMMAND ----------

# DBTITLE 1,Solution
## Solution
# Show the initial DataFrames

from pyspark.sql.functions import col, count, avg, broadcast
import time

print("User DataFrame:")
user_df.show()
print("City Population DataFrame:")
city_df.show()

# Measure the time taken for complex operations
start_time = time.time()

# Filter the DataFrame to include only users older than 30
filtered_df = user_df.filter(col("age") > 30)

# Repartition the DataFrame to optimize parallelism
filtered_df = filtered_df.repartition(1)

# Group by city and count the number of users in each city
grouped_df = filtered_df.groupBy("city").agg(count("*").alias("user_count"))

# Calculate the average age of users in each city
avg_age_df = filtered_df.groupBy("city").agg(avg("age").alias("avg_age"))

# Join the grouped and average age DataFrames
result_df = grouped_df.join(avg_age_df, on="city")

# Use broadcast join for the city population DataFrame
final_result_df = result_df.join(broadcast(city_df), on="city")

# Show the final result
print("Final Result DataFrame:")
final_result_df.show()

# Calculate the time taken
end_time = time.time()
print(f"Time taken: {end_time - start_time:.2f} seconds")

# COMMAND ----------

# MAGIC %md
# MAGIC ### Question 2: 
# MAGIC a. Implement a **salting technique** to address **skewed data** in the dataset. Write the corresponding code in the cell below.<br>
# MAGIC b. Also, briefly explain **why salting helps with skewed data** and describe a **realistic scenario** where salting is an appropriate solution  

# COMMAND ----------

# DBTITLE 1,Optimize Me
testdf= spark.read.json("/databricks-datasets/iot/iot_devices.json")
display(testdf)
testdf_sk = testdf.groupBy("lcd").count().orderBy(col("count").desc())
testdf_sk.display()

# COMMAND ----------

# DBTITLE 1,Solution
## Solution --

from pyspark.sql.functions import when, concat_ws,floor,rand

skewed_values = ["yellow"]
salt_factor = 2

# Add salt only to skewed values
testdf_salted = testdf.withColumn(
    "lcd_salted",
    when(col("lcd").isin(skewed_values),
         concat_ws("_", col("lcd"), (floor(rand() * salt_factor)).cast("int"))
    ).otherwise(col("lcd"))
)

testdf_sk_salt = testdf_salted.groupBy("lcd_salted").count().orderBy(col("count").desc())
testdf_sk_salt.display()