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

# COMMAND ----------

# DBTITLE 1,Code here
#Solution
def sum_of_evens(nums):
    total = 0
    for x in nums:
        if x % 2 == 0:
            total += x
    return total

nums_1 = [1, 2, 3, 4, 5, 6]
nums_2 = [1, 3, 5]

print(sum_of_evens(nums_1))
print(sum_of_evens(nums_2))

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

# COMMAND ----------

# MAGIC %md
# MAGIC ### Question 3 (40 points):
# MAGIC
# MAGIC You are given a list of tuples, each containing two integers. Write a Python function that groups these tuples based on the sum of their elements. The function should return a dictionary where:
# MAGIC
# MAGIC * Each key is the sum of the tuple’s elements.
# MAGIC * Each value is a sorted list of unique tuples that correspond to that sum.
# MAGIC * Additionally, ensure that tuples with negative sums are grouped separately under the key "negative" and tuples with zero sum under the key "zero".
# MAGIC
# MAGIC **Example**: <br>
# MAGIC **Input**: <br> `[(1, 2), (3, 1), (2, 1), (-1, -2), (0, 0), (4, 0), (-3, 2), (1, 2)]`
# MAGIC
# MAGIC **Output**:  <br>
# MAGIC `{
# MAGIC   3: [(1, 2), (2, 1)], 
# MAGIC   4: [(4, 0), (3, 1)],
# MAGIC   "negative": [(-3, 2), (-1, -2)],
# MAGIC   "zero": [(0, 0)]
# MAGIC }`
# MAGIC

# COMMAND ----------

# DBTITLE 1,code here
def group_tuples_by_sum(tuples_list):
    groups = {}  # regular dict

    for t in tuples_list:
        s = sum(t)

        if s < 0:
            key = 'negative'
        elif s == 0:
            key = 'zero'
        else:
            key = s
        
        if key not in groups:
            groups[key] = set()  # create set when first seen
        groups[key].add(t)

    # Convert sets to sorted lists
    result = {}
    for key, val_set in groups.items():
        result[key] = sorted(val_set)

    return result


# Example usage:
tuples = [(1, 2), (3, 1), (2, 1), (-1, -2), (0, 0), (4, 0), (-3, 2), (1, 2)]
print(group_tuples_by_sum(tuples))
