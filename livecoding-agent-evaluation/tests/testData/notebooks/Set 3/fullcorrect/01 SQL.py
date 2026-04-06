# Databricks notebook source
# MAGIC %md
# MAGIC
# MAGIC # Databricks SQL Coding Challenge
# MAGIC
# MAGIC **Note:** All tasks must be completed using **SQL language** only.
# MAGIC
# MAGIC ## Problem Statement
# MAGIC A retail company maintains records for employees, customer orders, and product promotions.
# MAGIC
# MAGIC - Employees are associated with various departments, earning different salaries and having unique hire dates.  
# MAGIC - Customers place product orders that may be returned and belong to loyalty tiers: **Gold**, **Silver**, or **Bronze**.  
# MAGIC - Products can have multiple promotional periods with varying prices.
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC ### 1. `employees` 
# MAGIC
# MAGIC | Column | Description |
# MAGIC |---------|-------------|
# MAGIC | **employee_id** | Primary key for employees |
# MAGIC | **name** | Name of the employee |
# MAGIC | **salary** | Employee salary (decimal) |
# MAGIC | **hire_date** | Date the employee was hired |
# MAGIC | **department** | Department to which the employee belongs |
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC ### 2. `customers_orders` 
# MAGIC
# MAGIC | Column | Description |
# MAGIC |---------|-------------|
# MAGIC | **customer_id** | Unique identifier for the customer |
# MAGIC | **tier** | Customer’s loyalty tier (Gold, Silver, Bronze) |
# MAGIC | **order_id** | Unique identifier for each order |
# MAGIC | **order_date** | Date when the order was placed |
# MAGIC | **product_id** | Foreign key referencing the product |
# MAGIC | **return_id** | Unique identifier if the order was returned (*nullable*) |
# MAGIC | **return_date** | Date when the order was returned (*nullable*) |
# MAGIC | **amount** | Total amount for the order (decimal) |
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC ### 3. `products_promotions` 
# MAGIC
# MAGIC | Column | Description |
# MAGIC |---------|-------------|
# MAGIC | **product_id** | Unique identifier for the product |
# MAGIC | **price** | Price of the product during the promotion |
# MAGIC | **promo_id** | Unique identifier for the promotion |
# MAGIC | **promo_start** | Timestamp when the promotion starts |
# MAGIC | **promo_end** | Timestamp when the promotion ends |
# MAGIC

# COMMAND ----------

# DBTITLE 1,Code Setup - Execute below
from pyspark.sql import SparkSession
from pyspark.sql.types import StructType, StructField, IntegerType, StringType, DecimalType, DateType, TimestampType
from datetime import datetime
import decimal

# Employees table
employees_schema = StructType([
    StructField("employee_id", IntegerType(), True),
    StructField("name", StringType(), True),
    StructField("salary", IntegerType(), True),
    StructField("hire_date", DateType(), True),
    StructField("department", StringType(), True)
])

employees_data = [
    (1, 'Alice', 85000, datetime.strptime('2020-01-15', '%Y-%m-%d').date(), 'Engineering'),
    (2, 'Bob', 92000, datetime.strptime('2018-06-01', '%Y-%m-%d').date(), 'Engineering'),
    (3, 'Charlie', 78000, datetime.strptime('2022-03-20', '%Y-%m-%d').date(), 'Marketing'),
    (4, 'Diana', 105000, datetime.strptime('2015-11-30', '%Y-%m-%d').date(), 'Sales')
]

employees_df = spark.createDataFrame(employees_data, schema=employees_schema)
employees_df.createOrReplaceTempView("employees")

# Customers_orders table
customers_orders_schema = StructType([
    StructField("customer_id", IntegerType(), True),
    StructField("tier", StringType(), True),
    StructField("order_id", IntegerType(), True),
    StructField("order_date", DateType(), True),
    StructField("product_id", IntegerType(), True),
    StructField("return_id", IntegerType(), True),
    StructField("return_date", DateType(), True),
    StructField("amount", IntegerType(), True)
])

customers_orders_data = [
    (1, 'Gold', 101, datetime.strptime('2024-01-05', '%Y-%m-%d').date(), 1, 1001, datetime.strptime('2024-01-10', '%Y-%m-%d').date(), 1500),
    (1, 'Gold', 102, datetime.strptime('2024-01-15', '%Y-%m-%d').date(), 2, None, None, 2500),
    (2, 'Silver', 103, datetime.strptime('2024-01-20', '%Y-%m-%d').date(), 3, None, None, 800),
    (3, 'Bronze', 104, datetime.strptime('2024-02-01', '%Y-%m-%d').date(), 4, 1002, datetime.strptime('2024-02-05', '%Y-%m-%d').date(), 1200)
]

customers_orders_df = spark.createDataFrame(customers_orders_data, schema=customers_orders_schema)
customers_orders_df.createOrReplaceTempView("customers_orders")

# Products_promotions table
products_promotions_schema = StructType([
    StructField("product_id", IntegerType(), True),
    StructField("price", DecimalType(10, 2), True),
    StructField("promo_id", IntegerType(), True),
    StructField("promo_start", TimestampType(), True),
    StructField("promo_end", TimestampType(), True)
])

