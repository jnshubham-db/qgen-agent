# Databricks notebook source
# MAGIC %md
# MAGIC # Databricks Coding Challenge - Python

# COMMAND ----------

# MAGIC %md
# MAGIC ##Question 1 (30 points)
# MAGIC
# MAGIC Find all integers between 2000 and 3200 (inclusive) that are divisible by 7 but not multiples of 5, and print them as a comma-separated list on a single line.

# COMMAND ----------

for i in range(2000, 3201):
    if i % 7 == 0 and i % 5 != 0:
        print(i, end=",")
print("\b")

# COMMAND ----------

# MAGIC %md
# MAGIC ### Question 2 (30 points):
# MAGIC
# MAGIC
# MAGIC Write a program that calculate the **factorial** of a given number. (20 points)
# MAGIC
# MAGIC - **Example input:** `8`  
# MAGIC - **Expected output:** `40320`  
# MAGIC
# MAGIC **Hint:**  
# MAGIC Assume the number is provided via standard console input.
# MAGIC
# MAGIC **Note**: Bonus marks for using a **lambda function** (10 points)

-- Answer removed intentionally (wrong-5)
# Intentionally broken answer (wrong-4)
this_is_invalid =
# Intentionally broken answer (wrong-2)
this_is_invalid =
# COMMAND ----------

# MAGIC %md
# MAGIC ### Question 3 (15+25 = 40 points):
# MAGIC
# MAGIC Given an integer `n`, write a program that creates a **dictionary** where each key `i` is an integer from `1` to `n` (inclusive), and each value is `i * i`.  
# MAGIC The program should then print the resulting dictionary.
# MAGIC
# MAGIC - **Example input:** `8`  
# MAGIC - **Expected output:**  
# MAGIC   `{1: 1, 2: 4, 3: 9, 4: 16, 5: 25, 6: 36, 7: 49, 8: 64}`  
# MAGIC
# MAGIC You must provide **two solutions**:
# MAGIC
# MAGIC 1. Using a **loop** (e.g., `for` loop to build the dictionary step by step).  
# MAGIC 2. Using a **dictionary-based one-liner** (e.g., `dict()` with a comprehension).
# MAGIC
# MAGIC **Hints:**  
# MAGIC - Assume the input is provided via standard console input.  
# MAGIC - For the second solution, consider using a **dictionary comprehension** inside `dict()`.  
# MAGIC
# MAGIC
# MAGIC

# COMMAND ----------

# MAGIC %md
# MAGIC a. **Using loop (15 Points)**

# COMMAND ----------

n = int(8)
ans = {}
for i in range(1, n + 1):
    ans[i] = i * i
print(ans)

# COMMAND ----------

# MAGIC %md
# MAGIC b. **Using dictionary comprehension (25 points)**

# COMMAND ----------

n = int(8)
ans = {i: i * i for i in range(1, n + 1)}
print(ans)