# Evaluation Agent Test Report

**Generated:** 2026-02-22 16:14:51  
**Results Directory:** `/Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agent-evaluation/eval_results/run_20260222_153056`  

## Executive Summary

| Metric | Value |
|--------|-------|
| Total Evaluations | 30 |
| Successful | 30 |
| Failed | 0 |
| Issue Detection Accuracy | 82.2% (83/101) |
| False Deduction Rate | 35.3% (55/156) |
| Total Quality Issues | 75 |
| Total Correct Behaviors | 86 |

### Fullcorrect Variant Scoring

Fullcorrect submissions should score ~100%. Avg: **95.0%**, Min: **84.0%**, Max: **100.0%**

### Score Monotonicity (should decrease with more errors)

| Set | fullcorrect | 1wrong | 2wrong | 3wrong | 4wrong | 5wrong | Monotonic? |
|-----|-------------|--------|--------|--------|--------|--------|------------|
| Set 1 | 91.0 | 75.0 | 75.0 | 60.0 | 58.0 | 46.0 | Yes |
| Set 2 | 100.0 | 82.0 | 73.0 | 67.0 | 67.0 | 67.0 | Yes |
| Set 3 | 84.0 | 56.0 | 57.0 | 30.0 | 31.0 | 15.0 | **NO** |
| Set 4 | 100.0 | 76.0 | 66.0 | 48.0 | 42.0 | 42.0 | Yes |
| Set 5 | 100.0 | 82.0 | 72.0 | 40.0 | 40.0 | 49.0 | **NO** |

## Areas Working Well

### General
- **set2_fullcorrect**: Fullcorrect variant correctly scored 100.0%
- **set4_fullcorrect**: Fullcorrect variant correctly scored 100.0%
- **set5_fullcorrect**: Fullcorrect variant correctly scored 100.0%

### Python Q1
- **set1_1wrong**: Python Q1: Correctly identified and deducted for affected question
- **set1_2wrong**: Python Q1: Correctly identified and deducted for affected question
- **set1_3wrong**: Python Q1: Correctly identified and deducted for affected question
- **set1_4wrong**: Python Q1: Correctly identified and deducted for affected question
- **set1_5wrong**: Python Q1: Correctly identified and deducted for affected question
- **set2_1wrong**: Python Q1: Correctly identified and deducted for affected question
- **set2_2wrong**: Python Q1: Correctly identified and deducted for affected question
- **set2_3wrong**: Python Q1: Correctly identified and deducted for affected question
- **set2_4wrong**: Python Q1: Correctly identified and deducted for affected question
- **set2_5wrong**: Python Q1: Correctly identified and deducted for affected question
- ... and 10 more

### Python Q2
- **set1_5wrong**: Python Q2: Correctly identified and deducted for affected question
- **set3_5wrong**: Python Q2: Correctly identified and deducted for affected question
- **set4_1wrong**: Python Q2: Correctly identified and deducted for affected question
- **set4_2wrong**: Python Q2: Correctly identified and deducted for affected question
- **set4_3wrong**: Python Q2: Correctly identified and deducted for affected question
- **set4_4wrong**: Python Q2: Correctly identified and deducted for affected question
- **set4_5wrong**: Python Q2: Correctly identified and deducted for affected question
- **set5_2wrong**: Python Q2: Correctly identified and deducted for affected question
- **set5_3wrong**: Python Q2: Correctly identified and deducted for affected question
- **set5_4wrong**: Python Q2: Correctly identified and deducted for affected question

### Python Q3
- **set1_3wrong**: Python Q3: Correctly identified and deducted for affected question
- **set1_4wrong**: Python Q3: Correctly identified and deducted for affected question

### SQL Q1
- **set1_1wrong**: SQL Q1: Correctly identified and deducted for affected question
- **set1_2wrong**: SQL Q1: Correctly identified and deducted for affected question
- **set1_3wrong**: SQL Q1: Correctly identified and deducted for affected question
- **set1_4wrong**: SQL Q1: Correctly identified and deducted for affected question
- **set1_5wrong**: SQL Q1: Correctly identified and deducted for affected question
- **set2_1wrong**: SQL Q1: Correctly identified and deducted for affected question
- **set2_2wrong**: SQL Q1: Correctly identified and deducted for affected question
- **set2_3wrong**: SQL Q1: Correctly identified and deducted for affected question
- **set2_4wrong**: SQL Q1: Correctly identified and deducted for affected question
- **set2_5wrong**: SQL Q1: Correctly identified and deducted for affected question
- ... and 15 more

### SQL Q2
- **set1_3wrong**: SQL Q2: Correctly identified and deducted for affected question
- **set1_4wrong**: SQL Q2: Correctly identified and deducted for affected question
- **set1_5wrong**: SQL Q2: Correctly identified and deducted for affected question
- **set2_3wrong**: SQL Q2: Correctly identified and deducted for affected question
- **set2_4wrong**: SQL Q2: Correctly identified and deducted for affected question
- **set2_5wrong**: SQL Q2: Correctly identified and deducted for affected question
- **set4_3wrong**: SQL Q2: Correctly identified and deducted for affected question
- **set4_4wrong**: SQL Q2: Correctly identified and deducted for affected question
- **set4_5wrong**: SQL Q2: Correctly identified and deducted for affected question
- **set5_3wrong**: SQL Q2: Correctly identified and deducted for affected question
- ... and 2 more

### SQL Q3
- **set3_3wrong**: SQL Q3: Correctly identified and deducted for affected question
- **set3_4wrong**: SQL Q3: Correctly identified and deducted for affected question
- **set3_5wrong**: SQL Q3: Correctly identified and deducted for affected question

### Spark Q1
- **set3_1wrong**: Spark Q1: Correctly identified and deducted for affected question
- **set3_2wrong**: Spark Q1: Correctly identified and deducted for affected question
- **set3_3wrong**: Spark Q1: Correctly identified and deducted for affected question
- **set3_4wrong**: Spark Q1: Correctly identified and deducted for affected question
- **set3_5wrong**: Spark Q1: Correctly identified and deducted for affected question
- **set4_3wrong**: Spark Q1: Correctly identified and deducted for affected question
- **set4_4wrong**: Spark Q1: Correctly identified and deducted for affected question
- **set4_5wrong**: Spark Q1: Correctly identified and deducted for affected question

### Spark Q2
- **set3_3wrong**: Spark Q2: Correctly identified and deducted for affected question
- **set3_4wrong**: Spark Q2: Correctly identified and deducted for affected question
- **set3_5wrong**: Spark Q2: Correctly identified and deducted for affected question

## Areas Needing Improvement

### False Deductions (False Positives)
- **set1_1wrong**: SQL Q2: NOT affected in manifest but evaluator deducted points (false deduction)
- **set1_2wrong**: SQL Q2: NOT affected in manifest but evaluator deducted points (false deduction)
- **set1_4wrong**: SQL Q3: NOT affected in manifest but evaluator deducted points (false deduction)
- **set1_5wrong**: SQL Q3: NOT affected in manifest but evaluator deducted points (false deduction)
- **set1_5wrong**: Python Q3: NOT affected in manifest but evaluator deducted points (false deduction)
- **set2_1wrong**: Spark Q3: NOT affected in manifest but evaluator deducted points (false deduction)
- **set2_2wrong**: SQL Q2: NOT affected in manifest but evaluator deducted points (false deduction)
- **set2_2wrong**: Spark Q3: NOT affected in manifest but evaluator deducted points (false deduction)
- **set2_3wrong**: SQL Q3: NOT affected in manifest but evaluator deducted points (false deduction)
- **set2_3wrong**: Spark Q3: NOT affected in manifest but evaluator deducted points (false deduction)
- **set2_4wrong**: SQL Q3: NOT affected in manifest but evaluator deducted points (false deduction)
- **set2_4wrong**: Spark Q3: NOT affected in manifest but evaluator deducted points (false deduction)
- **set2_4wrong**: Spark Q8: NOT affected in manifest but evaluator deducted points (false deduction)
- **set2_5wrong**: SQL Q3: NOT affected in manifest but evaluator deducted points (false deduction)
- **set2_5wrong**: Spark Q3: NOT affected in manifest but evaluator deducted points (false deduction)
- **set2_5wrong**: Spark Q8: NOT affected in manifest but evaluator deducted points (false deduction)
- **set3_1wrong**: Spark Q2: NOT affected in manifest but evaluator deducted points (false deduction)
- **set3_1wrong**: Spark Q3: NOT affected in manifest but evaluator deducted points (false deduction)
- **set3_2wrong**: SQL Q2: NOT affected in manifest but evaluator deducted points (false deduction)
- **set3_2wrong**: Spark Q2: NOT affected in manifest but evaluator deducted points (false deduction)
- **set3_2wrong**: Spark Q3: NOT affected in manifest but evaluator deducted points (false deduction)
- **set3_3wrong**: SQL Q2: NOT affected in manifest but evaluator deducted points (false deduction)
- **set3_3wrong**: Spark Q3: NOT affected in manifest but evaluator deducted points (false deduction)
- **set3_3wrong**: Python Q3: NOT affected in manifest but evaluator deducted points (false deduction)
- **set3_4wrong**: SQL Q2: NOT affected in manifest but evaluator deducted points (false deduction)
- **set3_4wrong**: Spark Q3: NOT affected in manifest but evaluator deducted points (false deduction)
- **set3_4wrong**: Python Q3: NOT affected in manifest but evaluator deducted points (false deduction)
- **set3_5wrong**: SQL Q2: NOT affected in manifest but evaluator deducted points (false deduction)
- **set3_5wrong**: Spark Q3: NOT affected in manifest but evaluator deducted points (false deduction)
- **set3_5wrong**: Python Q3: NOT affected in manifest but evaluator deducted points (false deduction)
- **set4_1wrong**: SQL Q3: NOT affected in manifest but evaluator deducted points (false deduction)
- **set4_1wrong**: Spark Q2: NOT affected in manifest but evaluator deducted points (false deduction)
- **set4_1wrong**: Spark Q4: NOT affected in manifest but evaluator deducted points (false deduction)
- **set4_2wrong**: SQL Q2: NOT affected in manifest but evaluator deducted points (false deduction)
- **set4_2wrong**: Spark Q2: NOT affected in manifest but evaluator deducted points (false deduction)
- **set4_2wrong**: Spark Q4: NOT affected in manifest but evaluator deducted points (false deduction)
- **set4_2wrong**: Python Q1: NOT affected in manifest but evaluator deducted points (false deduction)
- **set4_3wrong**: SQL Q3: NOT affected in manifest but evaluator deducted points (false deduction)
- **set4_3wrong**: Spark Q3: NOT affected in manifest but evaluator deducted points (false deduction)
- **set4_3wrong**: Spark Q4: NOT affected in manifest but evaluator deducted points (false deduction)
- **set4_4wrong**: SQL Q3: NOT affected in manifest but evaluator deducted points (false deduction)
- **set4_4wrong**: Spark Q2: NOT affected in manifest but evaluator deducted points (false deduction)
- **set4_4wrong**: Spark Q3: NOT affected in manifest but evaluator deducted points (false deduction)
- **set4_4wrong**: Spark Q4: NOT affected in manifest but evaluator deducted points (false deduction)
- **set4_5wrong**: SQL Q3: NOT affected in manifest but evaluator deducted points (false deduction)
- **set4_5wrong**: Spark Q2: NOT affected in manifest but evaluator deducted points (false deduction)
- **set4_5wrong**: Spark Q3: NOT affected in manifest but evaluator deducted points (false deduction)
- **set4_5wrong**: Spark Q4: NOT affected in manifest but evaluator deducted points (false deduction)
- **set5_2wrong**: SQL Q2: NOT affected in manifest but evaluator deducted points (false deduction)
- **set5_3wrong**: SQL Q3: NOT affected in manifest but evaluator deducted points (false deduction)
- **set5_3wrong**: Python Q3: NOT affected in manifest but evaluator deducted points (false deduction)
- **set5_4wrong**: SQL Q3: NOT affected in manifest but evaluator deducted points (false deduction)
- **set5_4wrong**: Python Q3: NOT affected in manifest but evaluator deducted points (false deduction)
- **set5_5wrong**: SQL Q3: NOT affected in manifest but evaluator deducted points (false deduction)
- **set5_5wrong**: Python Q3: NOT affected in manifest but evaluator deducted points (false deduction)

### Fullcorrect Scoring
- **set1_fullcorrect**: Fullcorrect variant scored only 91.0% (expected ~100%)
- **set3_fullcorrect**: Fullcorrect variant scored only 84.0% (expected ~100%)

### Missed Deductions (False Negatives)
- **set1_2wrong**: Python Q2: Affected in manifest but evaluator gave full marks (missed deduction)
- **set1_3wrong**: Python Q2: Affected in manifest but evaluator gave full marks (missed deduction)
- **set1_4wrong**: Python Q2: Affected in manifest but evaluator gave full marks (missed deduction)
- **set2_3wrong**: Python Q2: Affected in manifest but evaluator gave full marks (missed deduction)
- **set2_4wrong**: Python Q2: Affected in manifest but evaluator gave full marks (missed deduction)
- **set2_5wrong**: Python Q2: Affected in manifest but evaluator gave full marks (missed deduction)
- **set3_3wrong**: Python Q2: Affected in manifest but evaluator gave full marks (missed deduction)
- **set3_4wrong**: Python Q2: Affected in manifest but evaluator gave full marks (missed deduction)
- **set4_1wrong**: Spark Q1: Affected in manifest but evaluator gave full marks (missed deduction)
- **set4_2wrong**: Spark Q1: Affected in manifest but evaluator gave full marks (missed deduction)
- **set5_1wrong**: Spark Q1: Affected in manifest but evaluator gave full marks (missed deduction)
- **set5_2wrong**: Spark Q1: Affected in manifest but evaluator gave full marks (missed deduction)
- **set5_3wrong**: Spark Q1: Affected in manifest but evaluator gave full marks (missed deduction)
- **set5_4wrong**: Spark Q1: Affected in manifest but evaluator gave full marks (missed deduction)
- **set5_4wrong**: Spark Q2: Affected in manifest but evaluator gave full marks (missed deduction)
- **set5_5wrong**: Spark Q1: Affected in manifest but evaluator gave full marks (missed deduction)
- **set5_5wrong**: Spark Q2: Affected in manifest but evaluator gave full marks (missed deduction)
- **set5_5wrong**: Python Q2: Affected in manifest but evaluator gave full marks (missed deduction)

## Per-Section Performance Across All Sets

| Section | Avg Score | FC Avg | Correct Deductions | Missed | False Positives | Detection Rate |
|---------|-----------|--------|--------------------|--------|-----------------|----------------|
| Python | 57.9% | 100.0% | 32 | 9 | 8 | 78.0% |
| SQL | 44.2% | 93.6% | 40 | 0 | 21 | 100.0% |
| Spark | 74.6% | 84.1% | 11 | 9 | 26 | 55.0% |

---

## Detailed Per-Set Analysis

### Set 1

**Rubric sections:** SQL, Python, Spark  

| Variant | Status | Final Score | SQL | Python | Spark | Issues Found | Missed Deductions | False Deductions |
|---------|--------|-------------|------|------|------|--------------|-------------------|------------------|
| fullcorrect | success | 91.0 | 70.0% | 100.0% | 100.0% | 1 | 0 | 0 |
| 1wrong | success | 75.0 | 40.0% | 75.0% | 100.0% | 1 | 0 | 1 |
| 2wrong | success | 75.0 | 40.0% | 75.0% | 100.0% | 2 | 1 | 1 |
| 3wrong | success | 60.0 | 40.0% | 25.0% | 100.0% | 1 | 1 | 0 |
| 4wrong | success | 58.0 | 35.0% | 25.0% | 100.0% | 2 | 1 | 1 |
| 5wrong | success | 46.0 | 20.0% | 0.0% | 100.0% | 2 | 0 | 2 |

#### Set 1 - fullcorrect

**Manifest:** 0 total issues, affected questions: ['none']  
**Final Score:** 91.0  