products_promotions_data = [
    (1, decimal.Decimal('19.99'), 101, datetime.strptime('2024-01-05 09:00:00', '%Y-%m-%d %H:%M:%S'), datetime.strptime('2024-01-08 11:00:00', '%Y-%m-%d %H:%M:%S')),
    (1, decimal.Decimal('17.99'), 101, datetime.strptime('2024-01-05 09:00:00', '%Y-%m-%d %H:%M:%S'), datetime.strptime('2024-01-09 11:00:00', '%Y-%m-%d %H:%M:%S')),
    (2, decimal.Decimal('29.99'), 102, datetime.strptime('2024-01-05 08:30:00', '%Y-%m-%d %H:%M:%S'), datetime.strptime('2024-01-10 10:00:00', '%Y-%m-%d %H:%M:%S'))
]

products_promotions_df = spark.createDataFrame(products_promotions_data, schema=products_promotions_schema)
products_promotions_df.createOrReplaceTempView("products_promotions")

# COMMAND ----------

# MAGIC %md
# MAGIC **Question 1 (30 points):**
# MAGIC
# MAGIC Find all employees whose **salary** is higher than their **department's average salary** and who were **hired before 2023**.
# MAGIC
# MAGIC **Result Columns:**  
# MAGIC - **employee_id**  
# MAGIC - **name**  
# MAGIC - **salary**  
# MAGIC - **hire_date**
# MAGIC - **department**
# MAGIC

# COMMAND ----------

# MAGIC %sql
# MAGIC
# MAGIC WITH dept_avg AS (
# MAGIC   SELECT department, AVG(salary) AS avg_salary
# MAGIC   FROM employees
# MAGIC   GROUP BY department
# MAGIC )
# MAGIC SELECT e.*
# MAGIC FROM employees e
# MAGIC JOIN dept_avg d ON e.department = d.department
# MAGIC WHERE e.salary > d.avg_salary
# MAGIC   AND YEAR(e.hire_date) < 2023;
# MAGIC

# COMMAND ----------

# MAGIC %md
# MAGIC **Question 2 (30 points):**
# MAGIC
# MAGIC Compute the **return rate** for each **customer tier**, defined as the ratio of *return count* **to** *total order count*.
# MAGIC
# MAGIC **Result Columns:**  
# MAGIC - **Tier**  
# MAGIC - **Total_Orders**  
# MAGIC - **Total_Returns**  
# MAGIC - **Return_Rate**

# COMMAND ----------

# MAGIC %sql
# MAGIC
# MAGIC WITH order_counts AS (
# MAGIC   SELECT tier, COUNT(order_id) AS total_orders
# MAGIC   FROM customers_orders
# MAGIC   GROUP BY tier
# MAGIC ),
# MAGIC return_counts AS (
# MAGIC   SELECT tier, COUNT(return_id) AS total_returns
# MAGIC   FROM customers_orders
# MAGIC   WHERE return_id IS NOT NULL
# MAGIC   GROUP BY tier
# MAGIC )
# MAGIC SELECT 
# MAGIC   o.tier,
# MAGIC   o.total_orders,
# MAGIC   r.total_returns,
# MAGIC   ROUND(COALESCE(r.total_returns*1.0 / o.total_orders, 0), 2) AS return_rate
# MAGIC FROM order_counts o
# MAGIC LEFT JOIN return_counts r ON o.tier = r.tier;

# COMMAND ----------

# MAGIC %md
# MAGIC **Question 3 (40 points):** 
# MAGIC
# MAGIC For each **customer tier** (*Gold*, *Silver*, *Bronze*), rank customers based on their **total spending**.  
# MAGIC Additionally, display how each customer’s total spend **differs from the average spending** of their respective tier.
# MAGIC
# MAGIC **Result Columns:**  
# MAGIC - **customer_id**  
# MAGIC - **tier**  
# MAGIC - **total_spent**  
# MAGIC - **tier_rank**
# MAGIC - **diff_from_tier_avg**

# COMMAND ----------

# MAGIC %md Solution 1

# COMMAND ----------

# MAGIC %sql
# MAGIC
# MAGIC WITH customer_spending AS (
# MAGIC   SELECT 
# MAGIC     customer_id,
# MAGIC     tier,
# MAGIC     SUM(amount) AS total_spent,
# MAGIC     -- Window function 1: Rank customers within their tier
# MAGIC     RANK() OVER (PARTITION BY tier ORDER BY SUM(amount) DESC) AS tier_rank,
# MAGIC     -- Window function 2: Tier average calculation
# MAGIC     ROUND(AVG(SUM(amount)) OVER (PARTITION BY tier), 2) AS tier_avg_spent
# MAGIC   FROM customers_orders
# MAGIC   GROUP BY customer_id, tier
# MAGIC )
# MAGIC SELECT 
# MAGIC   customer_id,
# MAGIC   tier,
# MAGIC   total_spent,
# MAGIC   tier_rank,
# MAGIC   (total_spent - tier_avg_spent) AS diff_from_tier_avg
# MAGIC FROM customer_spending
# MAGIC ORDER BY 
# MAGIC   CASE tier 
# MAGIC     WHEN 'Gold' THEN 1 
# MAGIC     WHEN 'Silver' THEN 2 
# MAGIC     ELSE 3 
# MAGIC   END,
# MAGIC   tier_rank;
# MAGIC

# COMMAND ----------

# MAGIC %md Solution 2

# COMMAND ----------

# MAGIC %sql
# MAGIC select tier,
# MAGIC       customer_id,
# MAGIC       sum(amount),
# MAGIC       rank() over (partition by tier order by sum(amount)) as the_rank,
# MAGIC       avg(sum(amount)) over (partition by tier) as the_avg,
# MAGIC       sum(amount) - the_avg
# MAGIC from customers_orders
# MAGIC group by tier, customer_id