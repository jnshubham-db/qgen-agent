# Databricks notebook source
# MAGIC %md
# MAGIC # **Databricks Coding Challenge - Python**

# COMMAND ----------

# MAGIC %md
# MAGIC ## Question 1: Parse Key-Value Pairs from Strings (30 points)
# MAGIC
# MAGIC **Problem:**
# MAGIC
# MAGIC Parse unstructured log strings to extract key-value pairs. Each log line contains information in format `key=value` separated by spaces.
# MAGIC
# MAGIC **Input Data:**
# MAGIC
# MAGIC ```python
# MAGIC log_lines = [
# MAGIC     "user_id=123 action=login timestamp=2024-01-15T10:30:00 status=success",
# MAGIC     "user_id=456 action=purchase amount=99.99 status=failed",
# MAGIC     "user_id=789 action=logout timestamp=2024-01-15T11:00:00",
# MAGIC     "user_id=123 action=purchase amount=150.50 status=success payment_method=credit_card"
# MAGIC ]
# MAGIC ```
# MAGIC
# MAGIC **Expected Output:**
# MAGIC
# MAGIC ```python
# MAGIC [
# MAGIC     {"user_id": "123", "action": "login", "timestamp": "2024-01-15T10:30:00", "status": "success"},
# MAGIC     {"user_id": "456", "action": "purchase", "amount": "99.99", "status": "failed"},
# MAGIC     {"user_id": "789", "action": "logout", "timestamp": "2024-01-15T11:00:00"},
# MAGIC     {"user_id": "123", "action": "purchase", "amount": "150.50", "status": "success", "payment_method": "credit_card"}
# MAGIC ]
# MAGIC ```

# COMMAND ----------

def parse_key_value_logs(log_lines):
    result = []
    for line in log_lines:
        record = {}
        pairs = line.split()
        for pair in pairs:
            if '=' in pair:
                key, value = pair.split('=', 1)
                record[key] = value
        result.append(record)
    return result

# Alternative: More compact with dict comprehension
def parse_key_value_logs(log_lines):
    return [
        {pair.split('=')[0]: pair.split('=')[1] 
         for pair in line.split() if '=' in pair}
        for line in log_lines
    ]

# Best: Using dict comprehension with unpacking
def parse_key_value_logs(log_lines):
    return [
        dict(pair.split('=', 1) for pair in line.split() if '=' in pair)
        for line in log_lines
    ]

# COMMAND ----------

log_lines = [
    "user_id=123 action=login timestamp=2024-01-15T10:30:00 status=success",
    "user_id=456 action=purchase amount=99.99 status=failed",
    "user_id=789 action=logout timestamp=2024-01-15T11:00:00",
    "user_id=123 action=purchase amount=150.50 status=success payment_method=credit_card"
]
result = parse_key_value_logs(log_lines)
for record in result:
    print(record)

# COMMAND ----------

# MAGIC %md
# MAGIC
# MAGIC ## Question 2 (30 points): 
# MAGIC
# MAGIC **Problem:**  
# MAGIC Given a list of integers and a target sum, identify all **unique pairs** of numbers whose values add up to the target.  
# MAGIC Each pair should be **sorted in ascending order**, and duplicate pairs must be **excluded** from the result.
# MAGIC
# MAGIC **Input:**  
# MAGIC `nums = [1, 3, 2, 2, 4, 0, 5]`  
# MAGIC `target = 4`
# MAGIC
# MAGIC **Expected Output:**  
# MAGIC `[(0, 4), (1, 3), (2, 2)]`
# MAGIC

# COMMAND ----------

def pairs_with_sum(nums, target):
    seen, res = set(), set()
    for n in nums:
        if target - n in seen:
            res.add(tuple(sorted((n, target - n))))
        seen.add(n)
    return list(res)

pairs_with_sum( [1, 3, 2, 2, 4, 0, 5] ,4)

# COMMAND ----------

# MAGIC %md
# MAGIC
# MAGIC ## Question 3 (40 points):
# MAGIC Given a string containing only ( and ), determine if the parentheses are balanced (each opening parenthesis has a corresponding closing one and order is correct).
# MAGIC
# MAGIC **Input**:
# MAGIC "(()())"
# MAGIC
# MAGIC **Output**: True
# MAGIC
# MAGIC **Input**:
# MAGIC "(()()"
# MAGIC
# MAGIC **Output**: False
# MAGIC

# COMMAND ----------

def is_balanced(s):
    bal = 0
    for c in s:
        bal += 1 if c == '(' else -1
        if bal < 0: return False
    return bal == 0

is_balanced("(()())")