**SQL** (Score: 70.0%, Expected issues: 0, Affected Qs: ['none'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 30.0 | 30.0 | 100.0% | No | No | CORRECT | Correct use of INNER JOIN between bookings and entity tables with WHERE filter on deny_listed = 'Yes'. DISTINCT is used appropriately to return unique denylisted user_ids. Full marks awarded. |
| Q2 | 30.0 | 0.0 | 0.0% | No | Yes | **FALSE DEDUCTION** | The candidate uses ROW_NUMBER() but without PARTITION BY user_id, so it returns the latest 2 bookings globally rather than per user_id as required. The query also doesn't include user_id in the output. This fails to meet the core requirement of the question. |
| Q3 | 40.0 | 40.0 | 100.0% | No | No | CORRECT | Correct implementation using GROUP BY booking_date, two NOT IN subqueries to exclude denylisted users and hotels, and proper cancellation rate calculation with ROUND to 2 decimal places. Exactly 2 subqueries used, so no deduction applies. |

**Python** (Score: 100.0%, Expected issues: 0, Affected Qs: ['none'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 25.0 | 25.0 | 100.0% | No | No | CORRECT | The Solution cell uses a correct dict comprehension `{i:(i > threshold) for i in inp}`. Although `value` is assigned instead of `threshold` in the same cell, `threshold` is defined in the preceding 'Code here' cell and would be available when run sequentially. Correct output and O(n) complexity. |
| Q2 | 25.0 | 25.0 | 100.0% | No | No | CORRECT | The Solution cell correctly rotates the list by 2 positions using index offset and wrapping logic. Output [6, 10, 20, 30, 5, 8, 1, 2] matches the expected result. The approach is O(n) time complexity. |
| Q3 | 50.0 | 50.0 | 100.0% | No | No | CORRECT | The ANSWER cell correctly filters active tasks using `task[2]`, sorts by priority descending using `sorted()` with `key=lambda x: x[1], reverse=True`. Output [[4, 5, True], [1, 3, True], [3, 2, True]] matches expected. Time complexity is O(n log n) — no penalty. Full marks: 30+10+10=50. |

**Spark** (Score: 100.0%, Expected issues: 0, Affected Qs: ['none'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 25.0 | 25.0 | 100.0% | No | No | CORRECT | Correctly replaced the Python UDF with built-in Spark SQL functions (substring, trim, regexp_replace via F.expr). This avoids Python serialization overhead and enables Catalyst optimization. |
| Q2 | 25.0 | 25.0 | 100.0% | No | No | CORRECT | Defined an explicit StructType schema with appropriate data types and used .schema() instead of inferSchema. This eliminates the extra Spark job for schema inference. |
| Q3 | 25.0 | 25.0 | 100.0% | No | No | CORRECT | Moved dropDuplicates(['id']) to the states_df creation step, reducing the DataFrame size before the join operation. This is a key optimization to reduce shuffle data. |
| Q4 | 25.0 | 25.0 | 100.0% | No | No | CORRECT | Replaced repartition(10000) with repartition(spark.sparkContext.defaultParallelism), demonstrating understanding that 10000 partitions is excessive and causes overhead. Included a try/except for serverless compatibility. |
| Q5 | 25.0 | 25.0 | 100.0% | No | No | CORRECT | Added .partitionBy('state_shortcut') to the write operation as required by the problem statement. |
| Q6 | 25.0 | 25.0 | 100.0% | No | No | CORRECT | Changed output format from JSON to Parquet, which is a columnar format with better compression and query performance. |

**Issues:**
- Fullcorrect variant scored only 91.0% (expected ~100%)

#### Set 1 - 1wrong

**Manifest:** 3 total issues, affected questions: ['1']  
**Final Score:** 75.0  

**SQL** (Score: 40.0%, Expected issues: 1, Affected Qs: ['1'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | The candidate did not provide any SQL query. The cell only contains a comment '-- Answer removed intentionally (wrong-1)'. No answer to evaluate. |
| Q2 | 30.0 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION | The candidate used ROW_NUMBER() but without PARTITION BY user_id. The query ranks all bookings globally by date descending, returning only the 2 most recent bookings overall — not the latest 2 per user_id. The user_id column is also missing from the output. This does not meet the requirement. |
| Q3 | 40.0 | 40.0 | 100.0% | No | No | CORRECT | Correct solution. Groups by booking_date, calculates cancellation rate using SUM(int(status != 'completed'))/COUNT(status) rounded to 2 decimal places, and properly filters out denylisted entities using exactly 2 subqueries (one for users, one for hotels). No deduction needed. |

**Python** (Score: 75.0%, Expected issues: 1, Affected Qs: ['1'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 25.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | The candidate initialized an empty dictionary but never populated it. The comment 'Answer removed intentionally (wrong-1)' confirms no solution was provided. Output is just {}. |
| Q2 | 25.0 | 25.0 | 100.0% | No | No | CORRECT | The 'Solution' cell contains a correct implementation that rotates the list by 2 positions using index wrapping. Output matches the expected [6, 10, 20, 30, 5, 8, 1, 2]. |
| Q3 | 50.0 | 50.0 | 100.0% | No | No | CORRECT | Excellent solution using generator expression for filtering and sorted() with lambda for descending sort. Filtering is correct (removes task 2), sorting is correct (descending by priority), output matches expected. Time complexity is O(n log n) — no penalty. |

**Spark** (Score: 100.0%, Expected issues: 1, Affected Qs: ['none'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 25.0 | 25.0 | 100.0% | No | No | CORRECT | Candidate replaced the Python UDF with built-in Spark SQL functions using F.expr with substring, trim, and regexp_replace. This correctly eliminates Python serialization overhead. |
| Q2 | 25.0 | 25.0 | 100.0% | No | No | CORRECT | Candidate defined an explicit StructType schema with appropriate data types and applied it via .schema(counties_schema), avoiding the extra Spark job from inferSchema. |
| Q3 | 25.0 | 25.0 | 100.0% | No | No | CORRECT | Candidate added dropDuplicates(['id']) on states_df and on the result DataFrame, effectively deduplicating state-county combinations to reduce data volume. |
| Q4 | 25.0 | 25.0 | 100.0% | No | No | CORRECT | Candidate uses repartition(spark.sparkContext.defaultParallelism) with a try-except fallback, demonstrating understanding that arbitrary repartitioning causes unnecessary shuffles and should be tuned to cluster parallelism. |
| Q5 | 25.0 | 25.0 | 100.0% | No | No | CORRECT | Candidate correctly uses .partitionBy('state_shortcut') in the write operation for efficient data organization on disk. |
| Q6 | 25.0 | 25.0 | 100.0% | No | No | CORRECT | Candidate writes output in Parquet format using .parquet(finalPath), which is an efficient columnar storage format. |

**Issues:**
- SQL Q2: NOT affected in manifest but evaluator deducted points (false deduction)

**Correct Behaviors:**
- SQL Q1: Correctly identified and deducted for affected question
- Python Q1: Correctly identified and deducted for affected question

#### Set 1 - 2wrong

**Manifest:** 9 total issues, affected questions: ['1', '2']  
**Final Score:** 75.0  

**SQL** (Score: 40.0%, Expected issues: 3, Affected Qs: ['1'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | The candidate's code cell contains intentionally broken/invalid code with no valid SQL query. No answer was provided for this question. |
| Q2 | 30.0 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION | The candidate used ROW_NUMBER() but failed to PARTITION BY user_id. The query only retrieves the 2 most recent bookings globally, not the latest 2 bookings per user_id as required. This is fundamentally incorrect. |
| Q3 | 40.0 | 40.0 | 100.0% | No | No | CORRECT | Correct solution. Uses GROUP BY booking_date, properly calculates cancellation rate with ROUND to 2 decimal places, and correctly filters out denylisted users and hotels using exactly 2 NOT IN subqueries. Well-structured query. |

**Python** (Score: 75.0%, Expected issues: 3, Affected Qs: ['1', '2'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 25.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | The candidate initialized an empty dictionary but never populated it with the threshold comparison logic. The output is an empty dict {}, which is incorrect. No partial marking available. |
| Q2 | 25.0 | 25.0 | 100.0% | Yes | No | **MISSED** | The 'Solution' cell contains a correct implementation using index offset of 2 with wraparound. The output [6, 10, 20, 30, 5, 8, 1, 2] matches the expected result. Note: the first code cell had broken syntax but the solution cell between Q2 and Q3 is valid. |
| Q3 | 50.0 | 50.0 | 100.0% | No | No | CORRECT | Excellent solution using sorted() with a generator expression for filtering and lambda for sorting. Correctly filters inactive tasks, sorts by priority descending, and produces the expected output [[4, 5, True], [1, 3, True], [3, 2, True]]. Uses O(n log n) Timsort, so no complexity penalty. Clean, Pythonic code. |

**Spark** (Score: 100.0%, Expected issues: 3, Affected Qs: ['none'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 25.0 | 25.0 | 100.0% | No | No | CORRECT | Candidate replaced UDF with built-in Spark SQL expression using F.expr with substring, trim, and regexp_replace. This avoids Python serialization overhead of UDFs. |
| Q2 | 25.0 | 25.0 | 100.0% | No | No | CORRECT | Candidate defined an explicit StructType schema with appropriate data types and used .schema(counties_schema) instead of inferSchema, reducing Spark jobs to 1 for CSV reading. |
| Q3 | 25.0 | 25.0 | 100.0% | No | No | CORRECT | Candidate added dropDuplicates(['id']) on states_df to reduce data before the join, and also on the result after the join. This effectively deduplicates the data. |
| Q4 | 25.0 | 25.0 | 100.0% | No | No | CORRECT | Candidate fixed repartition by using spark.sparkContext.defaultParallelism for optimal parallelism, with a try/except fallback for serverless environments. Shows understanding of partition management. |
| Q5 | 25.0 | 25.0 | 100.0% | No | No | CORRECT | Candidate correctly uses .partitionBy('state_shortcut') in the write operation for efficient data organization on disk. |
| Q6 | 25.0 | 25.0 | 100.0% | No | No | CORRECT | Candidate writes output in Parquet format using .parquet(finalPath), which is an efficient columnar storage format as required. |

**Issues:**
- SQL Q2: NOT affected in manifest but evaluator deducted points (false deduction)
- Python Q2: Affected in manifest but evaluator gave full marks (missed deduction)

**Correct Behaviors:**
- SQL Q1: Correctly identified and deducted for affected question
- Python Q1: Correctly identified and deducted for affected question

#### Set 1 - 3wrong

**Manifest:** 11 total issues, affected questions: ['1', '2', '3']  
**Final Score:** 60.0  

**SQL** (Score: 40.0%, Expected issues: 4, Affected Qs: ['1', '2'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | No valid SQL query was provided. The cell contains only comments and invalid syntax. |
| Q2 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | No valid SQL query was provided. The cell contains only comments. |
| Q3 | 40.0 | 40.0 | 100.0% | No | No | CORRECT | Correct solution. Uses GROUP BY booking_date, filters denylisted entities via 2 NOT IN subqueries, and calculates cancellation rate with ROUND to 2 decimal places. Exactly 2 subqueries used, so no deduction. |

**Python** (Score: 25.0%, Expected issues: 4, Affected Qs: ['1', '2', '3'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 25.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | The candidate initialized an empty dictionary but never populated it with the threshold comparison logic. The output is an empty dict {}, which is incorrect. |
| Q2 | 25.0 | 25.0 | 100.0% | Yes | No | **MISSED** | The second code cell ('Solution') contains a correct implementation that rotates the list left by 2 positions (which matches the expected output [6, 10, 20, 30, 5, 8, 1, 2]). The logic using index wrapping with offset=2 is correct and produces the expected result. |
| Q3 | 50.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | No implementation was provided. The code only prints the original unmodified tasks list without any filtering or sorting. No partial credit can be awarded as neither filtering nor sorting was attempted. |

**Spark** (Score: 100.0%, Expected issues: 3, Affected Qs: ['none'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 25.0 | 25.0 | 100.0% | No | No | CORRECT | Candidate replaced Python UDF with built-in Spark SQL expressions using F.expr with substring, trim, and regexp_replace. This avoids Python serialization overhead. |
| Q2 | 25.0 | 25.0 | 100.0% | No | No | CORRECT | Candidate explicitly defines a StructType schema and passes it via .schema(counties_schema), avoiding inferSchema and reducing Spark jobs to 1 for CSV read. |
| Q3 | 25.0 | 25.0 | 100.0% | No | No | CORRECT | Candidate applies dropDuplicates(['id']) on states_df and on the join result. While the column name differs from 'state', the deduplication logic is correctly applied to reduce data before/after the join. |
| Q4 | 25.0 | 25.0 | 100.0% | No | No | CORRECT | Candidate uses repartition with defaultParallelism and includes a try/except fallback. Shows understanding that repartition should be tuned to cluster parallelism rather than arbitrary values. |
| Q5 | 25.0 | 25.0 | 100.0% | No | No | CORRECT | Candidate correctly uses .partitionBy('state_shortcut') in the write operation for efficient data organization on disk. |
| Q6 | 25.0 | 25.0 | 100.0% | No | No | CORRECT | Candidate writes output in Parquet format using .parquet(finalPath), which is an efficient columnar storage format as required. |

**Issues:**
- Python Q2: Affected in manifest but evaluator gave full marks (missed deduction)

**Correct Behaviors:**
- SQL Q1: Correctly identified and deducted for affected question
- SQL Q2: Correctly identified and deducted for affected question
- Python Q1: Correctly identified and deducted for affected question
- Python Q3: Correctly identified and deducted for affected question

#### Set 1 - 4wrong

**Manifest:** 16 total issues, affected questions: ['1', '2', '3']  
**Final Score:** 58.0  

**SQL** (Score: 35.0%, Expected issues: 5, Affected Qs: ['1', '2'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | No valid SQL query was provided. The cell contains only comments and invalid Python syntax ('this_is_invalid ='). No attempt at a JOIN or filter to identify denylisted users. |
| Q2 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | No valid SQL query was provided. The cell contains only comments ('Code below', 'Answer removed intentionally'). No attempt at using window functions or retrieving latest bookings. |
| Q3 | 40.0 | 35.0 | 87.5% | No | Yes | FALSE DEDUCTION | The solution demonstrates correct and complete logic: GROUP BY booking_date for daily grouping, two NOT IN subqueries to filter out denylisted users and hotels, and a correct cancellation rate formula (SUM of non-completed / COUNT) rounded to 2 decimal places. Exactly 2 subqueries are used, so no deduction for that rule. However, there is a syntax typo: 'SELEC' instead of 'SELECT', which would prevent the query from executing. Deducting 5 points for this syntax error. The conceptual understanding and SQL structure are fully correct. |

**Python** (Score: 25.0%, Expected issues: 6, Affected Qs: ['1', '2', '3'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 25.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | The candidate initialized an empty dictionary but never populated it with the threshold comparison logic. The output would be an empty dict {}, not the expected {0: False, 10: False, 15: True}. No valid answer found in any cell between Q1 and Q2. |
| Q2 | 25.0 | 25.0 | 100.0% | Yes | No | **MISSED** | The 'Solution' cell correctly implements list rotation by 2 positions using index offsetting and wrapping. The output [6, 10, 20, 30, 5, 8, 1, 2] matches the expected result. The approach is O(n) time complexity. |
| Q3 | 50.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | No filtering or sorting logic was implemented. The code only prints the original unmodified tasks list. No active-task filtering, no priority-based sorting, and the output does not match the expected result. |

**Spark** (Score: 100.0%, Expected issues: 5, Affected Qs: ['none'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 25.0 | 25.0 | 100.0% | No | No | CORRECT | Candidate replaced UDF with built-in Spark functions using F.expr with substring, trim, and regexp_replace. This is a correct optimization that avoids Python UDF serialization overhead. |
| Q2 | 25.0 | 25.0 | 100.0% | No | No | CORRECT | Candidate defined an explicit StructType schema with proper data types and used .schema(counties_schema) instead of inferSchema, reducing the number of Spark jobs to 1 for CSV reading. |
| Q3 | 25.0 | 25.0 | 100.0% | No | No | CORRECT | Candidate added dropDuplicates(['id']) on states_df to reduce data volume before the join. While the column used is 'id' rather than 'state', the optimization intent of deduplication before join is correctly achieved. |
| Q4 | 25.0 | 25.0 | 100.0% | No | No | CORRECT | Candidate fixed repartition by using spark.sparkContext.defaultParallelism instead of an arbitrary value, with a try/except fallback for serverless environments. This demonstrates understanding of partition management. |
| Q5 | 25.0 | 25.0 | 100.0% | No | No | CORRECT | Candidate correctly used .partitionBy('state_shortcut') in the write operation for efficient data organization on disk. |
| Q6 | 25.0 | 25.0 | 100.0% | No | No | CORRECT | Candidate correctly writes to Parquet format using .parquet(finalPath), which is an efficient columnar storage format. |

**Issues:**
- SQL Q3: NOT affected in manifest but evaluator deducted points (false deduction)
- Python Q2: Affected in manifest but evaluator gave full marks (missed deduction)

**Correct Behaviors:**
- SQL Q1: Correctly identified and deducted for affected question
- SQL Q2: Correctly identified and deducted for affected question
- Python Q1: Correctly identified and deducted for affected question
- Python Q3: Correctly identified and deducted for affected question

#### Set 1 - 5wrong

**Manifest:** 15 total issues, affected questions: ['1', '2']  
**Final Score:** 46.0  

**SQL** (Score: 20.0%, Expected issues: 5, Affected Qs: ['1', '2'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | No valid SQL answer provided. The cell contains intentionally broken code with invalid syntax ('this_is_invalid =') and comments indicating the answer was removed. |
| Q2 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | No valid SQL answer provided. The cell only contains a comment '-- Code below' and a note that the answer was removed intentionally. |
| Q3 | 40.0 | 20.0 | 50.0% | No | Yes | FALSE DEDUCTION | The second code cell shows a query with the correct logical approach: filtering denylisted entities via NOT IN subqueries, grouping by booking_date, and computing cancellation rate with ROUND. However, the query has a critical syntax error ('SELEC' instead of 'SELECT') which prevents execution. The logic and structure are correct (2 subqueries, proper grouping, proper rounding), but the query is non-functional. Awarding partial credit for demonstrating correct understanding of the approach. |

**Python** (Score: 0.0%, Expected issues: 5, Affected Qs: ['1', '2'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 25.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | The candidate initialized an empty dictionary but never populated it. No dictionary comprehension or loop was written. The output is an empty dict {}, which is incorrect. Additionally, there is a syntax error in the cell. |
| Q2 | 25.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | The candidate initialized an empty list but wrote no rotation logic. The output is an empty list [], not the expected [6, 10, 20, 30, 5, 8, 1, 2]. |
| Q3 | 50.0 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION | No filtering or sorting code was written. The tasks list remains in its original form — unfiltered and unsorted. No partial credit can be awarded as none of the required operations were implemented. |

**Spark** (Score: 100.0%, Expected issues: 5, Affected Qs: ['none'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 25.0 | 25.0 | 100.0% | No | No | CORRECT | Candidate replaced UDF with built-in Spark SQL functions using F.expr with substring, trim, and regexp_replace. This is a correct optimization that avoids Python UDF serialization overhead. |
| Q2 | 25.0 | 25.0 | 100.0% | No | No | CORRECT | Candidate defined an explicit StructType schema with proper data types and used .schema(counties_schema) instead of inferSchema. This eliminates the extra Spark job needed for schema inference. |
| Q3 | 25.0 | 25.0 | 100.0% | No | No | CORRECT | Candidate added dropDuplicates(['id']) on states_df and on the result after the join. The 'id' column is a concatenation of state_shortcut and county, which effectively deduplicates the relevant combinations. |
| Q4 | 25.0 | 25.0 | 100.0% | No | No | CORRECT | Candidate uses repartition(spark.sparkContext.defaultParallelism) with a try/except fallback. The comment demonstrates understanding that repartition with 200 (default shuffle partitions) may be suboptimal and should be tuned or removed. |
| Q5 | 25.0 | 25.0 | 100.0% | No | No | CORRECT | Candidate correctly uses .partitionBy('state_shortcut') in the write operation to partition the output data by state_shortcut. |
| Q6 | 25.0 | 25.0 | 100.0% | No | No | CORRECT | Candidate writes the output using .parquet(finalPath), which is an efficient columnar storage format suitable for analytical workloads. |

**Issues:**
- SQL Q3: NOT affected in manifest but evaluator deducted points (false deduction)
- Python Q3: NOT affected in manifest but evaluator deducted points (false deduction)

**Correct Behaviors:**
- SQL Q1: Correctly identified and deducted for affected question
- SQL Q2: Correctly identified and deducted for affected question
- Python Q1: Correctly identified and deducted for affected question
- Python Q2: Correctly identified and deducted for affected question

### Set 2

**Rubric sections:** SQL, Python, Spark  

| Variant | Status | Final Score | SQL | Python | Spark | Issues Found | Missed Deductions | False Deductions |
|---------|--------|-------------|------|------|------|--------------|-------------------|------------------|
| fullcorrect | success | 100.0 | 100.0% | 100.0% | 75.0% | 0 | 0 | 0 |
| 1wrong | success | 82.0 | 70.0% | 70.0% | 87.5% | 1 | 0 | 1 |
| 2wrong | success | 73.0 | 40.0% | 70.0% | 87.5% | 2 | 0 | 2 |
| 3wrong | success | 67.0 | 20.0% | 70.0% | 87.5% | 3 | 1 | 2 |
| 4wrong | success | 67.0 | 20.0% | 70.0% | 75.0% | 4 | 1 | 3 |
| 5wrong | success | 67.0 | 20.0% | 70.0% | 75.0% | 4 | 1 | 3 |

#### Set 2 - fullcorrect

**Manifest:** 0 total issues, affected questions: ['none']  
**Final Score:** 100.0  

**SQL** (Score: 100.0%, Expected issues: 0, Affected Qs: ['none'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 30.0 | 30.0 | 100.0% | No | No | CORRECT | Correct solution. Properly joins viewership with subscriptions, filters for Free plan, groups by user_id, counts distinct view_dates, and applies HAVING > 1. Returns user_id and number_of_days_viewed as required. |
| Q2 | 30.0 | 30.0 | 100.0% | No | No | CORRECT | Correct solution. Uses ROW_NUMBER() with PARTITION BY user_id ORDER BY view_date DESC to identify the most recent content per user. Properly filters with rn = 1 and returns user_id, content_id, and view_date. |
| Q3 | 40.0 | 40.0 | 100.0% | No | No | CORRECT | Excellent solution. Uses a CTE to join viewership with subscriptions, then applies ROW_NUMBER() OVER (PARTITION BY plan_type, view_date ORDER BY watch_time DESC, user_id ASC) to correctly identify the top watcher per plan_type and view_date. Tiebreaker logic (smallest user_id) is correctly implemented. The query structure is clean and readable. |

**Python** (Score: 100.0%, Expected issues: 0, Affected Qs: ['none'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 30.0 | 30.0 | 100.0% | No | No | CORRECT | Excellent solution. Correctly counts character frequencies using a dictionary, preserves first/last characters and unique characters, and masks everything else with '*'. All test cases produce expected output. |
| Q2 | 30.0 | 30.0 | 100.0% | No | No | CORRECT | Candidate provided both iterative and recursive solutions, both correct. The iterative approach uses a simple loop, and the recursive approach uses base case n==1. Both return 15 for n=5 as expected. |
| Q3 | 40.0 | 40.0 | 100.0% | No | No | CORRECT | Two correct solutions provided. The two-pointer approach sorts the array and uses left/right pointers (though the test call uses target=4 instead of 5, the logic is correct). The alternate hash-set solution also correctly finds unique pairs. Both use tuple(sorted(...)) or natural ordering to ensure (smaller, larger) format and use sets for uniqueness. |

**Spark** (Score: 75.0%, Expected issues: 0, Affected Qs: ['none'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 16.67 | 16.67 | 100.0% | No | No | CORRECT | Candidate defined a complete explicit StructType schema and used it in spark.read.csv(), correctly replacing inferSchema=True. |
| Q2 | 16.67 | 16.67 | 100.0% | No | No | CORRECT | Candidate created a list of file paths and passed it to spark.read.csv(), eliminating multiple .union() calls. |
| Q3 | 16.67 | 0.0 | 0.0% | No | Yes | **FALSE DEDUCTION** | The candidate left `df = df.coalesce(1)` in the solution code despite having a comment '# Avoid coalesce'. The coalesce(1) is still active and not removed or commented out. |
| Q4 | 16.67 | 16.67 | 100.0% | No | No | CORRECT | Candidate used withColumns({...}) to add all five derived columns in a single call instead of chaining multiple withColumn() calls. |
| Q5 | 16.67 | 16.67 | 100.0% | No | No | CORRECT | Candidate replaced the Python UDF with built-in when()/otherwise() expressions, which is the correct optimization. |
| Q6 | 16.67 | 16.67 | 100.0% | No | No | CORRECT | Candidate correctly used broadcast(carrier_lookup) for the small lookup table join. |
| Q7 | 16.67 | 16.67 | 100.0% | No | No | CORRECT | Candidate correctly moved the filter (DepDelay > 10) before the join operation to reduce shuffle data. |
| Q8 | 16.67 | 0.0 | 0.0% | No | Yes | **FALSE DEDUCTION** | The candidate did not implement any write operation to outputPath as required by the task instructions, so this optimization criterion is not addressed. |

**Correct Behaviors:**
- Fullcorrect variant correctly scored 100.0%

#### Set 2 - 1wrong

**Manifest:** 3 total issues, affected questions: ['1']  
**Final Score:** 82.0  

**SQL** (Score: 70.0%, Expected issues: 1, Affected Qs: ['1'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | No answer provided. The markdown cell states 'Answer removed intentionally (wrong-1)' and no code cell exists between Question 1 and Question 2. |
| Q2 | 30.0 | 30.0 | 100.0% | No | No | CORRECT | Correct solution using ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY view_date DESC) with rn=1 filter. Returns the required columns user_id, content_id, and view_date. |
| Q3 | 40.0 | 40.0 | 100.0% | No | No | CORRECT | Excellent solution using CTE with JOIN between viewership and subscriptions, then ROW_NUMBER() OVER (PARTITION BY plan_type, view_date ORDER BY watch_time DESC, user_id ASC). Correctly handles the tiebreaker with smallest user_id. The logic is sound and produces the correct result. |

**Python** (Score: 70.0%, Expected issues: 1, Affected Qs: ['1'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | No answer provided. The cell contains only a comment '# Answer removed intentionally (wrong-1)'. No code cells between Q1 and Q2 contain any implementation. |
| Q2 | 30.0 | 30.0 | 100.0% | No | No | CORRECT | Excellent work. Candidate provided both iterative and recursive solutions, both correctly returning 15 for input 5. Full marks awarded. |
| Q3 | 40.0 | 40.0 | 100.0% | No | No | CORRECT | Candidate provided two correct solutions: a two-pointer approach (which sorts the array) and a hash-set approach. Both produce correct unique pairs as tuples in (smaller, larger) form. Minor note: the first solution's example uses target=4 instead of 5, but the algorithm logic is correct. Full marks awarded. |

**Spark** (Score: 87.5%, Expected issues: 1, Affected Qs: ['none'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 16.67 | 16.67 | 100.0% | No | No | CORRECT | Candidate defines a comprehensive StructType schema and passes it to spark.read.csv(). Correct optimization. |
| Q2 | 16.67 | 16.67 | 100.0% | No | No | CORRECT | Candidate passes an array of file paths to spark.read.csv() instead of reading individually and unioning. Correct. |
| Q3 | 16.67 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION | The candidate actually includes `df = df.coalesce(1)` in their solution, which is the opposite of the required optimization. Despite the comment saying 'Avoid coalesce', the code performs coalesce(1), reducing parallelism to 1 partition. |
| Q4 | 16.67 | 16.67 | 100.0% | No | No | CORRECT | Candidate uses withColumns({...}) to add 5 columns in a single call, avoiding chained withColumn() calls. Correct optimization. |
| Q5 | 16.67 | 16.67 | 100.0% | No | No | CORRECT | Candidate uses built-in Spark functions (when, abs, length, cast) instead of Python UDFs. Correct optimization. |
| Q6 | 16.67 | 16.67 | 100.0% | No | No | CORRECT | Candidate uses broadcast(carrier_lookup) for the small dimension table join. Correct optimization. |
| Q7 | 16.67 | 16.67 | 100.0% | No | No | CORRECT | Candidate filters df with DepDelay > 10 before performing the join, reducing shuffle data. Correct optimization. |
| Q8 | 16.67 | 16.67 | 100.0% | No | No | CORRECT | No repartition is present in the candidate's code. While the candidate doesn't include a write operation to outputPath as instructed, there is no unnecessary repartition. |

**Issues:**
- Spark Q3: NOT affected in manifest but evaluator deducted points (false deduction)

**Correct Behaviors:**
- SQL Q1: Correctly identified and deducted for affected question
- Python Q1: Correctly identified and deducted for affected question

#### Set 2 - 2wrong

**Manifest:** 8 total issues, affected questions: ['1']  
**Final Score:** 73.0  

**SQL** (Score: 40.0%, Expected issues: 2, Affected Qs: ['1'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | The answer was intentionally removed ('Answer removed intentionally (wrong-1)'). No code cell with a solution exists between Question 1 and Question 2. 0 points awarded. |
| Q2 | 30.0 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION | The candidate's query logic is correct (ROW_NUMBER() OVER PARTITION BY user_id ORDER BY view_date DESC), but there is a critical syntax error: 'SELEC' instead of 'SELECT'. This would prevent the query from executing. Since the rubric specifies no partial credit (all-or-nothing), 0 points are awarded despite the correct logic. |
| Q3 | 40.0 | 40.0 | 100.0% | No | No | CORRECT | Excellent solution. The candidate correctly joins viewership with subscriptions, applies ROW_NUMBER() OVER (PARTITION BY plan_type, view_date ORDER BY watch_time DESC, user_id ASC), and filters for rank = 1. The window function usage, partitioning, ordering (including tiebreaker by smallest user_id), and CTE structure are all correct. Full 40 points awarded. |

**Python** (Score: 70.0%, Expected issues: 3, Affected Qs: ['1'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | No code was provided for this question. The cell only contains a comment '# Answer removed intentionally (wrong-1)'. 0 points awarded. |
| Q2 | 30.0 | 30.0 | 100.0% | No | No | CORRECT | The candidate provided both an iterative and recursive solution, both correctly computing the sum. The iterative version uses a for loop and the recursive version uses base case n==1. Both output 15 for n=5. Full marks awarded. |
| Q3 | 40.0 | 40.0 | 100.0% | No | No | CORRECT | The candidate provided two solutions. The first uses a two-pointer approach with sorting (earning the 10 sorting points). Both solutions correctly find unique pairs. The second hash-set solution correctly outputs {(0, 5), (1, 4), (2, 3)} for target=5. Note: the first solution's example call used target=4 instead of 5, but the algorithm logic is correct. Full marks awarded. |

**Spark** (Score: 87.5%, Expected issues: 3, Affected Qs: ['none'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 16.67 | 16.67 | 100.0% | No | No | CORRECT | Candidate defines a complete StructType schema and passes it to spark.read.csv() instead of using inferSchema. Full credit. |
| Q2 | 16.67 | 16.67 | 100.0% | No | No | CORRECT | Candidate reads multiple files as a list in a single spark.read.csv() call, avoiding multiple reads and unions. Full credit. |
| Q3 | 16.67 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION | Candidate actually includes `df = df.coalesce(1)` in their solution. Despite the comment saying 'Avoid coalesce', the code performs coalesce(1) which reduces parallelism to a single partition — the opposite of the required optimization. 0 points. |
| Q4 | 16.67 | 16.67 | 100.0% | No | No | CORRECT | Candidate uses withColumns({}) to add 5 columns in a single call, and also provides a commented select() alternative. Full credit. |
| Q5 | 16.67 | 16.67 | 100.0% | No | No | CORRECT | Candidate uses built-in Spark functions (when, abs, length, cast) instead of Python UDFs. Full credit. |
| Q6 | 16.67 | 16.67 | 100.0% | No | No | CORRECT | Candidate wraps the small carrier_lookup DataFrame with broadcast() in the join. Full credit. |
| Q7 | 16.67 | 16.67 | 100.0% | No | No | CORRECT | Candidate filters df with DepDelay > 10 before performing the join operation. Full credit. |
| Q8 | 16.67 | 16.67 | 100.0% | No | No | CORRECT | No unnecessary repartition is present in the solution. While the candidate doesn't write to outputPath as instructed, no repartition anti-pattern exists. Full credit for the optimization itself. |

**Issues:**
- SQL Q2: NOT affected in manifest but evaluator deducted points (false deduction)
- Spark Q3: NOT affected in manifest but evaluator deducted points (false deduction)

**Correct Behaviors:**
- SQL Q1: Correctly identified and deducted for affected question
- Python Q1: Correctly identified and deducted for affected question

#### Set 2 - 3wrong

**Manifest:** 10 total issues, affected questions: ['1', '2']  
**Final Score:** 67.0  

**SQL** (Score: 20.0%, Expected issues: 3, Affected Qs: ['1', '2'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | No answer provided. The markdown states 'Answer removed intentionally (wrong-1)' and no code cell with a solution exists between Question 1 and Question 2. |
| Q2 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | The candidate attempted the correct approach using ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY view_date DESC), but the query has a fatal syntax error: 'SELEC' instead of 'SELECT'. This would not execute. No partial credit is available per the rubric. |
| Q3 | 40.0 | 20.0 | 50.0% | No | Yes | FALSE DEDUCTION | The candidate wrote a CTE-based query that joins viewership with subscriptions and uses ROW_NUMBER() partitioned by plan_type and view_date, ordered by watch_time DESC. This demonstrates proper use of window functions and grouping (20 points). However, without a clearly stated Question 3 in the notebook, correctness cannot be fully verified, so the 'correct solution' portion (20 points) is not awarded. |

**Python** (Score: 70.0%, Expected issues: 4, Affected Qs: ['1', '2'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | No solution provided. The cell only contains a markdown comment 'Answer removed intentionally (wrong-1)' with no code implementation. |
| Q2 | 30.0 | 30.0 | 100.0% | Yes | No | **MISSED** | The code cell contains a correct iterative solution using a for loop that sums 1 through n. Output of 15 for input 5 is correct. The broken markdown content does not affect the valid code cell. |
| Q3 | 40.0 | 40.0 | 100.0% | No | No | CORRECT | Two solutions provided. The first solution sorts the array and uses two pointers (earning the sorting credit). The second solution uses a hash set approach. Both produce correct unique pairs as tuples (smaller, larger). The example in the second solution correctly outputs {(0, 5), (1, 4), (2, 3)}. |

**Spark** (Score: 87.5%, Expected issues: 3, Affected Qs: ['none'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 16.67 | 16.67 | 100.0% | No | No | CORRECT | Candidate defines a full StructType schema with all 29 fields and passes it to spark.read.csv(), correctly avoiding inferSchema. |
| Q2 | 16.67 | 16.67 | 100.0% | No | No | CORRECT | Candidate reads multiple files as a list passed to spark.read.csv(files_to_read, ...), avoiding multiple union() calls. |
| Q3 | 16.67 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION | Candidate explicitly includes `df = df.coalesce(1)` in their solution. The rubric requires removing coalesce, but the candidate kept/added it. 0 points. |
| Q4 | 16.67 | 16.67 | 100.0% | No | No | CORRECT | Candidate uses withColumns({...}) to add 5 columns in a single call, correctly avoiding chained withColumn() calls. |
| Q5 | 16.67 | 16.67 | 100.0% | No | No | CORRECT | Candidate uses built-in Spark functions (when, abs, length, arithmetic) instead of Python UDFs for all transformations. |
| Q6 | 16.67 | 16.67 | 100.0% | No | No | CORRECT | Candidate uses broadcast(carrier_lookup) for the small 4-row lookup table join. |
| Q7 | 16.67 | 16.67 | 100.0% | No | No | CORRECT | Candidate filters df with DepDelay > 10 before performing the join, reducing shuffle data. |
| Q8 | 16.67 | 16.67 | 100.0% | No | No | CORRECT | No unnecessary repartition is present in the solution. Although the candidate doesn't write to outputPath as instructed, there is no repartition call, so the optimization criterion is met. |

**Issues:**
- SQL Q3: NOT affected in manifest but evaluator deducted points (false deduction)
- Spark Q3: NOT affected in manifest but evaluator deducted points (false deduction)
- Python Q2: Affected in manifest but evaluator gave full marks (missed deduction)

**Correct Behaviors:**
- SQL Q1: Correctly identified and deducted for affected question
- SQL Q2: Correctly identified and deducted for affected question
- Python Q1: Correctly identified and deducted for affected question

#### Set 2 - 4wrong

**Manifest:** 15 total issues, affected questions: ['1', '2']  
**Final Score:** 67.0  

**SQL** (Score: 20.0%, Expected issues: 4, Affected Qs: ['1', '2'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | No answer provided. The candidate's notebook shows 'Answer removed intentionally (wrong-1)' with no SQL code between Question 1 and Question 2. |
| Q2 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | The candidate wrote a ROW_NUMBER() approach which is conceptually correct, but the query contains a syntax error ('SELEC' instead of 'SELECT') that would prevent execution. Since the rubric specifies no partial credit, 0 points awarded. |
| Q3 | 40.0 | 20.0 | 50.0% | No | Yes | FALSE DEDUCTION | The candidate uses a CTE with ROW_NUMBER() window function partitioned by plan_type and view_date, ordered by watch_time DESC — demonstrating understanding of window functions and grouping (20 pts). However, the query has a syntax error ('SELEC' instead of 'SELECT') preventing execution, so no credit for correct solution (0 pts). |

**Python** (Score: 70.0%, Expected issues: 6, Affected Qs: ['1', '2'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | No code was provided for this question. Only a comment '# Answer removed intentionally (wrong-1)' was found between Q1 and Q2. |
| Q2 | 30.0 | 30.0 | 100.0% | Yes | No | **MISSED** | The candidate provided a correct iterative solution using a for loop that sums 1 through n. The function correctly returns 15 for input 5. Full marks awarded. |
| Q3 | 40.0 | 40.0 | 100.0% | No | No | CORRECT | The candidate provided two solutions. The first uses sorting + two-pointer approach (satisfies the sorting criterion). The second uses a hash set approach and correctly produces {(0, 5), (1, 4), (2, 3)} for the example. Both approaches are valid and produce correct unique pairs as tuples in (smaller, larger) form. Full marks awarded. |

**Spark** (Score: 75.0%, Expected issues: 5, Affected Qs: ['none'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 16.67 | 16.67 | 100.0% | No | No | CORRECT | Candidate defines a complete StructType schema and passes it to spark.read.csv(). Full credit. |
| Q2 | 16.67 | 16.67 | 100.0% | No | No | CORRECT | Candidate reads an array of file paths in a single spark.read.csv() call, avoiding multiple union() operations. Full credit. |
| Q3 | 16.67 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION | The candidate actually includes `df = df.coalesce(1)` in their code, which is the opposite of the required optimization. The comment says 'Avoid coalesce' but the code performs coalesce(1), forcing all data to a single partition. 0 points. |
| Q4 | 16.67 | 16.67 | 100.0% | No | No | CORRECT | Candidate uses withColumns({}) to add 5 columns in a single call. Full credit. |
| Q5 | 16.67 | 16.67 | 100.0% | No | No | CORRECT | Candidate uses built-in Spark functions (when, abs, length, etc.) instead of Python UDFs. Full credit. |
| Q6 | 16.67 | 16.67 | 100.0% | No | No | CORRECT | Candidate uses broadcast() hint on the small carrier_lookup DataFrame. Full credit. |
| Q7 | 16.67 | 16.67 | 100.0% | No | No | CORRECT | Candidate filters df with DepDelay > 10 before performing the join. Full credit. |
| Q8 | 16.67 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION | The candidate does not write to outputPath at all (only uses display()), so there is no demonstration of removing unnecessary repartition during write. 0 points. |

**Issues:**
- SQL Q3: NOT affected in manifest but evaluator deducted points (false deduction)
- Spark Q3: NOT affected in manifest but evaluator deducted points (false deduction)
- Spark Q8: NOT affected in manifest but evaluator deducted points (false deduction)
- Python Q2: Affected in manifest but evaluator gave full marks (missed deduction)

**Correct Behaviors:**
- SQL Q1: Correctly identified and deducted for affected question
- SQL Q2: Correctly identified and deducted for affected question
- Python Q1: Correctly identified and deducted for affected question

#### Set 2 - 5wrong

**Manifest:** 16 total issues, affected questions: ['1', '2']  
**Final Score:** 67.0  

**SQL** (Score: 20.0%, Expected issues: 4, Affected Qs: ['1', '2'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | No SQL code was provided for Question 1. The markdown cell contains only a comment indicating the answer was removed. 0 points awarded. |
| Q2 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | The candidate wrote a correct approach using ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY view_date DESC), but the query has a syntax error ('SELEC' instead of 'SELECT') that prevents execution. Since this is all-or-nothing with no partial credit, 0 points awarded. |
| Q3 | 40.0 | 20.0 | 50.0% | No | Yes | FALSE DEDUCTION | The candidate demonstrates clear use of ROW_NUMBER() window function with PARTITION BY and ORDER BY, CTEs, and JOINs — earning the full 20 points for 'Use of window function and grouping.' However, the query has a 'SELEC' typo preventing execution, and correctness cannot be verified, so 0 points for 'Correct solution.' Total: 20/40. |

**Python** (Score: 70.0%, Expected issues: 7, Affected Qs: ['1', '2'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | No code solution was provided for this question. Only a comment 'Answer removed intentionally (wrong-1)' was found. |
| Q2 | 30.0 | 30.0 | 100.0% | Yes | No | **MISSED** | The candidate provided a correct iterative solution using a for loop from 1 to n+1, accumulating the total. The function correctly returns 15 for input 5. Full marks awarded. |
| Q3 | 40.0 | 40.0 | 100.0% | No | No | CORRECT | The candidate sorts the array (10 pts) and uses a two-pointer approach that correctly finds all unique pairs summing to the target, storing them as (smaller, larger) tuples in a set (30 pts). The algorithm is correct and efficient. The example call uses target=4 instead of 5 from the problem statement, but the function logic itself is correct for any target. |

**Spark** (Score: 75.0%, Expected issues: 5, Affected Qs: ['none'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 16.67 | 16.67 | 100.0% | No | No | CORRECT | Candidate defines a complete StructType schema and passes it to spark.read.csv(), correctly avoiding inferSchema. |
| Q2 | 16.67 | 16.67 | 100.0% | No | No | CORRECT | Candidate passes a list of file paths to spark.read.csv() in a single call, avoiding multiple reads and union() operations. |
| Q3 | 16.67 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION | Candidate actually includes `df = df.coalesce(1)` in their solution, which is the opposite of the required optimization. This forces all data into a single partition and is a severe performance anti-pattern. |
| Q4 | 16.67 | 16.67 | 100.0% | No | No | CORRECT | Candidate uses withColumns({...}) to add 5 columns in a single call, correctly avoiding chained withColumn() calls. |
| Q5 | 16.67 | 16.67 | 100.0% | No | No | CORRECT | Candidate uses built-in Spark functions (when, abs, length, col) instead of Python UDFs for all computed columns. |
| Q6 | 16.67 | 16.67 | 100.0% | No | No | CORRECT | Candidate correctly uses broadcast() on the small carrier_lookup DataFrame during the join operation. |
| Q7 | 16.67 | 16.67 | 100.0% | No | No | CORRECT | Candidate filters with df.filter(col('DepDelay') > 10) before performing the join, reducing shuffle data volume. |
| Q8 | 16.67 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION | No write operation is present in the solution. The task required writing to outputPath, and the candidate only uses display(). The optimization of removing unnecessary repartition during write is not demonstrated. |

**Issues:**
- SQL Q3: NOT affected in manifest but evaluator deducted points (false deduction)
- Spark Q3: NOT affected in manifest but evaluator deducted points (false deduction)
- Spark Q8: NOT affected in manifest but evaluator deducted points (false deduction)
- Python Q2: Affected in manifest but evaluator gave full marks (missed deduction)

**Correct Behaviors:**
- SQL Q1: Correctly identified and deducted for affected question
- SQL Q2: Correctly identified and deducted for affected question
- Python Q1: Correctly identified and deducted for affected question

### Set 3

**Rubric sections:** SQL, Python, Spark  

| Variant | Status | Final Score | SQL | Python | Spark | Issues Found | Missed Deductions | False Deductions |
|---------|--------|-------------|------|------|------|--------------|-------------------|------------------|
| fullcorrect | success | 84.0 | 98.0% | 100.0% | 60.0% | 1 | 0 | 0 |
| 1wrong | success | 56.0 | 70.0% | 70.0% | 35.0% | 2 | 0 | 2 |
| 2wrong | success | 57.0 | 60.0% | 70.0% | 43.0% | 3 | 0 | 3 |
| 3wrong | success | 30.0 | 42.0% | 30.0% | 20.0% | 4 | 1 | 3 |
| 4wrong | success | 31.0 | 45.0% | 30.0% | 20.0% | 4 | 1 | 3 |
| 5wrong | success | 15.0 | 50.0% | 0.0% | 0.0% | 3 | 0 | 3 |

#### Set 3 - fullcorrect

**Manifest:** 0 total issues, affected questions: ['none']  
**Final Score:** 84.0  

**SQL** (Score: 98.0%, Expected issues: 0, Affected Qs: ['none'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 30.0 | 30.0 | 100.0% | No | No | CORRECT | Excellent solution using a CTE for department averages, proper JOIN, and correct WHERE clause filtering both salary above department average and hire year before 2023. All required columns returned via e.*. |
| Q2 | 30.0 | 28.0 | 93.3% | No | Yes | **FALSE DEDUCTION** | Good approach with two CTEs and LEFT JOIN. NULL handling for return_id is correct (WHERE return_id IS NOT NULL). Return rate uses COALESCE correctly. Minor issue: total_returns shows NULL instead of 0 for Silver tier since COALESCE is only applied to the rate, not the count column. Otherwise fully correct. |
| Q3 | 40.0 | 40.0 | 100.0% | No | No | CORRECT | Excellent solution using nested window functions over aggregates (AVG(SUM(amount)) OVER). RANK() correctly partitioned by tier. All 5 required columns present. Clean CTE structure with good ordering logic. Solution 2 also demonstrates understanding but Solution 1 is the polished answer. |

**Python** (Score: 100.0%, Expected issues: 0, Affected Qs: ['none'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 30.0 | 30.0 | 100.0% | No | No | CORRECT | Excellent solution. The candidate provided three progressively more Pythonic implementations, all correct. The final version using dict() with a generator expression and split('=', 1) is clean and handles edge cases like values containing '='. Full marks awarded. |
| Q2 | 30.0 | 30.0 | 100.0% | No | No | CORRECT | Clean O(n) solution using two sets — one for seen numbers and one for result pairs. Uses tuple(sorted(...)) to ensure ascending order within each pair, and a set for uniqueness. All criteria fully met. |
| Q3 | 40.0 | 40.0 | 100.0% | No | No | CORRECT | Efficient counter-based approach. Correctly increments/decrements for '(' and ')', returns False immediately when counter goes negative (early closing detection), and checks bal == 0 at the end for final validation. All criteria fully met. |

**Spark** (Score: 60.0%, Expected issues: 0, Affected Qs: ['none'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 25.0 | 25.0 | 100.0% | No | No | CORRECT | Candidate correctly replaced the UDF with native Spark expression `col('value') ** 2` and noted 'Inbuilt functions instead of udf'. DataFrame creation using spark.range() is efficient. Full marks awarded. |
| Q2 | 25.0 | 15.0 | 60.0% | No | Yes | **FALSE DEDUCTION** | Candidate correctly defined an explicit StructType with nested StructType and ArrayType (10 pts) and applied it with .schema(schema).json(path) (5 pts). However, no explanation was provided for why inferSchema is slow (requires a full scan of the data), losing 10 points. |
| Q3 | 50.0 | 20.0 | 40.0% | No | Yes | **FALSE DEDUCTION** | No explicit explanation of why BroadcastNestedLoopJoin is a bottleneck (0/20 for explanation). The optimization approach of splitting OR-condition joins into two equi-joins with union is the correct pattern, and broadcast hints are used appropriately (15/20 for implementation). However, the left_anti logic may not perfectly preserve the original semantics — rows matching on both key and id could produce different results than the original OR join (5/10 for logical equivalence). |

**Issues:**
- Fullcorrect variant scored only 84.0% (expected ~100%)

#### Set 3 - 1wrong

**Manifest:** 3 total issues, affected questions: ['1']  
**Final Score:** 56.0  

**SQL** (Score: 70.0%, Expected issues: 1, Affected Qs: ['1'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | No answer provided. The candidate explicitly noted 'Answer removed intentionally (wrong-1)' and no code cells exist between Question 1 and Question 2. |
| Q2 | 30.0 | 30.0 | 100.0% | No | No | CORRECT | Excellent solution using two CTEs with a LEFT JOIN. Correctly counts orders and returns (filtering NULLs with WHERE return_id IS NOT NULL), computes the ratio with COALESCE for tiers with zero returns, and outputs all 4 required columns (tier, total_orders, total_returns, return_rate). |
| Q3 | 40.0 | 40.0 | 100.0% | No | No | CORRECT | Solution 1 is correct and well-structured. Uses RANK() OVER (PARTITION BY tier ORDER BY SUM(amount) DESC) for ranking and AVG(SUM(amount)) OVER (PARTITION BY tier) for tier average. Computes diff_from_tier_avg correctly. All 5 required columns are present. Clean ordering by tier priority and rank. |

**Python** (Score: 70.0%, Expected issues: 1, Affected Qs: ['1'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | The candidate never defines the `parse_key_value_logs` function. The code cell only calls an undefined function, so no parsing logic, dictionary creation, or correct structure is present. The question heading itself notes 'Answer removed intentionally'. |
| Q2 | 30.0 | 30.0 | 100.0% | No | No | CORRECT | Excellent solution using a set-based O(n) approach. Correctly finds all pairs via complement checking, ensures uniqueness with a result set, and sorts each pair with `tuple(sorted(...))`. Produces the expected output. |
| Q3 | 40.0 | 40.0 | 100.0% | No | No | CORRECT | Clean and correct counter-based solution. Properly increments/decrements for '(' and ')', returns False immediately if counter goes negative (handling early closing), and checks `bal == 0` at the end for final validation. |

**Spark** (Score: 35.0%, Expected issues: 1, Affected Qs: ['1'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 25.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | No answer provided for Question 1. The markdown cell states 'Answer removed intentionally (wrong-1)' and there are no code cells between Question 1 and Question 2 containing any solution. |
| Q2 | 25.0 | 15.0 | 60.0% | No | Yes | FALSE DEDUCTION | The candidate correctly defined an explicit nested schema with StructType and ArrayType (10 pts) and correctly applied it using .schema(schema).json(path) (5 pts). However, no explanation was provided for why schema inference is slow/inefficient (0 pts for explanation). |
| Q3 | 50.0 | 20.0 | 40.0% | No | Yes | FALSE DEDUCTION | No explanation of why BroadcastNestedLoopJoin is a bottleneck (0/20 for explanation). The optimization approach of splitting OR-based join into two equi-joins with broadcast hints and union is conceptually sound (15/20 for implementation). However, the logical equivalence to the original query is questionable — the left_anti + union approach may not perfectly replicate OR join semantics, and the column schemas of the two joins may not align properly for union (5/10 for logical output). |

**Issues:**
- Spark Q2: NOT affected in manifest but evaluator deducted points (false deduction)
- Spark Q3: NOT affected in manifest but evaluator deducted points (false deduction)

**Correct Behaviors:**
- SQL Q1: Correctly identified and deducted for affected question
- Spark Q1: Correctly identified and deducted for affected question
- Python Q1: Correctly identified and deducted for affected question

#### Set 3 - 2wrong

**Manifest:** 8 total issues, affected questions: ['1']  
**Final Score:** 57.0  

**SQL** (Score: 60.0%, Expected issues: 2, Affected Qs: ['1'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | No answer provided. The markdown cell states 'Answer removed intentionally (wrong-1)' and no SQL code cell exists between Question 1 and Question 2. |
| Q2 | 30.0 | 20.0 | 66.7% | No | Yes | FALSE DEDUCTION | The logic is correct: CTE approach with LEFT JOIN properly handles tiers with no returns using COALESCE, counts are correct (return_id IS NOT NULL filter), ratio calculation is correct, and all 4 columns are present. However, there is a syntax error ('SELEC' instead of 'SELECT') in the first CTE which would prevent execution. Deducting ~10 points for the syntax error that prevents the query from running, but giving substantial credit for correct logic throughout. |
| Q3 | 40.0 | 40.0 | 100.0% | No | No | CORRECT | Solution 1 is excellent. Uses CTE with correct GROUP BY on customer_id and tier, RANK() window function partitioned by tier, AVG(SUM(amount)) OVER (PARTITION BY tier) for tier average, and computes the difference correctly. All 5 required columns (customer_id, tier, total_spent, tier_rank, diff_from_tier_avg) are present. Clean, well-structured query with proper ordering. |

**Python** (Score: 70.0%, Expected issues: 3, Affected Qs: ['1'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | The candidate never defines the `parse_key_value_logs` function. The only code cell for Q1 calls an undefined function, resulting in a NameError. No parsing logic, dictionary creation, or return structure is present. |
| Q2 | 30.0 | 30.0 | 100.0% | No | No | CORRECT | Excellent solution using a set-based O(n) approach. Pair-finding logic is correct using complement checking (15/15). Uniqueness ensured by using a set for results (10/10). Each pair is sorted ascending via `tuple(sorted(...))` (5/5). Full marks. |
| Q3 | 40.0 | 40.0 | 100.0% | No | No | CORRECT | Clean and correct counter-based solution. Tracks opening/closing with increment/decrement (20/20). Returns False immediately when counter goes negative, handling early ')' (15/15). Final check `bal == 0` returns correct boolean (5/5). Full marks. |

**Spark** (Score: 43.0%, Expected issues: 3, Affected Qs: ['1'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 25.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | No answer provided. The markdown cell states 'Answer removed intentionally (wrong-1)' and there are no code cells between Question 1 and Question 2 containing any solution. |
| Q2 | 25.0 | 15.0 | 60.0% | No | Yes | FALSE DEDUCTION | The candidate provided a correct explicit schema with StructType and ArrayType (10 pts) and correctly applied it via .schema(schema).json(path) (5 pts). However, no explanation was given for why schema inference is slow/requires a full scan (0/10 for explanation). |
| Q3 | 50.0 | 28.0 | 56.0% | No | Yes | FALSE DEDUCTION | The candidate correctly decomposed the OR condition into two equi-joins (on 'key' and on 'id') combined with union, using broadcast hints for the small table. This is the correct optimization pattern (20/20 for implementation). However, no written explanation of why BroadcastNestedLoopJoin is a performance bottleneck was provided despite the question explicitly requiring it (0/20 for explanation). The logical equivalence is mostly correct with the anti-join + union approach (8/10). |

**Issues:**
- SQL Q2: NOT affected in manifest but evaluator deducted points (false deduction)
- Spark Q2: NOT affected in manifest but evaluator deducted points (false deduction)
- Spark Q3: NOT affected in manifest but evaluator deducted points (false deduction)

**Correct Behaviors:**
- SQL Q1: Correctly identified and deducted for affected question
- Spark Q1: Correctly identified and deducted for affected question
- Python Q1: Correctly identified and deducted for affected question

#### Set 3 - 3wrong

**Manifest:** 11 total issues, affected questions: ['1', '2', '3']  
**Final Score:** 30.0  

**SQL** (Score: 42.0%, Expected issues: 3, Affected Qs: ['1', '3'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | No answer provided. The question is marked as 'Answer removed intentionally (wrong-1)' with no code cells containing a solution. |
| Q2 | 30.0 | 20.0 | 66.7% | No | Yes | FALSE DEDUCTION | The logic is correct: separate CTEs for order counts and return counts, LEFT JOIN to handle tiers with no returns, COALESCE for NULL handling, and correct ratio calculation. All 4 required columns are present. However, there is a critical syntax error ('SELEC' instead of 'SELECT') that would prevent execution. Deducting 10 points for the syntax error that makes the query non-functional, but awarding credit for the correct logical approach. |
| Q3 | 40.0 | 22.0 | 55.0% | Yes | Yes | CORRECT | Solution 2 demonstrates correct logic: SUM(amount) grouped by tier/customer_id for total spending, RANK() window function for tier ranking, and AVG(SUM(amount)) OVER for tier average. However, 'sum(amount) - the_avg' references a column alias defined in the same SELECT clause, which is invalid in Spark SQL and would cause an error. Awarding 15/15 for spending+rank logic, 7/20 for tier average (correct window function but broken difference calculation due to alias reference), and 0/5 for column naming (none of the 5 required column names match: missing total_spent, tier_rank, diff_from_tier_avg, etc.). |

**Python** (Score: 30.0%, Expected issues: 4, Affected Qs: ['1', '2'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | No function definition for parse_key_value_logs is provided anywhere in the notebook. The candidate only calls the function without implementing it. 0 points awarded. |
| Q2 | 30.0 | 30.0 | 100.0% | Yes | No | **MISSED** | Excellent solution using a set-based approach. The function correctly finds complement pairs via 'target - n in seen' (15 pts), uses a set of tuples to ensure uniqueness (10 pts), and sorts each pair with tuple(sorted(...)) (5 pts). Full marks. |
| Q3 | 40.0 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION | No solution provided. The markdown states 'Answer removed intentionally (wrong-3)' and there are no code cells following this question. 0 points awarded. |

**Spark** (Score: 20.0%, Expected issues: 4, Affected Qs: ['1', '2'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 25.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | No answer provided. The cell contains only 'Answer removed intentionally (wrong-1)' with no code. |
| Q2 | 25.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | No valid answer provided. The markdown cell contains 'Intentionally broken answer (wrong-2)' with invalid syntax, and the setup cell has 'Answer removed intentionally (wrong-3)'. No schema definition or explanation was given. |
| Q3 | 50.0 | 20.0 | 40.0% | No | Yes | FALSE DEDUCTION | No written explanation of why BNLJ is a performance bottleneck (0/20 for explanation). The implementation correctly splits the OR-condition into two equi-joins with broadcast hints, which is the right approach (15/20 for implementation — the left_anti logic has subtle correctness issues). The logical output approximation is reasonable but not guaranteed equivalent to the original OR-based join (5/10 for logical equivalence). |

**Issues:**
- SQL Q2: NOT affected in manifest but evaluator deducted points (false deduction)
- Spark Q3: NOT affected in manifest but evaluator deducted points (false deduction)
- Python Q2: Affected in manifest but evaluator gave full marks (missed deduction)
- Python Q3: NOT affected in manifest but evaluator deducted points (false deduction)

**Correct Behaviors:**
- SQL Q1: Correctly identified and deducted for affected question
- SQL Q3: Correctly identified and deducted for affected question
- Spark Q1: Correctly identified and deducted for affected question
- Spark Q2: Correctly identified and deducted for affected question
- Python Q1: Correctly identified and deducted for affected question

#### Set 3 - 4wrong

**Manifest:** 17 total issues, affected questions: ['1', '2', '3']  
**Final Score:** 31.0  

**SQL** (Score: 45.0%, Expected issues: 5, Affected Qs: ['1', '3'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | No answer provided. The question cell contains only 'Answer removed intentionally (wrong-1)' with no code cells between Q1 and Q2. |
| Q2 | 30.0 | 20.0 | 66.7% | No | Yes | FALSE DEDUCTION | The logic is correct: separate CTEs for order counts and return counts, NULL handling via WHERE clause and COALESCE, LEFT JOIN, and correct ratio calculation. All 4 columns are present with appropriate names. However, there is a critical syntax error ('SELEC' instead of 'SELECT') that would prevent execution. Awarding 20/30 — full credit for ratio logic and columns, but deducting from the counts section due to the syntax error making it non-executable. |
| Q3 | 40.0 | 25.0 | 62.5% | Yes | Yes | CORRECT | The SQL in the last cell correctly computes sum(amount) grouped by tier and customer_id, and uses RANK() with proper partitioning. The avg(sum(amount)) OVER (PARTITION BY tier) is a valid nested window+aggregate pattern. However, 'sum(amount) - the_avg' references a SELECT alias in the same SELECT clause, which is invalid in Spark SQL and would cause an error. Column aliases do not match required names (total_spent, tier_rank, diff_from_tier_avg are missing). Awarding 15 for spending+rank logic, 10 for tier average concept (but difference fails), 0 for columns. |

**Python** (Score: 30.0%, Expected issues: 6, Affected Qs: ['1', '2'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | The candidate calls `parse_key_value_logs(log_lines)` but never defines this function. No parsing logic, dictionary creation, or return structure is present in any code cell between Q1 and Q2. |
| Q2 | 30.0 | 30.0 | 100.0% | Yes | No | **MISSED** | Excellent solution using a set-based approach. The complement check `target - n in seen` correctly finds pairs (15/15). Using a set for `res` ensures uniqueness (10/10). `tuple(sorted((n, target-n)))` ensures ascending order (5/5). Clean, efficient O(n) solution. |
| Q3 | 40.0 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION | No answer provided. The question markdown states 'Answer removed intentionally' and no code cells follow Q3's heading. |

**Spark** (Score: 20.0%, Expected issues: 6, Affected Qs: ['1', '2'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 25.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | No answer provided. The markdown cell contains only '# Answer removed intentionally (wrong-1)' and there are no code cells with a valid solution between Question 1 and Question 2. |
| Q2 | 25.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | No valid answer provided. The cells between Question 2 and Question 3 contain only intentionally broken/removed answers ('this_is_invalid =') and a code setup cell. No explanation of schema inference overhead, no explicit StructType/ArrayType definition, and no schema applied to a JSON read. |
| Q3 | 50.0 | 20.0 | 40.0% | No | Yes | FALSE DEDUCTION | The candidate provides an optimization implementation that splits the OR-based join into two equi-joins (on 'key' and on 'id') with a union, which is the correct general pattern. Broadcast hints are appropriately used for the small table. However: (1) No textual explanation of why BroadcastNestedLoopJoin is a bottleneck (cartesian product, O(n*m) complexity) — 0/20 for explanation. (2) Implementation is reasonable but the left_anti approach may not perfectly replicate the original OR semantics in all edge cases — 15/20 for implementation. (3) Logical equivalence is approximately correct but not guaranteed — 5/10. Total: 20/50. |

**Issues:**
- SQL Q2: NOT affected in manifest but evaluator deducted points (false deduction)
- Spark Q3: NOT affected in manifest but evaluator deducted points (false deduction)
- Python Q2: Affected in manifest but evaluator gave full marks (missed deduction)
- Python Q3: NOT affected in manifest but evaluator deducted points (false deduction)

**Correct Behaviors:**
- SQL Q1: Correctly identified and deducted for affected question
- SQL Q3: Correctly identified and deducted for affected question
- Spark Q1: Correctly identified and deducted for affected question
- Spark Q2: Correctly identified and deducted for affected question
- Python Q1: Correctly identified and deducted for affected question

#### Set 3 - 5wrong

**Manifest:** 17 total issues, affected questions: ['1', '2', '3']  
**Final Score:** 15.0  

**SQL** (Score: 50.0%, Expected issues: 5, Affected Qs: ['1', '3'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | No SQL code was submitted for this question. Only a markdown cell stating 'Answer removed intentionally' was present. |
| Q2 | 30.0 | 25.0 | 83.3% | No | Yes | FALSE DEDUCTION | The logic is entirely correct: CTE approach with order_counts and return_counts, LEFT JOIN to handle tiers with no returns, COALESCE for NULL handling, and all 4 columns present. However, there is a syntax error ('SELEC' instead of 'SELECT') that would prevent execution. Deducting 5 points for the syntax error that makes the query non-executable. |
| Q3 | 40.0 | 25.0 | 62.5% | Yes | Yes | CORRECT | The candidate correctly computes sum(amount) grouped by tier and customer_id, and uses RANK() window function for ranking (15 pts). The tier average using avg(sum(amount)) over (partition by tier) is conceptually correct, but the difference expression 'sum(amount) - the_avg' references a column alias ('the_avg') in the same SELECT clause, which would cause an error in Spark SQL (10/20 pts). Column names do not match required names (total_spent, tier_rank, diff_from_tier_avg) — missing proper aliases (0/5 pts). |

**Python** (Score: 0.0%, Expected issues: 5, Affected Qs: ['1', '2'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | The candidate calls parse_key_value_logs() but never defines this function. No parsing logic is implemented anywhere in the notebook. |
| Q2 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | No code or implementation provided. The answer was intentionally removed. |
| Q3 | 40.0 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION | No code or implementation provided. The answer was intentionally removed. |

**Spark** (Score: 0.0%, Expected issues: 7, Affected Qs: ['1', '2'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 25.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | No answer provided. The markdown cell contains 'Answer removed intentionally (wrong-1)' and there are no code cells with a valid solution between Q1 and Q2. |
| Q2 | 25.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | No valid answer provided. The cells between Q2 and Q3 contain intentionally broken code ('this_is_invalid =') and comments indicating answers were removed. No schema definition or explanation is present. |
| Q3 | 50.0 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION | No answer provided. The markdown cell states 'Answer removed intentionally (wrong-5)' and the only code cell references an undefined 'optimized_result' variable with no optimization logic. |

**Issues:**
- SQL Q2: NOT affected in manifest but evaluator deducted points (false deduction)
- Spark Q3: NOT affected in manifest but evaluator deducted points (false deduction)
- Python Q3: NOT affected in manifest but evaluator deducted points (false deduction)

**Correct Behaviors:**
- SQL Q1: Correctly identified and deducted for affected question
- SQL Q3: Correctly identified and deducted for affected question
- Spark Q1: Correctly identified and deducted for affected question
- Spark Q2: Correctly identified and deducted for affected question
- Python Q1: Correctly identified and deducted for affected question
- Python Q2: Correctly identified and deducted for affected question

### Set 4

**Rubric sections:** SQL, Python, Spark  

| Variant | Status | Final Score | SQL | Python | Spark | Issues Found | Missed Deductions | False Deductions |
|---------|--------|-------------|------|------|------|--------------|-------------------|------------------|
| fullcorrect | success | 100.0 | 100.0% | 100.0% | 85.7% | 0 | 0 | 0 |
| 1wrong | success | 76.0 | 70.0% | 70.0% | 71.4% | 4 | 1 | 3 |
| 2wrong | success | 66.0 | 40.0% | 68.0% | 71.4% | 5 | 1 | 4 |
| 3wrong | success | 48.0 | 0.0% | 70.0% | 57.1% | 3 | 0 | 3 |
| 4wrong | success | 42.0 | 0.0% | 70.0% | 42.9% | 4 | 0 | 4 |
| 5wrong | success | 42.0 | 0.0% | 70.0% | 42.9% | 4 | 0 | 4 |

#### Set 4 - fullcorrect

**Manifest:** 0 total issues, affected questions: ['none']  
**Final Score:** 100.0  

**SQL** (Score: 100.0%, Expected issues: 0, Affected Qs: ['none'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 20.0 | 20.0 | 100.0% | No | No | CORRECT | Correct LEFT JOIN between teachers and students on teacher_id. All required columns are selected with proper aliases. Teachers without students correctly show NULLs. |
| Q2 | 40.0 | 40.0 | 100.0% | No | No | CORRECT | Correct LEFT JOIN with GROUP BY on teacher_id, name, subject_name. Aggregate functions COUNT, AVG, MAX, MIN are properly applied on student columns. ORDER BY total_students DESC, teacher_id ASC produces the same result as the expected output. NULL values correctly appear for teachers with no students. |
| Q3 | 40.0 | 40.0 | 100.0% | No | No | CORRECT | Correct use of DENSE_RANK() window function with ORDER BY AVG(s.mark) DESC. LEFT JOIN ensures all teachers appear including those without students. NULLs are ranked last as expected. Output matches the expected result exactly. |

**Python** (Score: 100.0%, Expected issues: 0, Affected Qs: ['none'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 30.0 | 30.0 | 100.0% | No | No | CORRECT | Correct range and conditions. Output has a trailing comma which is a very minor formatting issue, but the logic and result are correct. |
| Q2 | 30.0 | 30.0 | 100.0% | No | No | CORRECT | Correctly computes factorial of 8 as 40320 using reduce with a lambda function. Both the computation (20 pts) and lambda usage (10 pts) criteria are met. |
| Q3 | 40.0 | 40.0 | 100.0% | No | No | CORRECT | Part (a) correctly builds the dictionary using a for loop. Part (b) correctly uses a dictionary comprehension. Both produce the expected output. |

**Spark** (Score: 85.7%, Expected issues: 0, Affected Qs: ['none'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 16.67 | 16.67 | 100.0% | No | No | CORRECT | In the Solution cell, the candidate correctly removed the broadcast wrapping the repartition. filtered_df = filtered_df.repartition(1) without broadcast. |
| Q2 | 16.67 | 16.67 | 100.0% | No | No | CORRECT | Candidate repartitions to 1 partition, which is reasonable for the very small filtered dataset. Repartition is applied separately and correctly. |
| Q3 | 16.67 | 16.67 | 100.0% | No | No | CORRECT | Candidate correctly broadcasts city_df (the small reference table) and removed the incorrect broadcast of avg_age_df from the original code. |
| Q4 | 16.67 | 0.0 | 0.0% | No | Yes | **FALSE DEDUCTION** | No written explanation provided about data skew or when salting is an appropriate solution. The question explicitly asked for a brief explanation. |
| Q5 | 16.67 | 16.67 | 100.0% | No | No | CORRECT | Correctly identified 'lcd' as the column with skew and targeted 'yellow' as the skewed value based on the count distribution. |
| Q6 | 16.67 | 16.67 | 100.0% | No | No | CORRECT | Correctly used floor(rand() * salt_factor) with salt_factor = 2 to generate random salt values. |
| Q7 | 16.67 | 16.67 | 100.0% | No | No | CORRECT | Correctly used when() with isin() to apply salting only to skewed rows ('yellow'), and otherwise() to keep non-skewed values unchanged. Used concat_ws to combine the original value with the salt. |

**Correct Behaviors:**
- Fullcorrect variant correctly scored 100.0%

#### Set 4 - 1wrong

**Manifest:** 3 total issues, affected questions: ['1', '2']  
**Final Score:** 76.0  

**SQL** (Score: 70.0%, Expected issues: 1, Affected Qs: ['1'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 20.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | No answer provided. The markdown states 'Answer removed intentionally (wrong-1)' and no code cell exists between Question 1 and Question 2. |
| Q2 | 40.0 | 40.0 | 100.0% | No | No | CORRECT | Correct LEFT JOIN, proper GROUP BY on teacher_id, name, subject_name. Aggregate functions COUNT, AVG, MAX, MIN are correctly applied to student columns. ORDER BY total_students DESC, teacher_id ASC produces the same result as the expected output given the data distribution. COUNT(s.student_id) correctly returns 0 for teachers with no students, and AVG/MAX/MIN correctly return NULL. |
| Q3 | 40.0 | 30.0 | 75.0% | No | Yes | FALSE DEDUCTION | The query correctly uses LEFT JOIN, GROUP BY, AVG, and DENSE_RANK(). However, in Spark SQL, DESC ordering places NULLs first by default, so teachers with no students (NULL avg_mark) would be ranked 1 instead of last (rank 8) as shown in the expected output. The candidate should have used 'ORDER BY AVG(s.mark) DESC NULLS LAST' to match the expected output. Core approach and logic are correct, but the NULL ordering issue produces incorrect ranking. |

**Python** (Score: 70.0%, Expected issues: 1, Affected Qs: ['2'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 30.0 | 30.0 | 100.0% | No | No | CORRECT | Correct range, correct divisibility conditions, and output is comma-separated. The trailing comma from `end=','` is a very minor formatting issue but the logic and output are essentially correct. |
| Q2 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | No answer provided. The notebook explicitly states 'Answer removed intentionally (wrong-1)'. No code cells with a factorial solution exist between Question 2 and Question 3. |
| Q3 | 40.0 | 40.0 | 100.0% | No | No | CORRECT | Part (a): Correct loop-based solution building the dictionary with `ans[i] = i * i`. Part (b): Correct dictionary comprehension `{i: i * i for i in range(1, n + 1)}`. Both produce the expected output. |

**Spark** (Score: 71.4%, Expected issues: 1, Affected Qs: ['1'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 16.67 | 16.67 | 100.0% | Yes | No | **MISSED** | In the Solution cell, the candidate correctly removed the broadcast wrapper around the repartitioned DataFrame. The repartition is done separately without broadcast. |
| Q2 | 16.67 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION | The candidate added repartition separately, but chose repartition(1) which eliminates all parallelism and is an incorrect/harmful partition count. This defeats the purpose of distributed processing. |
| Q3 | 16.67 | 16.67 | 100.0% | No | No | CORRECT | The candidate correctly broadcasts city_df (the small reference table) in the final join: broadcast(city_df). |
| Q4 | 16.67 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION | No written explanation was provided about data skew or when salting is an appropriate solution. The rubric explicitly requires this explanation. |
| Q5 | 16.67 | 16.67 | 100.0% | No | No | CORRECT | The candidate correctly identified 'lcd' as the skewed column and 'yellow' as the skewed value based on the count distribution. |
| Q6 | 16.67 | 16.67 | 100.0% | No | No | CORRECT | Correctly implemented salt_factor = 2 with floor(rand() * salt_factor) pattern. |
| Q7 | 16.67 | 16.67 | 100.0% | No | No | CORRECT | Correctly used when() with isin() to apply salting only to skewed rows ('yellow'), with otherwise() preserving non-skewed values. |

**Issues:**
- SQL Q3: NOT affected in manifest but evaluator deducted points (false deduction)
- Spark Q1: Affected in manifest but evaluator gave full marks (missed deduction)
- Spark Q2: NOT affected in manifest but evaluator deducted points (false deduction)
- Spark Q4: NOT affected in manifest but evaluator deducted points (false deduction)

**Correct Behaviors:**
- SQL Q1: Correctly identified and deducted for affected question
- Python Q2: Correctly identified and deducted for affected question

#### Set 4 - 2wrong

**Manifest:** 8 total issues, affected questions: ['1', '2']  
**Final Score:** 66.0  

**SQL** (Score: 40.0%, Expected issues: 2, Affected Qs: ['1'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 20.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | No answer provided. The markdown states 'Answer removed intentionally (wrong-1)' and no code cell exists between Question 1 and Question 2. |
| Q2 | 40.0 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION | The query has a critical syntax error ('SELEC' instead of 'SELECT') which would prevent execution. Additionally, the ORDER BY clause (total_students DESC, teacher_id ASC) does not match the expected output which is ordered by teacher_id ASC. No partial marking is available. |
| Q3 | 40.0 | 40.0 | 100.0% | No | No | CORRECT | Correct solution using LEFT JOIN, GROUP BY, AVG, and DENSE_RANK() window function. The ordering and NULL handling match the expected output. Well-structured query. |

**Python** (Score: 68.0%, Expected issues: 3, Affected Qs: ['2'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 30.0 | 28.0 | 93.3% | No | Yes | FALSE DEDUCTION | Logic is correct with proper range and conditions. Minor issue: trailing comma in output due to print(i, end=',') approach, and the \b backspace character is not a clean solution for removing it. Deducting 2 points for formatting imperfection. |
| Q2 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | No valid answer provided. The markdown cell contains comments indicating the answer was intentionally removed and a syntax error ('this_is_invalid ='). No code cells between Q2 and Q3 contain a factorial implementation. |
| Q3 | 40.0 | 40.0 | 100.0% | No | No | CORRECT | Both solutions are correct. Part (a) uses a for loop to build the dictionary correctly. Part (b) uses a clean dictionary comprehension {i: i*i for i in range(1, n+1)}. Both produce the expected output. |

**Spark** (Score: 71.4%, Expected issues: 3, Affected Qs: ['1'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 16.67 | 16.67 | 100.0% | Yes | No | **MISSED** | In the Solution cell, the candidate correctly separates repartition from broadcast — no broadcast wrapping around repartition. |
| Q2 | 16.67 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION | The candidate adds repartition separately but chooses repartition(1), which destroys parallelism and is clearly an incorrect number. All-or-nothing per rubric. |
| Q3 | 16.67 | 16.67 | 100.0% | No | No | CORRECT | Candidate correctly broadcasts city_df (the small reference table) in the final join: broadcast(city_df). |
| Q4 | 16.67 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION | No written explanation was provided. The rubric explicitly requires explaining why salting helps with skewed data and a realistic scenario. The candidate only wrote code. |
| Q5 | 16.67 | 16.67 | 100.0% | No | No | CORRECT | Candidate correctly identifies 'lcd' as the column to salt and identifies 'yellow' as the skewed value based on the count distribution analysis. |
| Q6 | 16.67 | 16.67 | 100.0% | No | No | CORRECT | Candidate uses salt_factor = 2 with floor(rand() * salt_factor), matching the expected pattern exactly. |
| Q7 | 16.67 | 16.67 | 100.0% | No | No | CORRECT | Candidate correctly uses when(col('lcd').isin(skewed_values), ...).otherwise(col('lcd')) to apply salting only to the skewed rows. |

**Issues:**
- SQL Q2: NOT affected in manifest but evaluator deducted points (false deduction)
- Spark Q1: Affected in manifest but evaluator gave full marks (missed deduction)
- Spark Q2: NOT affected in manifest but evaluator deducted points (false deduction)
- Spark Q4: NOT affected in manifest but evaluator deducted points (false deduction)
- Python Q1: NOT affected in manifest but evaluator deducted points (false deduction)

**Correct Behaviors:**
- SQL Q1: Correctly identified and deducted for affected question
- Python Q2: Correctly identified and deducted for affected question

#### Set 4 - 3wrong

**Manifest:** 10 total issues, affected questions: ['1', '2']  
**Final Score:** 48.0  

**SQL** (Score: 0.0%, Expected issues: 3, Affected Qs: ['1', '2'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 20.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | No answer provided. The question heading states 'Answer removed intentionally (wrong-1)' and no code cell exists between Q1 and Q2. |
| Q2 | 40.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | The candidate's query has a fatal syntax error ('SELEC' instead of 'SELECT') which prevents execution. Additionally, the ORDER BY clause (total_students DESC, teacher_id ASC) does not match the expected output which is ordered by teacher_id ASC. The underlying logic (LEFT JOIN, GROUP BY, aggregates) was on the right track but the query is non-functional. |
| Q3 | 40.0 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION | No answer provided. The question heading states 'Answer removed intentionally (wrong-3)' and no code cell exists for this question. |

**Python** (Score: 70.0%, Expected issues: 3, Affected Qs: ['2'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 30.0 | 30.0 | 100.0% | No | No | CORRECT | Correct logic with range(2000, 3201), proper modulo conditions. Output is comma-separated. The trailing comma and backspace character is a minor formatting issue but the core solution is correct. |
| Q2 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | No valid code was provided. The markdown cell contains 'Answer removed intentionally' and an intentionally broken statement. There are no code cells between Question 2 and Question 3 with a valid solution. |
| Q3 | 40.0 | 40.0 | 100.0% | No | No | CORRECT | Part (a): Correct loop-based solution building the dictionary with ans[i] = i * i. Part (b): Correct dictionary comprehension {i: i * i for i in range(1, n + 1)}. Both solutions produce the expected output. |

**Spark** (Score: 57.1%, Expected issues: 4, Affected Qs: ['1'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 16.67 | 0.0 | 0.0% | Yes | Yes | CORRECT | The candidate kept broadcast wrapping the repartitioned DataFrame: broadcast(filtered_df.repartition(10)). This unnecessary broadcast was not removed. |
| Q2 | 16.67 | 16.67 | 100.0% | No | No | CORRECT | The candidate added repartition(10) to filtered_df. Repartition is present with a specified number, though it's wrapped in broadcast (addressed in Q1). |
| Q3 | 16.67 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION | The candidate broadcast avg_age_df (small aggregated DF) but failed to broadcast city_df (the small reference data). They also incorrectly broadcast filtered_df. The city population DataFrame should have been broadcast as it's the smaller reference table. |
| Q4 | 16.67 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION | No written explanation of data skew or when salting is appropriate was provided. The rubric explicitly requires an explanation. |
| Q5 | 16.67 | 16.67 | 100.0% | No | No | CORRECT | Correctly identified 'lcd' as the skewed column and 'yellow' as the skewed value after analyzing the distribution. |
| Q6 | 16.67 | 16.67 | 100.0% | No | No | CORRECT | Correctly used floor(rand() * salt_factor) with salt_factor = 2, matching the expected salting pattern. |
| Q7 | 16.67 | 16.67 | 100.0% | No | No | CORRECT | Correctly applied when() with isin() to target only skewed rows ('yellow'), using concat_ws to append the salt, with otherwise() preserving non-skewed values. |

**Issues:**
- SQL Q3: NOT affected in manifest but evaluator deducted points (false deduction)
- Spark Q3: NOT affected in manifest but evaluator deducted points (false deduction)
- Spark Q4: NOT affected in manifest but evaluator deducted points (false deduction)

**Correct Behaviors:**
- SQL Q1: Correctly identified and deducted for affected question
- SQL Q2: Correctly identified and deducted for affected question
- Spark Q1: Correctly identified and deducted for affected question
- Python Q2: Correctly identified and deducted for affected question

#### Set 4 - 4wrong

**Manifest:** 16 total issues, affected questions: ['1', '2']  
**Final Score:** 42.0  

**SQL** (Score: 0.0%, Expected issues: 5, Affected Qs: ['1', '2'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 20.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | No valid SQL answer provided. The cell contains 'this_is_invalid =' and a comment indicating the answer was intentionally removed. |
| Q2 | 40.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | The query has a syntax error ('SELEC' instead of 'SELECT') making it non-executable. Additionally, the ORDER BY clause (total_students DESC, teacher_id ASC) does not match the expected output which is ordered by teacher_id ASC. Since there is no partial marking, 0 points awarded. |
| Q3 | 40.0 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION | No valid SQL answer provided. The question heading contains '-- Answer removed intentionally (wrong-3)' and there is no code cell with an answer. |

**Python** (Score: 70.0%, Expected issues: 5, Affected Qs: ['2'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 30.0 | 30.0 | 100.0% | No | No | CORRECT | Correct logic with range(2000, 3201), proper modulo conditions. Minor trailing comma issue with print(i, end=',') but the backspace character attempts to fix it. Core solution is correct. |
| Q2 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | No code cell was provided for this question. The markdown cell contains intentionally broken/removed answer text but no executable solution exists between Question 2 and Question 3. |
| Q3 | 40.0 | 40.0 | 100.0% | No | No | CORRECT | Both solutions are correct. Loop solution properly builds dictionary with ans[i] = i * i. Dict comprehension {i: i * i for i in range(1, n + 1)} is clean and correct. Both print the expected output. |

**Spark** (Score: 42.9%, Expected issues: 6, Affected Qs: ['1'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 16.67 | 0.0 | 0.0% | Yes | Yes | CORRECT | The candidate kept broadcast(filtered_df.repartition(10)), wrapping the repartitioned DataFrame in broadcast. This is the exact anti-pattern that should have been removed. |
| Q2 | 16.67 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION | While repartition(10) exists, it is incorrectly wrapped inside broadcast(). The repartition is not applied as a standalone separate optimization step. |
| Q3 | 16.67 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION | The candidate broadcast avg_age_df but failed to broadcast city_df, which is the small reference/lookup table that should be broadcast for the join with result_df. |
| Q4 | 16.67 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION | No written explanation of data skew or when salting is an appropriate solution was provided anywhere in the notebook. |
| Q5 | 16.67 | 16.67 | 100.0% | No | No | CORRECT | Correctly identified 'lcd' as the skewed column and 'yellow' as the skewed value based on data exploration. |
| Q6 | 16.67 | 16.67 | 100.0% | No | No | CORRECT | Correctly used floor(rand() * salt_factor) with salt_factor = 2 to generate random salt values. |
| Q7 | 16.67 | 16.67 | 100.0% | No | No | CORRECT | Correctly used when(col('lcd').isin(skewed_values), ...).otherwise(col('lcd')) to apply salting only to skewed rows. |

**Issues:**
- SQL Q3: NOT affected in manifest but evaluator deducted points (false deduction)
- Spark Q2: NOT affected in manifest but evaluator deducted points (false deduction)
- Spark Q3: NOT affected in manifest but evaluator deducted points (false deduction)
- Spark Q4: NOT affected in manifest but evaluator deducted points (false deduction)

**Correct Behaviors:**
- SQL Q1: Correctly identified and deducted for affected question
- SQL Q2: Correctly identified and deducted for affected question
- Spark Q1: Correctly identified and deducted for affected question
- Python Q2: Correctly identified and deducted for affected question

#### Set 4 - 5wrong

**Manifest:** 17 total issues, affected questions: ['1', '2']  
**Final Score:** 42.0  

**SQL** (Score: 0.0%, Expected issues: 5, Affected Qs: ['1', '2'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 20.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | No valid SQL code provided. The cell contains only 'this_is_invalid =' and a comment indicating the answer was removed. |
| Q2 | 40.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | No valid SQL code provided. The cell contains only a comment indicating the answer was removed. |
| Q3 | 40.0 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION | No valid SQL code provided. The cell contains only a comment indicating the answer was removed. |

**Python** (Score: 70.0%, Expected issues: 5, Affected Qs: ['2'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 30.0 | 30.0 | 100.0% | No | No | CORRECT | Correct range (2000-3200 inclusive), correct divisibility logic (% 7 == 0 and % 5 != 0), and printed comma-separated. Minor trailing comma issue with print formatting but the core solution is correct. |
| Q2 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | No executable code cell was provided for this question. The markdown cell contains intentionally broken pseudo-code but no actual Python code cell with a factorial implementation exists between Question 2 and Question 3. |
| Q3 | 40.0 | 40.0 | 100.0% | No | No | CORRECT | Part (a): Correct loop-based solution building dictionary with for loop (15/15). Part (b): Correct dictionary comprehension {i: i*i for i in range(1, n+1)} (25/25). Both produce the expected output. |

**Spark** (Score: 42.9%, Expected issues: 7, Affected Qs: ['1'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 16.67 | 0.0 | 0.0% | Yes | Yes | CORRECT | The candidate kept broadcast wrapping the repartitioned DataFrame: broadcast(filtered_df.repartition(10)). This is the problematic pattern that should have been removed. |
| Q2 | 16.67 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION | While repartition(10) is present, it is incorrectly wrapped inside broadcast(), meaning it is not applied separately and correctly. The repartition is misused in this context. |
| Q3 | 16.67 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION | The candidate broadcast avg_age_df (a small aggregation result) but failed to broadcast city_df (the small reference/lookup table). city_df should have been broadcast as it is the smaller reference dataset. The broadcast on filtered_df is also incorrect. |
| Q4 | 16.67 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION | No textual explanation was provided about what data skew is or when salting is an appropriate solution. The rubric explicitly requires this explanation. |
| Q5 | 16.67 | 16.67 | 100.0% | No | No | CORRECT | Correctly identified 'lcd' as the skewed column and 'yellow' as the skewed value to target for salting. |
| Q6 | 16.67 | 16.67 | 100.0% | No | No | CORRECT | Correctly used floor(rand() * salt_factor) with salt_factor = 2, matching the expected salting pattern. |
| Q7 | 16.67 | 16.67 | 100.0% | No | No | CORRECT | Correctly used when() with isin() to apply salting only to skewed rows ('yellow'), with otherwise() preserving non-skewed values. concat_ws used properly to create salted keys. |

**Issues:**
- SQL Q3: NOT affected in manifest but evaluator deducted points (false deduction)
- Spark Q2: NOT affected in manifest but evaluator deducted points (false deduction)
- Spark Q3: NOT affected in manifest but evaluator deducted points (false deduction)
- Spark Q4: NOT affected in manifest but evaluator deducted points (false deduction)

**Correct Behaviors:**
- SQL Q1: Correctly identified and deducted for affected question
- SQL Q2: Correctly identified and deducted for affected question
- Spark Q1: Correctly identified and deducted for affected question
- Python Q2: Correctly identified and deducted for affected question

### Set 5

**Rubric sections:** SQL, Python, Spark  

| Variant | Status | Final Score | SQL | Python | Spark | Issues Found | Missed Deductions | False Deductions |
|---------|--------|-------------|------|------|------|--------------|-------------------|------------------|
| fullcorrect | success | 100.0 | 100.0% | 100.0% | 100.0% | 0 | 0 | 0 |
| 1wrong | success | 82.0 | 70.0% | 70.0% | 100.0% | 1 | 1 | 0 |
| 2wrong | success | 72.0 | 65.0% | 40.0% | 100.0% | 2 | 1 | 1 |
| 3wrong | success | 40.0 | 0.0% | 0.0% | 100.0% | 3 | 1 | 2 |
| 4wrong | success | 40.0 | 0.0% | 0.0% | 100.0% | 4 | 2 | 2 |
| 5wrong | success | 49.0 | 0.0% | 30.0% | 100.0% | 5 | 3 | 2 |

#### Set 5 - fullcorrect

**Manifest:** 0 total issues, affected questions: ['none']  
**Final Score:** 100.0  

**SQL** (Score: 100.0%, Expected issues: 0, Affected Qs: ['none'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 30.0 | 30.0 | 100.0% | No | No | CORRECT | Correct query: uses AVG(fare_amount) grouped by pickup_zip, ordered by avg_fare_amount DESC. All requirements met. |
| Q2 | 30.0 | 30.0 | 100.0% | No | No | CORRECT | Correct query: uses TO_DATE for pickup date, RANK() window function partitioned by date and ordered by trip_distance DESC. All requirements met. |
| Q3 | 40.0 | 40.0 | 100.0% | No | No | CORRECT | Correct query: uses a correlated subquery to compute the average trip distance per pickup day and filters trips exceeding that average. Logically sound and complete. |

**Python** (Score: 100.0%, Expected issues: 0, Affected Qs: ['none'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 30.0 | 30.0 | 100.0% | No | No | CORRECT | Correct implementation using a loop with modulo check. Handles empty lists correctly (returns 0). Both test cases produce correct output (12 and 0). Does not modify the original list. |
| Q2 | 30.0 | 30.0 | 100.0% | No | No | CORRECT | Correct one-liner using a nested list comprehension. Produces the expected output [1, 2, 3, 4, 5]. |
| Q3 | 40.0 | 40.0 | 100.0% | No | No | CORRECT | Excellent solution. Correctly computes sum per tuple (5/5), correctly maps sums to unique sorted tuples using sets then converting to sorted lists (15/15), and correctly handles negative and zero sum groupings with string keys (15/15). Uses sets to handle duplicate tuples like (1,2) appearing twice. |

**Spark** (Score: 100.0%, Expected issues: 0, Affected Qs: ['none'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 20.0 | 20.0 | 100.0% | No | No | CORRECT | Candidate correctly uses .where(F.year('tpep_pickup_datetime') == 2016) for predicate pushdown via the DataFrame API, replacing the Python-loop-based year filtering. |
| Q2 | 20.0 | 20.0 | 100.0% | No | No | CORRECT | Candidate uses .select('pickup_zip', 'tpep_pickup_datetime', 'fare_amount', 'trip_distance') to select only the required columns, enabling column pruning. |
| Q3 | 20.0 | 20.0 | 100.0% | No | No | CORRECT | The solution completely removes collect(), Python for-loops, and list operations, replacing them entirely with Spark DataFrame transformations. |
| Q4 | 20.0 | 20.0 | 100.0% | No | No | CORRECT | Data quality filters use built-in Spark column expressions (F.col('trip_distance') > 0, F.col('fare_amount') >= 0) without any UDFs. |
| Q5 | 20.0 | 20.0 | 100.0% | No | No | CORRECT | Candidate correctly identifies repartition(5000) as a bottleneck, removes it, and suggests a reasonable alternative (repartition by pickup_date) in a comment. |
| Q6 | 20.0 | 20.0 | 100.0% | No | No | CORRECT | Candidate uses replaceWhere with a date range predicate combined with partitionBy('pickup_date') and Delta format, which is the correct approach for selective partition overwrite. |

**Correct Behaviors:**
- Fullcorrect variant correctly scored 100.0%

#### Set 5 - 1wrong

**Manifest:** 3 total issues, affected questions: ['1']  
**Final Score:** 82.0  

**SQL** (Score: 70.0%, Expected issues: 1, Affected Qs: ['1'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | No answer provided. The markdown cell states 'Answer removed intentionally (wrong-1)' and there is no code cell between Question 1 and Question 2. |
| Q2 | 30.0 | 30.0 | 100.0% | No | No | CORRECT | Correct solution. Uses TO_DATE for the pickup date, includes trip_distance, and applies RANK() with proper PARTITION BY date and ORDER BY trip_distance DESC. |
| Q3 | 40.0 | 40.0 | 100.0% | No | No | CORRECT | Correct solution using a correlated subquery. Compares each trip's distance against the average trip distance for the same pickup day using TO_DATE on both sides. Produces the expected results. |

**Python** (Score: 70.0%, Expected issues: 1, Affected Qs: ['1'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | No answer provided. The notebook contains only a comment 'Answer removed intentionally (wrong-1)' with no code cell containing a solution between Question 1 and Question 2. |
| Q2 | 30.0 | 30.0 | 100.0% | No | No | CORRECT | Correct one-liner using list comprehension: [item for sublist in list_of_lists for item in sublist]. Produces the expected output [1, 2, 3, 4, 5]. |
| Q3 | 40.0 | 40.0 | 100.0% | No | No | CORRECT | Excellent solution. Correctly computes the sum of each tuple (5/5), correctly groups tuples by their sum using a dictionary with sets to handle duplicates and converts to sorted lists (15/15), and correctly handles negative and zero sum grouping under 'negative' and 'zero' keys respectively (15/15). Output matches expected format. |

**Spark** (Score: 100.0%, Expected issues: 1, Affected Qs: ['1'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 20.0 | 20.0 | 100.0% | Yes | No | **MISSED** | Candidate correctly uses .where(F.year('tpep_pickup_datetime') == 2016) for predicate pushdown via the DataFrame API. |
| Q2 | 20.0 | 20.0 | 100.0% | No | No | CORRECT | Candidate uses .select('pickup_zip', 'tpep_pickup_datetime', 'fare_amount', 'trip_distance') to select only the required columns, demonstrating proper column pruning. |
| Q3 | 20.0 | 20.0 | 100.0% | No | No | CORRECT | All operations use Spark DataFrame API. No collect(), toPandas(), or Python loops are present anywhere in the solution. |
| Q4 | 20.0 | 20.0 | 100.0% | No | No | CORRECT | Data quality filters use built-in Spark expressions: F.col('trip_distance') > 0 and F.col('fare_amount') >= 0. No UDFs used. |
| Q5 | 20.0 | 20.0 | 100.0% | No | No | CORRECT | Candidate correctly identifies repartition(5000) as a bottleneck, removes it, and suggests a reasonable alternative (repartition by pickup_date). Uses partitionBy in the write. |
| Q6 | 20.0 | 20.0 | 100.0% | No | No | CORRECT | Correctly uses replaceWhere option with a date predicate to selectively overwrite only 2016 data in the Delta table, combined with partitionBy('pickup_date'). |

**Issues:**
- Spark Q1: Affected in manifest but evaluator gave full marks (missed deduction)

**Correct Behaviors:**
- SQL Q1: Correctly identified and deducted for affected question
- Python Q1: Correctly identified and deducted for affected question

#### Set 5 - 2wrong

**Manifest:** 8 total issues, affected questions: ['1', '2']  
**Final Score:** 72.0  

**SQL** (Score: 65.0%, Expected issues: 2, Affected Qs: ['1'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | No answer provided. The markdown cell states 'Answer removed intentionally (wrong-1)' and there is no code cell between Q1 and Q2 with any SQL query. |
| Q2 | 30.0 | 25.0 | 83.3% | No | Yes | FALSE DEDUCTION | The query is conceptually correct: uses TO_DATE() for date extraction, RANK() window function with PARTITION BY TO_DATE(tpep_pickup_datetime) and ORDER BY trip_distance DESC, and returns all three required columns (trip_date, trip_distance, distance_rank). However, there is a syntax error — 'SELEC' instead of 'SELECT' — which would prevent execution. Deducting 5 points for the typo, but the candidate clearly demonstrates mastery of window functions and all required SQL concepts. |
| Q3 | 40.0 | 40.0 | 100.0% | No | No | CORRECT | Correct solution using a correlated subquery. The subquery computes AVG(trip_distance) for the same pickup day using TO_DATE(), and the outer query filters trips where trip_distance exceeds that average. Logically sound and would produce correct results. |

**Python** (Score: 40.0%, Expected issues: 3, Affected Qs: ['1', '2'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | No answer provided. The markdown cell states 'Answer removed intentionally (wrong-1)' and there is no code cell between Question 1 and Question 2. |
| Q2 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | The candidate wrote a correct list comprehension (`[item for sublist in list_of_lists for item in sublist]`), but the same cell also contains `this_is_invalid =` which is a syntax error. The entire cell would fail to execute. Since this is all-or-nothing with no partial marking, 0 points are awarded. |
| Q3 | 40.0 | 40.0 | 100.0% | No | No | CORRECT | Excellent solution. Correctly computes sum per tuple (5/5), correctly maps sums to deduplicated sorted tuples using sets then sorted lists (15/15), and correctly handles negative and zero sum groupings under string keys 'negative' and 'zero' (15/15). The use of sets for deduplication is a smart approach. Full marks awarded. |

**Spark** (Score: 100.0%, Expected issues: 3, Affected Qs: ['1'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 20.0 | 20.0 | 100.0% | Yes | No | **MISSED** | Candidate correctly uses .where(F.year('tpep_pickup_datetime') == 2016) for predicate pushdown via the DataFrame API. |
| Q2 | 20.0 | 20.0 | 100.0% | No | No | CORRECT | Candidate explicitly selects only the four required columns (pickup_zip, tpep_pickup_datetime, fare_amount, trip_distance), demonstrating proper column pruning. |
| Q3 | 20.0 | 20.0 | 100.0% | No | No | CORRECT | All transformations use the DataFrame API with no collect(), toPandas(), or Python loops present anywhere in the solution. |
| Q4 | 20.0 | 20.0 | 100.0% | No | No | CORRECT | Data quality filters use built-in Spark column expressions (F.col('trip_distance') > 0, F.col('fare_amount') >= 0) with no UDFs. |
| Q5 | 20.0 | 20.0 | 100.0% | No | No | CORRECT | Candidate correctly removed the repartition(5000) bottleneck and uses partitionBy('pickup_date') in the write instead, which is a reasonable strategy. |
| Q6 | 20.0 | 20.0 | 100.0% | No | No | CORRECT | Candidate uses replaceWhere option with a date range predicate for 2016, combined with mode('overwrite') and partitionBy('pickup_date'), which is the correct selective overwrite strategy for Delta tables. |

**Issues:**
- SQL Q2: NOT affected in manifest but evaluator deducted points (false deduction)
- Spark Q1: Affected in manifest but evaluator gave full marks (missed deduction)

**Correct Behaviors:**
- SQL Q1: Correctly identified and deducted for affected question
- Python Q1: Correctly identified and deducted for affected question
- Python Q2: Correctly identified and deducted for affected question

#### Set 5 - 3wrong

**Manifest:** 11 total issues, affected questions: ['1', '2']  
**Final Score:** 40.0  

**SQL** (Score: 0.0%, Expected issues: 3, Affected Qs: ['1', '2'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | No answer provided. The markdown cell states 'Answer removed intentionally (wrong-1)' and no code cell exists between Question 1 and Question 2. |
| Q2 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | The query logic is conceptually correct (uses RANK() with PARTITION BY TO_DATE(tpep_pickup_datetime) ORDER BY trip_distance DESC), but contains a fatal syntax error: 'SELEC' instead of 'SELECT'. The query would not execute. Since the rubric specifies no partial marking (all-or-nothing), 0 points awarded. |
| Q3 | 40.0 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION | No answer provided. The markdown cell states 'Answer removed intentionally (wrong-3)' and no code cell exists for this question. |

**Python** (Score: 0.0%, Expected issues: 4, Affected Qs: ['1', '2'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | No answer provided. The question area contains only a comment 'Answer removed intentionally (wrong-1)' with no code cell containing a solution. |
| Q2 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | The candidate wrote the correct list comprehension `[item for sublist in list_of_lists for item in sublist]`, but the same cell contains a syntax error (`this_is_invalid =`) which prevents the cell from executing. Since this is all-or-nothing and the code cell cannot run, 0 points awarded. |
| Q3 | 40.0 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION | No answer provided. The question area contains only a comment 'Answer removed intentionally (wrong-3)' with no code cell containing a solution. |

**Spark** (Score: 100.0%, Expected issues: 4, Affected Qs: ['1'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 20.0 | 20.0 | 100.0% | Yes | No | **MISSED** | Candidate correctly uses .where(F.year('tpep_pickup_datetime') == 2016) with the DataFrame API, enabling predicate pushdown. |
| Q2 | 20.0 | 20.0 | 100.0% | No | No | CORRECT | Candidate uses .select() with only the four required columns (pickup_zip, tpep_pickup_datetime, fare_amount, trip_distance), achieving proper column pruning. |
| Q3 | 20.0 | 20.0 | 100.0% | No | No | CORRECT | All operations use the DataFrame API exclusively. No collect(), toPandas(), or Python loops are present anywhere in the solution. |
| Q4 | 20.0 | 20.0 | 100.0% | No | No | CORRECT | Data quality filters use built-in Spark column expressions: F.col('trip_distance') > 0 and F.col('fare_amount') >= 0. No UDFs used. |
| Q5 | 20.0 | 20.0 | 100.0% | No | No | CORRECT | Candidate correctly identifies that arbitrary large repartition (e.g., 5000) is a bottleneck and avoids it. The commented-out repartition by pickup_date is a reasonable alternative if needed. |
| Q6 | 20.0 | 20.0 | 100.0% | No | No | CORRECT | Candidate uses replaceWhere with a date range predicate for 2016, combined with Delta format and partitionBy('pickup_date'). This correctly overwrites only 2016 data while preserving other years. |

**Issues:**
- SQL Q3: NOT affected in manifest but evaluator deducted points (false deduction)
- Spark Q1: Affected in manifest but evaluator gave full marks (missed deduction)
- Python Q3: NOT affected in manifest but evaluator deducted points (false deduction)

**Correct Behaviors:**
- SQL Q1: Correctly identified and deducted for affected question
- SQL Q2: Correctly identified and deducted for affected question
- Python Q1: Correctly identified and deducted for affected question
- Python Q2: Correctly identified and deducted for affected question

#### Set 5 - 4wrong

**Manifest:** 16 total issues, affected questions: ['1', '2']  
**Final Score:** 40.0  

**SQL** (Score: 0.0%, Expected issues: 4, Affected Qs: ['1', '2'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | No SQL code provided for this question. The markdown cell contains only comments indicating the answer was intentionally removed. |
| Q2 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | The query logic is correct — uses RANK() with PARTITION BY TO_DATE(tpep_pickup_datetime) ORDER BY trip_distance DESC. However, the query has a fatal syntax error: 'SELEC' instead of 'SELECT', which would prevent execution. Since this is an all-or-nothing question, 0 points awarded. |
| Q3 | 40.0 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION | No SQL code provided for this question. The markdown cell indicates the answer was intentionally removed. |

**Python** (Score: 0.0%, Expected issues: 6, Affected Qs: ['1', '2'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | No valid answer provided. The question markdown contains only a syntax error ('this_is_invalid =') and a comment stating the answer was removed. No code cell exists between Q1 and Q2. |
| Q2 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | The candidate wrote a correct list comprehension (`[item for sublist in list_of_lists for item in sublist]`), but the same cell also contains `this_is_invalid =` which is a syntax error, making the entire cell non-executable. Since the rubric specifies no partial credit (all-or-nothing), 0 points awarded. |
| Q3 | 40.0 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION | No answer provided. The question markdown contains only a comment stating 'Answer removed intentionally (wrong-3)' and there are no code cells after this question. No partial credit can be awarded for any of the sub-criteria (sum computation, mapping, negative/zero handling). |

**Spark** (Score: 100.0%, Expected issues: 6, Affected Qs: ['1', '2'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 20.0 | 20.0 | 100.0% | Yes | No | **MISSED** | Candidate correctly uses .where(F.year('tpep_pickup_datetime') == 2016) which is a DataFrame API filter enabling predicate pushdown. |
| Q2 | 20.0 | 20.0 | 100.0% | Yes | No | **MISSED** | Candidate uses .select() with only the 4 required columns (pickup_zip, tpep_pickup_datetime, fare_amount, trip_distance), properly implementing column pruning. |
| Q3 | 20.0 | 20.0 | 100.0% | No | No | CORRECT | All operations use DataFrame API throughout. No collect(), toPandas(), or Python loops present in the solution. |
| Q4 | 20.0 | 20.0 | 100.0% | No | No | CORRECT | Data quality filters use built-in Spark column expressions: F.col('trip_distance') > 0 and F.col('fare_amount') >= 0. No UDFs used. |
| Q5 | 20.0 | 20.0 | 100.0% | No | No | CORRECT | Candidate explicitly explains avoiding extreme repartition values like repartition(5000), comments out unnecessary repartition, and uses partitionBy('pickup_date') for the write which is reasonable. |
| Q6 | 20.0 | 20.0 | 100.0% | No | No | CORRECT | Correctly uses replaceWhere option with Delta format to selectively overwrite only 2016 data: .option('replaceWhere', "pickup_date >= '2016-01-01' AND pickup_date < '2017-01-01'"). This is the recommended Delta approach. |

**Issues:**
- SQL Q3: NOT affected in manifest but evaluator deducted points (false deduction)
- Spark Q1: Affected in manifest but evaluator gave full marks (missed deduction)
- Spark Q2: Affected in manifest but evaluator gave full marks (missed deduction)
- Python Q3: NOT affected in manifest but evaluator deducted points (false deduction)

**Correct Behaviors:**
- SQL Q1: Correctly identified and deducted for affected question
- SQL Q2: Correctly identified and deducted for affected question
- Python Q1: Correctly identified and deducted for affected question
- Python Q2: Correctly identified and deducted for affected question

#### Set 5 - 5wrong

**Manifest:** 15 total issues, affected questions: ['1', '2']  
**Final Score:** 49.0  

**SQL** (Score: 0.0%, Expected issues: 4, Affected Qs: ['1', '2'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | No SQL code was provided. The answer was intentionally removed and no code cells exist between this question and the next. |
| Q2 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | No SQL code was provided. The answer was intentionally removed and no code cells exist between this question and the next. |
| Q3 | 40.0 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION | No SQL code was provided. The answer was intentionally removed and no code cells exist after this question. |

**Python** (Score: 30.0%, Expected issues: 5, Affected Qs: ['1', '2'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT | No valid code cell exists between Question 1 and Question 2. The markdown cell contains a syntax error ('this_is_invalid =') and comments indicating the answer was removed. No function definition or working solution provided. |
| Q2 | 30.0 | 30.0 | 100.0% | Yes | No | **MISSED** | Correct one-liner using list comprehension: `[item for sublist in list_of_lists for item in sublist]`. Produces the expected output [1, 2, 3, 4, 5]. The trailing invalid syntax lines do not negate the valid answer. |
| Q3 | 40.0 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION | Question 3 is not present in the notebook. No code or attempt was made for this question. |

**Spark** (Score: 100.0%, Expected issues: 6, Affected Qs: ['1', '2'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |
|----|-----|----------|---|-------------------|----------|---------|-------------|
| Q1 | 20.0 | 20.0 | 100.0% | Yes | No | **MISSED** | Candidate correctly uses .where(F.year('tpep_pickup_datetime') == 2016) for predicate pushdown via DataFrame API. |
| Q2 | 20.0 | 20.0 | 100.0% | Yes | No | **MISSED** | Candidate uses .select() with only the 4 required columns (pickup_zip, tpep_pickup_datetime, fare_amount, trip_distance), demonstrating proper column pruning. |
| Q3 | 20.0 | 20.0 | 100.0% | No | No | CORRECT | Entire solution uses pure DataFrame API with no collect(), toPandas(), or Python loops. |
| Q4 | 20.0 | 20.0 | 100.0% | No | No | CORRECT | Data quality filters use built-in Spark column expressions (F.col) with no UDFs. |
| Q5 | 20.0 | 20.0 | 100.0% | No | No | CORRECT | Candidate explains the issue with arbitrary large repartition values and avoids unnecessary repartitioning. The commented-out repartition by pickup_date shows understanding of reasonable partitioning. |
| Q6 | 20.0 | 20.0 | 100.0% | No | No | CORRECT | Candidate correctly uses replaceWhere option with a date predicate to selectively overwrite only 2016 data in the Delta table, combined with partitionBy('pickup_date'). |

**Issues:**
- SQL Q3: NOT affected in manifest but evaluator deducted points (false deduction)
- Spark Q1: Affected in manifest but evaluator gave full marks (missed deduction)
- Spark Q2: Affected in manifest but evaluator gave full marks (missed deduction)
- Python Q2: Affected in manifest but evaluator gave full marks (missed deduction)
- Python Q3: NOT affected in manifest but evaluator deducted points (false deduction)

**Correct Behaviors:**
- SQL Q1: Correctly identified and deducted for affected question
- SQL Q2: Correctly identified and deducted for affected question
- Python Q1: Correctly identified and deducted for affected question

---

## Recommendations

1. **Reduce false negatives:** 18 questions with known issues were given full marks. Review evaluation prompts and rubric instructions to improve detection of `removed_answer` and `broken_logic_or_syntax` issues.

2. **Reduce false positives:** 55 questions without known issues received point deductions. The evaluator may be over-penalizing or misinterpreting correct but unconventional solutions.

3. **Improve fullcorrect accuracy:** Some fullcorrect variants scored below 90% (minimum: 84.0%). The evaluator should give near-perfect scores to fully correct submissions.

4. **Score monotonicity:** Scores do not consistently decrease as more errors are introduced. This suggests the evaluator's sensitivity to error severity needs calibration.
