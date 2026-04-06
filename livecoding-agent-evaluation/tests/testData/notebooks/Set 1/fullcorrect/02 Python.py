# Databricks notebook source
# MAGIC %md
# MAGIC
# MAGIC # Databricks Coding Challenge - Python
# MAGIC
# MAGIC
# MAGIC

# COMMAND ----------

# MAGIC %md
# MAGIC ### Question 1 (25 points):
# MAGIC Given a list of numbers and a threshold value, how can you create a dictionary of elements and boolean values — where each element becomes True if it's greater than the threshold, and False otherwise?
# MAGIC
# MAGIC **Example:** <br>
# MAGIC inp = [0, 10, 15] <br>
# MAGIC threshold = 12
# MAGIC <br> Output becomes: {0:False, 10:False, 15:True}

# COMMAND ----------

# DBTITLE 1,Code here
inp = [0, 10, 15]
threshold = 12
output = {}
# 


print(output)

# COMMAND ----------

# DBTITLE 1,Solution
#Solution

inp = [0, 10, 15]
value = 12
output = {i:(i > threshold) for i in inp}

# COMMAND ----------

# MAGIC %md
# MAGIC ### Question 2 (25 points):
# MAGIC
# MAGIC Given a list of elements, write a function that rotates the list to the right by 2 positions. <br><br>
# MAGIC For example, if<br>
# MAGIC **input** list is [1, 2, 6, 10, 20, 30, 5, 8],<br>
# MAGIC **output** should be [6, 10, 20, 30, 5, 8, 1, 2]

# COMMAND ----------

# DBTITLE 1,Code here
inp = [1,2,6,10,20,30,5,8]

output = []

#Code here


print(output)

# COMMAND ----------

# DBTITLE 1,Solution
#Solution
inp = [1,2,6,10,20,30,5,8]
output = []
offset = 2
for i in range(len(inp)):
 idx = i+offset
 if idx >= len(inp):
   idx = idx - len(inp)
 output.append(inp[idx])

print(output)

# COMMAND ----------

# MAGIC %md
# MAGIC ### Question 3 (50 points):
# MAGIC
# MAGIC **Problem Statement:** You are given a list of tasks, where each task is represented as:
# MAGIC [task_id, priority, is_active]
# MAGIC
# MAGIC priority is an integer (higher means more important)
# MAGIC
# MAGIC is_active is a boolean (true or false)
# MAGIC
# MAGIC **Goal:** 
# MAGIC
# MAGIC 1. Filter the list to keep only the tasks that are active.
# MAGIC
# MAGIC 2. Sort the remaining tasks in descending order of priority.
# MAGIC
# MAGIC 3. Return the final list of tasks.
# MAGIC
# MAGIC **Example:** 
# MAGIC
# MAGIC **Input:** 
# MAGIC `tasks = [[1, 3, true], [2, 5, false], [3, 2, true], [4, 5, true]]`
# MAGIC
# MAGIC **Output:**
# MAGIC `[[4, 5, true], [1, 3, true], [3, 2, true]]`
# MAGIC
# MAGIC **Explanation:**
# MAGIC * Task 2 is removed because it is inactive.
# MAGIC
# MAGIC * Remaining tasks are sorted by priority from highest to lowest.

# COMMAND ----------

tasks = [
    [1, 3, True],
    [2, 5, False],
    [3, 2, True],
    [4, 5, True]
]

#Code here

print(tasks)

# COMMAND ----------

# DBTITLE 1,ANSWER
tasks = [
    [1, 3, True],
    [2, 5, False],
    [3, 2, True],
    [4, 5, True]
]

# Filter active tasks and sort by priority (descending)
tasks = sorted(
    (task for task in tasks if task[2]),
    key=lambda x: x[1],
    reverse=True
)

print(tasks)