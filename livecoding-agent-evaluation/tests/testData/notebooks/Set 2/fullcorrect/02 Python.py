# Databricks notebook source
# MAGIC %md
# MAGIC ### Question 1 (30 points): 
# MAGIC Write a function that takes a string and returns a new string where every character is replaced by `*` **except**:
# MAGIC - The first and last character
# MAGIC - Any character that appears only **once** in the string
# MAGIC
# MAGIC **Examples:**
# MAGIC
# MAGIC Input: `"banana"`  
# MAGIC Output: `"b****a"`
# MAGIC
# MAGIC Input: `"apple"`  
# MAGIC Output: `"a**le"`
# MAGIC
# MAGIC Input: `"hello"`  
# MAGIC Output: `"he**o"`
# MAGIC
# MAGIC
# MAGIC

# COMMAND ----------

def mask_string(s):
    # Count character frequencies manually
    freq = {}
    for ch in s:
        freq[ch] = freq.get(ch, 0) + 1

    # Build result string with rules
    n = len(s)
    return ''.join(
        s[i] if i == 0 or i == n - 1 or freq[s[i]] == 1 else '*'
        for i in range(n)
    )

# Test cases
print(mask_string("banana"))  # b****a
print(mask_string("apple"))   # a**le
print(mask_string("hello"))   # he**o

# COMMAND ----------

# MAGIC %md
# MAGIC ###Question 2 (30 points):
# MAGIC
# MAGIC Write a function that computes the **sum of the first _n_ natural numbers**.
# MAGIC
# MAGIC **Example**
# MAGIC
# MAGIC - Input: `5`  
# MAGIC - Output: `15`  
# MAGIC
# MAGIC Explanation: 1 + 2 + 3 + 4 + 5 = 15.

# COMMAND ----------

# Non recursive
def sum_natural_iterative(n):
    total = 0
    for i in range(1, n + 1):
        total += i
    return total

# Example
print(sum_natural_iterative(5))

# COMMAND ----------

#Recursive
def sum_natural_recursive(n):
    if n == 1:
        return 1
    return n + sum_natural_recursive(n - 1)

# Example
print(sum_natural_recursive(5)) 

# COMMAND ----------

# MAGIC %md
# MAGIC ### Question 3 (40 points): 
# MAGIC
# MAGIC Given a list of integers and a target sum, find all **unique** pairs of numbers whose sum equals the target.  
# MAGIC Each pair should:
# MAGIC
# MAGIC - Be represented as a tuple in the form `(smaller, larger)`
# MAGIC - Appear **only once**, even if the numbers occur multiple times in the list
# MAGIC
# MAGIC **Example**
# MAGIC
# MAGIC - Input: `lst = [1, 3, 2, 2, 4, 0, 5]`  
# MAGIC - Target: `5`  
# MAGIC - Output: `{(0, 5), (1, 4), (2, 3)}`
# MAGIC

# COMMAND ----------

# Using 2 pointers
def find_pairs(lst, target):
    lst.sort()
    left, right = 0, len(lst) - 1
    pairs = set()

    while left < right:
        current_sum = lst[left] + lst[right]
        if current_sum == target:
            pairs.add((lst[left], lst[right]))
            left += 1
            right -= 1
        elif current_sum < target:
            left += 1
        else:
            right -= 1

    return pairs

# Example usage
print(find_pairs([1, 3, 2, 2, 4, 0, 5], 4)) 

# COMMAND ----------

# Alternate Solution

def find_pairs(lst, target):
    seen = set()
    pairs = set()

    for num in lst:
        complement = target - num
        if complement in seen:
            # Use tuple with sorted order to avoid duplicate forms like (2,3) and (3,2)
            pair = tuple(sorted((num, complement)))
            pairs.add(pair)
        seen.add(num)

    return pairs

# Example usage
print(find_pairs([1, 3, 2, 2, 4, 0, 5], 5))  