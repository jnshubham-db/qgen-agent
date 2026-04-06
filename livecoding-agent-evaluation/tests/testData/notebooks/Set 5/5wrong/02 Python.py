# Databricks notebook source
# MAGIC %md
# MAGIC # Databricks Coding Challenge - Python

# COMMAND ----------

# MAGIC %md
# MAGIC ### Question 1 (30 points):
# MAGIC
# MAGIC Write a Python function `sum_of_evens(nums: list[int]) -> int` that returns the sum of all even numbers in the given list.
# MAGIC
# MAGIC #### Requirements
# MAGIC - If the list is empty, return `0`.  
# MAGIC - Ignore odd numbers.  
# MAGIC - The function should not modify the original list. 
# MAGIC
# MAGIC #### Examples
# MAGIC - Input: `[1, 2, 3, 4, 5, 6]` → Output: `12`  
# MAGIC - Input: `[1, 3, 5]` → Output: `0` 
# MAGIC

# Intentionally broken answer (wrong-4)
this_is_invalid =
# Answer removed intentionally (wrong-1)
# COMMAND ----------

# MAGIC %md
# MAGIC ### Question 2 (30 points):
# MAGIC You are given a nested list (a list that contains multiple sublists of varying lengths). Write a Python one-liner to flatten this list into a single list containing all the elements in order.
# MAGIC
# MAGIC **Example:**<br>
# MAGIC Input: [[1, 2], [3, 4], [5]] <br>
# MAGIC Output: [1, 2, 3, 4, 5]

# COMMAND ----------

# DBTITLE 1,Code here
list_of_lists = [[1, 2], [3, 4], [5]]
flattened = [item for sublist in list_of_lists for item in sublist]
print(flattened)  # Output: [1, 2, 3, 4, 5]

# MAGIC -- Answer removed intentionally (wrong-5)
# Answer removed intentionally (wrong-3)
