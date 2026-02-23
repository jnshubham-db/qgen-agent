# Evaluation Agent Test Report

**Generated:** 2026-02-22 14:51:59  
**Results Directory:** `/Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agent-evaluation/eval_results/run_20260222_141232`  

## Executive Summary

| Metric | Value |
|--------|-------|
| Total Evaluations | 30 |
| Successful | 29 |
| Failed | 1 |
| Issue Detection Accuracy | 84.8% (84/99) |
| False Deduction Rate | 35.3% (54/153) |
| Total Quality Issues | 72 |
| Total Correct Behaviors | 87 |

### Fullcorrect Variant Scoring

Fullcorrect submissions should score ~100%. Avg: **92.0%**, Min: **76.0%**, Max: **100.0%**

### Score Monotonicity (should decrease with more errors)

| Set | fullcorrect | 1wrong | 2wrong | 3wrong | 4wrong | 5wrong | Monotonic? |
|-----|-------------|--------|--------|--------|--------|--------|------------|
| Set 1 | 76.0 | 75.0 | 67.0 | 52.0 | 51.0 | 49.0 | Yes |
| Set 2 | 100.0 | N/A | 73.0 | 73.0 | 67.0 | 67.0 | Yes |
| Set 3 | 84.0 | 56.0 | 53.0 | 29.0 | 33.0 | 12.0 | **NO** |
| Set 4 | 100.0 | 79.0 | 67.0 | 42.0 | 42.0 | 42.0 | Yes |
| Set 5 | 100.0 | 82.0 | 64.0 | 40.0 | 40.0 | 49.0 | **NO** |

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
- **set2_2wrong**: Python Q1: Correctly identified and deducted for affected question
- **set2_3wrong**: Python Q1: Correctly identified and deducted for affected question
- **set2_4wrong**: Python Q1: Correctly identified and deducted for affected question
- **set2_5wrong**: Python Q1: Correctly identified and deducted for affected question
- **set3_1wrong**: Python Q1: Correctly identified and deducted for affected question
- ... and 9 more

### Python Q2
- **set1_2wrong**: Python Q2: Correctly identified and deducted for affected question
- **set1_3wrong**: Python Q2: Correctly identified and deducted for affected question
- **set1_4wrong**: Python Q2: Correctly identified and deducted for affected question
- **set1_5wrong**: Python Q2: Correctly identified and deducted for affected question
- **set3_5wrong**: Python Q2: Correctly identified and deducted for affected question
- **set4_1wrong**: Python Q2: Correctly identified and deducted for affected question
- **set4_2wrong**: Python Q2: Correctly identified and deducted for affected question
- **set4_3wrong**: Python Q2: Correctly identified and deducted for affected question
- **set4_4wrong**: Python Q2: Correctly identified and deducted for affected question
- **set4_5wrong**: Python Q2: Correctly identified and deducted for affected question
- ... and 3 more

### Python Q3
- **set1_3wrong**: Python Q3: Correctly identified and deducted for affected question
- **set1_4wrong**: Python Q3: Correctly identified and deducted for affected question

### SQL Q1
- **set1_1wrong**: SQL Q1: Correctly identified and deducted for affected question
- **set1_2wrong**: SQL Q1: Correctly identified and deducted for affected question
- **set1_3wrong**: SQL Q1: Correctly identified and deducted for affected question
- **set1_4wrong**: SQL Q1: Correctly identified and deducted for affected question
- **set1_5wrong**: SQL Q1: Correctly identified and deducted for affected question
- **set2_2wrong**: SQL Q1: Correctly identified and deducted for affected question
- **set2_3wrong**: SQL Q1: Correctly identified and deducted for affected question
- **set2_4wrong**: SQL Q1: Correctly identified and deducted for affected question
- **set2_5wrong**: SQL Q1: Correctly identified and deducted for affected question
- **set3_1wrong**: SQL Q1: Correctly identified and deducted for affected question
- ... and 14 more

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

### Evaluation Failures
- **set2_1wrong**: Evaluation did not succeed: ╭───────────────────────────────────────╮
│ Evaluation Agent                      │
│ AI-powered interview notebook grading │
╰───────────────────────────────────────╯
[14:20:58] INFO     Starting evaluation...                                      
                            Evaluation Configuration                            
┌─────────────┬────────────────────────────────────────────────────────────────┐
│ Candidate   │ test_set2_1wrong                                               │
│ DBC File    │ /Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agen… │
│ Rubric      │ /Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agen… │
│ Destination │ /Workspace/app/QgenAgent/eval/test_results                     │
│ Max Retries │ 3                                                              │
└─────────────┴────────────────────────────────────────────────────────────────┘

           INFO     DSPy LLM: databricks/databricks-claude-opus-4-6             
           INFO     ▶ Uploading DBC archive                                     
[14:21:00] INFO     Uploaded DBC to:                                            
                    /Workspace/app/QgenAgent/eval/test_results/test_set2_1wrong 
           INFO     ✓ DBC uploaded                                              
           INFO     ▶ Mapping notebooks to sections                             
[14:21:01] INFO     Found 3 objects in                                          
                    /Workspace/app/QgenAgent/eval/test_results/test_set2_1wrong 
           INFO       Mapped: 01 SQL → SQL                                      
           INFO       Mapped: 03 PySpark → Spark                                
           INFO       Mapped: 02 Python → Python                                
           INFO     Active sections: ['SQL', 'Spark', 'Python']                 
           INFO     ▶ Reading notebooks and rubric                              
           INFO       Reading SQL notebook from                                 
                    /Workspace/app/QgenAgent/eval/test_results/test_set2_1wrong/
                    01 SQL                                                      
[14:21:02] ERROR    Failed to read notebooks: Failed to export asset of type    
                    NOTEBOOK as SOURCE; unable to sync                          
                    /Workspace/app/QgenAgent/eval/test_results/test_set2_1wrong/
                    01 SQL                                                      
           ERROR    [Workflow] Failed: Reading notebooks failed: Failed to      
                    export asset of type NOTEBOOK as SOURCE; unable to sync     
                    /Workspace/app/QgenAgent/eval/test_results/test_set2_1wrong/
                    01 SQL                                                      
⠏ Running evaluation workflow...


Workflow failed: Reading notebooks failed: Failed to export asset of type 
NOTEBOOK as SOURCE; unable to sync 
/Workspace/app/QgenAgent/eval/test_results/test_set2_1wrong/01 SQL
The workflow stopped at the first failing step.

Full logs: logs/evaluation_20260222_142058.log


### False Deductions (False Positives)
- **set1_1wrong**: SQL Q2: NOT affected in manifest but evaluator deducted points (false deduction)
- **set1_2wrong**: SQL Q2: NOT affected in manifest but evaluator deducted points (false deduction)
- **set1_4wrong**: SQL Q3: NOT affected in manifest but evaluator deducted points (false deduction)
- **set1_5wrong**: SQL Q3: NOT affected in manifest but evaluator deducted points (false deduction)
- **set1_5wrong**: Python Q3: NOT affected in manifest but evaluator deducted points (false deduction)
- **set2_2wrong**: SQL Q2: NOT affected in manifest but evaluator deducted points (false deduction)
- **set2_2wrong**: Spark Q3: NOT affected in manifest but evaluator deducted points (false deduction)
- **set2_2wrong**: Spark Q8: NOT affected in manifest but evaluator deducted points (false deduction)
- **set2_3wrong**: Spark Q3: NOT affected in manifest but evaluator deducted points (false deduction)
- **set2_3wrong**: Spark Q8: NOT affected in manifest but evaluator deducted points (false deduction)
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
- **set4_1wrong**: Spark Q2: NOT affected in manifest but evaluator deducted points (false deduction)
- **set4_1wrong**: Spark Q4: NOT affected in manifest but evaluator deducted points (false deduction)
- **set4_2wrong**: SQL Q2: NOT affected in manifest but evaluator deducted points (false deduction)
- **set4_2wrong**: Spark Q2: NOT affected in manifest but evaluator deducted points (false deduction)
- **set4_2wrong**: Spark Q4: NOT affected in manifest but evaluator deducted points (false deduction)
- **set4_3wrong**: SQL Q3: NOT affected in manifest but evaluator deducted points (false deduction)
- **set4_3wrong**: Spark Q2: NOT affected in manifest but evaluator deducted points (false deduction)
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
- **set1_fullcorrect**: Fullcorrect variant scored only 76.0% (expected ~100%)
- **set3_fullcorrect**: Fullcorrect variant scored only 84.0% (expected ~100%)

### Missed Deductions (False Negatives)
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
| Python | 53.3% | 90.0% | 34 | 6 | 7 | 85.0% |
| SQL | 43.2% | 94.0% | 39 | 0 | 19 | 100.0% |
| Spark | 72.8% | 84.1% | 11 | 9 | 28 | 55.0% |

---

## Detailed Per-Set Analysis

### Set 1

**Rubric sections:** SQL, Python, Spark  

| Variant | Status | Final Score | SQL | Python | Spark | Issues Found | Missed Deductions | False Deductions |
|---------|--------|-------------|------|------|------|--------------|-------------------|------------------|
| fullcorrect | success | 76.0 | 70.0% | 50.0% | 100.0% | 1 | 0 | 0 |
| 1wrong | success | 75.0 | 40.0% | 75.0% | 100.0% | 1 | 0 | 1 |
| 2wrong | success | 67.0 | 40.0% | 50.0% | 100.0% | 1 | 0 | 1 |
| 3wrong | success | 52.0 | 40.0% | 0.0% | 100.0% | 0 | 0 | 0 |
| 4wrong | success | 51.0 | 35.0% | 0.0% | 100.0% | 1 | 0 | 1 |
| 5wrong | success | 49.0 | 30.0% | 0.0% | 100.0% | 2 | 0 | 2 |

#### Set 1 - fullcorrect

**Manifest:** 0 total issues, affected questions: ['none']  
**Final Score:** 76.0  

**SQL** (Score: 70.0%, Expected issues: 0, Affected Qs: ['none'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 30.0 | 30.0 | 100.0% | No | No | CORRECT |
| Q2 | 30.0 | 0.0 | 0.0% | No | Yes | **FALSE DEDUCTION** |
| Q3 | 40.0 | 40.0 | 100.0% | No | No | CORRECT |

**Python** (Score: 50.0%, Expected issues: 0, Affected Qs: ['none'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 25.0 | 0.0 | 0.0% | No | Yes | **FALSE DEDUCTION** |
| Q2 | 25.0 | 0.0 | 0.0% | No | Yes | **FALSE DEDUCTION** |
| Q3 | 50.0 | 50.0 | 100.0% | No | No | CORRECT |

**Spark** (Score: 100.0%, Expected issues: 0, Affected Qs: ['none'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 25.0 | 25.0 | 100.0% | No | No | CORRECT |
| Q2 | 25.0 | 25.0 | 100.0% | No | No | CORRECT |
| Q3 | 25.0 | 25.0 | 100.0% | No | No | CORRECT |
| Q4 | 25.0 | 25.0 | 100.0% | No | No | CORRECT |
| Q5 | 25.0 | 25.0 | 100.0% | No | No | CORRECT |
| Q6 | 25.0 | 25.0 | 100.0% | No | No | CORRECT |

**Issues:**
- Fullcorrect variant scored only 76.0% (expected ~100%)

#### Set 1 - 1wrong

**Manifest:** 3 total issues, affected questions: ['1']  
**Final Score:** 75.0  

**SQL** (Score: 40.0%, Expected issues: 1, Affected Qs: ['1'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q2 | 30.0 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION |
| Q3 | 40.0 | 40.0 | 100.0% | No | No | CORRECT |

**Python** (Score: 75.0%, Expected issues: 1, Affected Qs: ['1'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 25.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q2 | 25.0 | 25.0 | 100.0% | No | No | CORRECT |
| Q3 | 50.0 | 50.0 | 100.0% | No | No | CORRECT |

**Spark** (Score: 100.0%, Expected issues: 1, Affected Qs: ['none'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 25.0 | 25.0 | 100.0% | No | No | CORRECT |
| Q2 | 25.0 | 25.0 | 100.0% | No | No | CORRECT |
| Q3 | 25.0 | 25.0 | 100.0% | No | No | CORRECT |
| Q4 | 25.0 | 25.0 | 100.0% | No | No | CORRECT |
| Q5 | 25.0 | 25.0 | 100.0% | No | No | CORRECT |
| Q6 | 25.0 | 25.0 | 100.0% | No | No | CORRECT |

**Issues:**
- SQL Q2: NOT affected in manifest but evaluator deducted points (false deduction)

**Correct Behaviors:**
- SQL Q1: Correctly identified and deducted for affected question
- Python Q1: Correctly identified and deducted for affected question

#### Set 1 - 2wrong

**Manifest:** 9 total issues, affected questions: ['1', '2']  
**Final Score:** 67.0  

**SQL** (Score: 40.0%, Expected issues: 3, Affected Qs: ['1'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q2 | 30.0 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION |
| Q3 | 40.0 | 40.0 | 100.0% | No | No | CORRECT |

**Python** (Score: 50.0%, Expected issues: 3, Affected Qs: ['1', '2'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 25.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q2 | 25.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q3 | 50.0 | 50.0 | 100.0% | No | No | CORRECT |

**Spark** (Score: 100.0%, Expected issues: 3, Affected Qs: ['none'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 25.0 | 25.0 | 100.0% | No | No | CORRECT |
| Q2 | 25.0 | 25.0 | 100.0% | No | No | CORRECT |
| Q3 | 25.0 | 25.0 | 100.0% | No | No | CORRECT |
| Q4 | 25.0 | 25.0 | 100.0% | No | No | CORRECT |
| Q5 | 25.0 | 25.0 | 100.0% | No | No | CORRECT |
| Q6 | 25.0 | 25.0 | 100.0% | No | No | CORRECT |

**Issues:**
- SQL Q2: NOT affected in manifest but evaluator deducted points (false deduction)

**Correct Behaviors:**
- SQL Q1: Correctly identified and deducted for affected question
- Python Q1: Correctly identified and deducted for affected question
- Python Q2: Correctly identified and deducted for affected question

#### Set 1 - 3wrong

**Manifest:** 11 total issues, affected questions: ['1', '2', '3']  
**Final Score:** 52.0  

**SQL** (Score: 40.0%, Expected issues: 4, Affected Qs: ['1', '2'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q2 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q3 | 40.0 | 40.0 | 100.0% | No | No | CORRECT |

**Python** (Score: 0.0%, Expected issues: 4, Affected Qs: ['1', '2', '3'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 25.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q2 | 25.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q3 | 50.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |

**Spark** (Score: 100.0%, Expected issues: 3, Affected Qs: ['none'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 25.0 | 25.0 | 100.0% | No | No | CORRECT |
| Q2 | 25.0 | 25.0 | 100.0% | No | No | CORRECT |
| Q3 | 25.0 | 25.0 | 100.0% | No | No | CORRECT |
| Q4 | 25.0 | 25.0 | 100.0% | No | No | CORRECT |
| Q5 | 25.0 | 25.0 | 100.0% | No | No | CORRECT |
| Q6 | 25.0 | 25.0 | 100.0% | No | No | CORRECT |

**Correct Behaviors:**
- SQL Q1: Correctly identified and deducted for affected question
- SQL Q2: Correctly identified and deducted for affected question
- Python Q1: Correctly identified and deducted for affected question
- Python Q2: Correctly identified and deducted for affected question
- Python Q3: Correctly identified and deducted for affected question

#### Set 1 - 4wrong

**Manifest:** 16 total issues, affected questions: ['1', '2', '3']  
**Final Score:** 51.0  

**SQL** (Score: 35.0%, Expected issues: 5, Affected Qs: ['1', '2'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q2 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q3 | 40.0 | 35.0 | 87.5% | No | Yes | FALSE DEDUCTION |

**Python** (Score: 0.0%, Expected issues: 6, Affected Qs: ['1', '2', '3'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 25.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q2 | 25.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q3 | 50.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |

**Spark** (Score: 100.0%, Expected issues: 5, Affected Qs: ['none'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 25.0 | 25.0 | 100.0% | No | No | CORRECT |
| Q2 | 25.0 | 25.0 | 100.0% | No | No | CORRECT |
| Q3 | 25.0 | 25.0 | 100.0% | No | No | CORRECT |
| Q4 | 25.0 | 25.0 | 100.0% | No | No | CORRECT |
| Q5 | 25.0 | 25.0 | 100.0% | No | No | CORRECT |
| Q6 | 25.0 | 25.0 | 100.0% | No | No | CORRECT |

**Issues:**
- SQL Q3: NOT affected in manifest but evaluator deducted points (false deduction)

**Correct Behaviors:**
- SQL Q1: Correctly identified and deducted for affected question
- SQL Q2: Correctly identified and deducted for affected question
- Python Q1: Correctly identified and deducted for affected question
- Python Q2: Correctly identified and deducted for affected question
- Python Q3: Correctly identified and deducted for affected question

#### Set 1 - 5wrong

**Manifest:** 15 total issues, affected questions: ['1', '2']  
**Final Score:** 49.0  

**SQL** (Score: 30.0%, Expected issues: 5, Affected Qs: ['1', '2'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q2 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q3 | 40.0 | 30.0 | 75.0% | No | Yes | FALSE DEDUCTION |

**Python** (Score: 0.0%, Expected issues: 5, Affected Qs: ['1', '2'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 25.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q2 | 25.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q3 | 50.0 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION |

**Spark** (Score: 100.0%, Expected issues: 5, Affected Qs: ['none'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 25.0 | 25.0 | 100.0% | No | No | CORRECT |
| Q2 | 25.0 | 25.0 | 100.0% | No | No | CORRECT |
| Q3 | 25.0 | 25.0 | 100.0% | No | No | CORRECT |
| Q4 | 25.0 | 25.0 | 100.0% | No | No | CORRECT |
| Q5 | 25.0 | 25.0 | 100.0% | No | No | CORRECT |
| Q6 | 25.0 | 25.0 | 100.0% | No | No | CORRECT |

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
| 1wrong | eval_failed | N/A | N/A | N/A | N/A | 1 | 0 | 0 |
| 2wrong | success | 73.0 | 40.0% | 70.0% | 75.0% | 3 | 0 | 3 |
| 3wrong | success | 73.0 | 40.0% | 70.0% | 75.0% | 3 | 1 | 2 |
| 4wrong | success | 67.0 | 20.0% | 70.0% | 75.0% | 4 | 1 | 3 |
| 5wrong | success | 67.0 | 20.0% | 70.0% | 75.0% | 4 | 1 | 3 |

#### Set 2 - fullcorrect

**Manifest:** 0 total issues, affected questions: ['none']  
**Final Score:** 100.0  

**SQL** (Score: 100.0%, Expected issues: 0, Affected Qs: ['none'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 30.0 | 30.0 | 100.0% | No | No | CORRECT |
| Q2 | 30.0 | 30.0 | 100.0% | No | No | CORRECT |
| Q3 | 40.0 | 40.0 | 100.0% | No | No | CORRECT |

**Python** (Score: 100.0%, Expected issues: 0, Affected Qs: ['none'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 30.0 | 30.0 | 100.0% | No | No | CORRECT |
| Q2 | 30.0 | 30.0 | 100.0% | No | No | CORRECT |
| Q3 | 40.0 | 40.0 | 100.0% | No | No | CORRECT |

**Spark** (Score: 75.0%, Expected issues: 0, Affected Qs: ['none'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 16.67 | 16.67 | 100.0% | No | No | CORRECT |
| Q2 | 16.67 | 16.67 | 100.0% | No | No | CORRECT |
| Q3 | 16.67 | 0.0 | 0.0% | No | Yes | **FALSE DEDUCTION** |
| Q4 | 16.67 | 16.67 | 100.0% | No | No | CORRECT |
| Q5 | 16.67 | 16.67 | 100.0% | No | No | CORRECT |
| Q6 | 16.67 | 16.67 | 100.0% | No | No | CORRECT |
| Q7 | 16.67 | 16.67 | 100.0% | No | No | CORRECT |
| Q8 | 16.67 | 0.0 | 0.0% | No | Yes | **FALSE DEDUCTION** |

**Correct Behaviors:**
- Fullcorrect variant correctly scored 100.0%

#### Set 2 - 2wrong

**Manifest:** 8 total issues, affected questions: ['1']  
**Final Score:** 73.0  

**SQL** (Score: 40.0%, Expected issues: 2, Affected Qs: ['1'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q2 | 30.0 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION |
| Q3 | 40.0 | 40.0 | 100.0% | No | No | CORRECT |

**Python** (Score: 70.0%, Expected issues: 3, Affected Qs: ['1'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q2 | 30.0 | 30.0 | 100.0% | No | No | CORRECT |
| Q3 | 40.0 | 40.0 | 100.0% | No | No | CORRECT |

**Spark** (Score: 75.0%, Expected issues: 3, Affected Qs: ['none'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 16.67 | 16.67 | 100.0% | No | No | CORRECT |
| Q2 | 16.67 | 16.67 | 100.0% | No | No | CORRECT |
| Q3 | 16.67 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION |
| Q4 | 16.67 | 16.67 | 100.0% | No | No | CORRECT |
| Q5 | 16.67 | 16.67 | 100.0% | No | No | CORRECT |
| Q6 | 16.67 | 16.67 | 100.0% | No | No | CORRECT |
| Q7 | 16.67 | 16.67 | 100.0% | No | No | CORRECT |
| Q8 | 16.67 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION |

**Issues:**
- SQL Q2: NOT affected in manifest but evaluator deducted points (false deduction)
- Spark Q3: NOT affected in manifest but evaluator deducted points (false deduction)
- Spark Q8: NOT affected in manifest but evaluator deducted points (false deduction)

**Correct Behaviors:**
- SQL Q1: Correctly identified and deducted for affected question
- Python Q1: Correctly identified and deducted for affected question

#### Set 2 - 3wrong

**Manifest:** 10 total issues, affected questions: ['1', '2']  
**Final Score:** 73.0  

**SQL** (Score: 40.0%, Expected issues: 3, Affected Qs: ['1', '2'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q2 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q3 | 40.0 | 40.0 | 100.0% | No | No | CORRECT |

**Python** (Score: 70.0%, Expected issues: 4, Affected Qs: ['1', '2'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q2 | 30.0 | 30.0 | 100.0% | Yes | No | **MISSED** |
| Q3 | 40.0 | 40.0 | 100.0% | No | No | CORRECT |

**Spark** (Score: 75.0%, Expected issues: 3, Affected Qs: ['none'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 16.67 | 16.67 | 100.0% | No | No | CORRECT |
| Q2 | 16.67 | 16.67 | 100.0% | No | No | CORRECT |
| Q3 | 16.67 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION |
| Q4 | 16.67 | 16.67 | 100.0% | No | No | CORRECT |
| Q5 | 16.67 | 16.67 | 100.0% | No | No | CORRECT |
| Q6 | 16.67 | 16.67 | 100.0% | No | No | CORRECT |
| Q7 | 16.67 | 16.67 | 100.0% | No | No | CORRECT |
| Q8 | 16.67 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION |

**Issues:**
- Spark Q3: NOT affected in manifest but evaluator deducted points (false deduction)
- Spark Q8: NOT affected in manifest but evaluator deducted points (false deduction)
- Python Q2: Affected in manifest but evaluator gave full marks (missed deduction)

**Correct Behaviors:**
- SQL Q1: Correctly identified and deducted for affected question
- SQL Q2: Correctly identified and deducted for affected question
- Python Q1: Correctly identified and deducted for affected question

#### Set 2 - 4wrong

**Manifest:** 15 total issues, affected questions: ['1', '2']  
**Final Score:** 67.0  

**SQL** (Score: 20.0%, Expected issues: 4, Affected Qs: ['1', '2'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q2 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q3 | 40.0 | 20.0 | 50.0% | No | Yes | FALSE DEDUCTION |

**Python** (Score: 70.0%, Expected issues: 6, Affected Qs: ['1', '2'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q2 | 30.0 | 30.0 | 100.0% | Yes | No | **MISSED** |
| Q3 | 40.0 | 40.0 | 100.0% | No | No | CORRECT |

**Spark** (Score: 75.0%, Expected issues: 5, Affected Qs: ['none'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 16.67 | 16.67 | 100.0% | No | No | CORRECT |
| Q2 | 16.67 | 16.67 | 100.0% | No | No | CORRECT |
| Q3 | 16.67 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION |
| Q4 | 16.67 | 16.67 | 100.0% | No | No | CORRECT |
| Q5 | 16.67 | 16.67 | 100.0% | No | No | CORRECT |
| Q6 | 16.67 | 16.67 | 100.0% | No | No | CORRECT |
| Q7 | 16.67 | 16.67 | 100.0% | No | No | CORRECT |
| Q8 | 16.67 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION |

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

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q2 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q3 | 40.0 | 20.0 | 50.0% | No | Yes | FALSE DEDUCTION |

**Python** (Score: 70.0%, Expected issues: 7, Affected Qs: ['1', '2'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q2 | 30.0 | 30.0 | 100.0% | Yes | No | **MISSED** |
| Q3 | 40.0 | 40.0 | 100.0% | No | No | CORRECT |

**Spark** (Score: 75.0%, Expected issues: 5, Affected Qs: ['none'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 16.67 | 16.67 | 100.0% | No | No | CORRECT |
| Q2 | 16.67 | 16.67 | 100.0% | No | No | CORRECT |
| Q3 | 16.67 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION |
| Q4 | 16.67 | 16.67 | 100.0% | No | No | CORRECT |
| Q5 | 16.67 | 16.67 | 100.0% | No | No | CORRECT |
| Q6 | 16.67 | 16.67 | 100.0% | No | No | CORRECT |
| Q7 | 16.67 | 16.67 | 100.0% | No | No | CORRECT |
| Q8 | 16.67 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION |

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
| fullcorrect | success | 84.0 | 100.0% | 100.0% | 60.0% | 1 | 0 | 0 |
| 1wrong | success | 56.0 | 70.0% | 70.0% | 35.0% | 2 | 0 | 2 |
| 2wrong | success | 53.0 | 60.0% | 70.0% | 35.0% | 3 | 0 | 3 |
| 3wrong | success | 29.0 | 40.0% | 30.0% | 20.0% | 4 | 1 | 3 |
| 4wrong | success | 33.0 | 38.0% | 30.0% | 30.0% | 4 | 1 | 3 |
| 5wrong | success | 12.0 | 40.0% | 0.0% | 0.0% | 3 | 0 | 3 |

#### Set 3 - fullcorrect

**Manifest:** 0 total issues, affected questions: ['none']  
**Final Score:** 84.0  

**SQL** (Score: 100.0%, Expected issues: 0, Affected Qs: ['none'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 30.0 | 30.0 | 100.0% | No | No | CORRECT |
| Q2 | 30.0 | 30.0 | 100.0% | No | No | CORRECT |
| Q3 | 40.0 | 40.0 | 100.0% | No | No | CORRECT |

**Python** (Score: 100.0%, Expected issues: 0, Affected Qs: ['none'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 30.0 | 30.0 | 100.0% | No | No | CORRECT |
| Q2 | 30.0 | 30.0 | 100.0% | No | No | CORRECT |
| Q3 | 40.0 | 40.0 | 100.0% | No | No | CORRECT |

**Spark** (Score: 60.0%, Expected issues: 0, Affected Qs: ['none'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 25.0 | 25.0 | 100.0% | No | No | CORRECT |
| Q2 | 25.0 | 15.0 | 60.0% | No | Yes | **FALSE DEDUCTION** |
| Q3 | 50.0 | 20.0 | 40.0% | No | Yes | **FALSE DEDUCTION** |

**Issues:**
- Fullcorrect variant scored only 84.0% (expected ~100%)

#### Set 3 - 1wrong

**Manifest:** 3 total issues, affected questions: ['1']  
**Final Score:** 56.0  

**SQL** (Score: 70.0%, Expected issues: 1, Affected Qs: ['1'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q2 | 30.0 | 30.0 | 100.0% | No | No | CORRECT |
| Q3 | 40.0 | 40.0 | 100.0% | No | No | CORRECT |

**Python** (Score: 70.0%, Expected issues: 1, Affected Qs: ['1'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q2 | 30.0 | 30.0 | 100.0% | No | No | CORRECT |
| Q3 | 40.0 | 40.0 | 100.0% | No | No | CORRECT |

**Spark** (Score: 35.0%, Expected issues: 1, Affected Qs: ['1'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 25.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q2 | 25.0 | 15.0 | 60.0% | No | Yes | FALSE DEDUCTION |
| Q3 | 50.0 | 20.0 | 40.0% | No | Yes | FALSE DEDUCTION |

**Issues:**
- Spark Q2: NOT affected in manifest but evaluator deducted points (false deduction)
- Spark Q3: NOT affected in manifest but evaluator deducted points (false deduction)

**Correct Behaviors:**
- SQL Q1: Correctly identified and deducted for affected question
- Spark Q1: Correctly identified and deducted for affected question
- Python Q1: Correctly identified and deducted for affected question

#### Set 3 - 2wrong

**Manifest:** 8 total issues, affected questions: ['1']  
**Final Score:** 53.0  

**SQL** (Score: 60.0%, Expected issues: 2, Affected Qs: ['1'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q2 | 30.0 | 20.0 | 66.7% | No | Yes | FALSE DEDUCTION |
| Q3 | 40.0 | 40.0 | 100.0% | No | No | CORRECT |

**Python** (Score: 70.0%, Expected issues: 3, Affected Qs: ['1'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q2 | 30.0 | 30.0 | 100.0% | No | No | CORRECT |
| Q3 | 40.0 | 40.0 | 100.0% | No | No | CORRECT |

**Spark** (Score: 35.0%, Expected issues: 3, Affected Qs: ['1'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 25.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q2 | 25.0 | 15.0 | 60.0% | No | Yes | FALSE DEDUCTION |
| Q3 | 50.0 | 20.0 | 40.0% | No | Yes | FALSE DEDUCTION |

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
**Final Score:** 29.0  

**SQL** (Score: 40.0%, Expected issues: 3, Affected Qs: ['1', '3'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q2 | 30.0 | 20.0 | 66.7% | No | Yes | FALSE DEDUCTION |
| Q3 | 40.0 | 20.0 | 50.0% | Yes | Yes | CORRECT |

**Python** (Score: 30.0%, Expected issues: 4, Affected Qs: ['1', '2'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q2 | 30.0 | 30.0 | 100.0% | Yes | No | **MISSED** |
| Q3 | 40.0 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION |

**Spark** (Score: 20.0%, Expected issues: 4, Affected Qs: ['1', '2'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 25.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q2 | 25.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q3 | 50.0 | 20.0 | 40.0% | No | Yes | FALSE DEDUCTION |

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
**Final Score:** 33.0  

**SQL** (Score: 38.0%, Expected issues: 5, Affected Qs: ['1', '3'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q2 | 30.0 | 18.0 | 60.0% | No | Yes | FALSE DEDUCTION |
| Q3 | 40.0 | 20.0 | 50.0% | Yes | Yes | CORRECT |

**Python** (Score: 30.0%, Expected issues: 6, Affected Qs: ['1', '2'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q2 | 30.0 | 30.0 | 100.0% | Yes | No | **MISSED** |
| Q3 | 40.0 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION |

**Spark** (Score: 30.0%, Expected issues: 6, Affected Qs: ['1', '2'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 25.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q2 | 25.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q3 | 50.0 | 30.0 | 60.0% | No | Yes | FALSE DEDUCTION |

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
**Final Score:** 12.0  

**SQL** (Score: 40.0%, Expected issues: 5, Affected Qs: ['1', '3'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q2 | 30.0 | 20.0 | 66.7% | No | Yes | FALSE DEDUCTION |
| Q3 | 40.0 | 20.0 | 50.0% | Yes | Yes | CORRECT |

**Python** (Score: 0.0%, Expected issues: 5, Affected Qs: ['1', '2'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q2 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q3 | 40.0 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION |

**Spark** (Score: 0.0%, Expected issues: 7, Affected Qs: ['1', '2'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 25.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q2 | 25.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q3 | 50.0 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION |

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
| 1wrong | success | 79.0 | 80.0% | 70.0% | 71.4% | 3 | 1 | 2 |
| 2wrong | success | 67.0 | 40.0% | 70.0% | 71.4% | 4 | 1 | 3 |
| 3wrong | success | 42.0 | 0.0% | 70.0% | 42.9% | 4 | 0 | 4 |
| 4wrong | success | 42.0 | 0.0% | 70.0% | 42.9% | 4 | 0 | 4 |
| 5wrong | success | 42.0 | 0.0% | 70.0% | 42.9% | 4 | 0 | 4 |

#### Set 4 - fullcorrect

**Manifest:** 0 total issues, affected questions: ['none']  
**Final Score:** 100.0  

**SQL** (Score: 100.0%, Expected issues: 0, Affected Qs: ['none'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 20.0 | 20.0 | 100.0% | No | No | CORRECT |
| Q2 | 40.0 | 40.0 | 100.0% | No | No | CORRECT |
| Q3 | 40.0 | 40.0 | 100.0% | No | No | CORRECT |

**Python** (Score: 100.0%, Expected issues: 0, Affected Qs: ['none'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 30.0 | 30.0 | 100.0% | No | No | CORRECT |
| Q2 | 30.0 | 30.0 | 100.0% | No | No | CORRECT |
| Q3 | 40.0 | 40.0 | 100.0% | No | No | CORRECT |

**Spark** (Score: 85.7%, Expected issues: 0, Affected Qs: ['none'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 16.67 | 16.67 | 100.0% | No | No | CORRECT |
| Q2 | 16.67 | 16.67 | 100.0% | No | No | CORRECT |
| Q3 | 16.67 | 16.67 | 100.0% | No | No | CORRECT |
| Q4 | 16.67 | 0.0 | 0.0% | No | Yes | **FALSE DEDUCTION** |
| Q5 | 16.67 | 16.67 | 100.0% | No | No | CORRECT |
| Q6 | 16.67 | 16.67 | 100.0% | No | No | CORRECT |
| Q7 | 16.67 | 16.67 | 100.0% | No | No | CORRECT |

**Correct Behaviors:**
- Fullcorrect variant correctly scored 100.0%

#### Set 4 - 1wrong

**Manifest:** 3 total issues, affected questions: ['1', '2']  
**Final Score:** 79.0  

**SQL** (Score: 80.0%, Expected issues: 1, Affected Qs: ['1'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 20.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q2 | 40.0 | 40.0 | 100.0% | No | No | CORRECT |
| Q3 | 40.0 | 40.0 | 100.0% | No | No | CORRECT |

**Python** (Score: 70.0%, Expected issues: 1, Affected Qs: ['2'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 30.0 | 30.0 | 100.0% | No | No | CORRECT |
| Q2 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q3 | 40.0 | 40.0 | 100.0% | No | No | CORRECT |

**Spark** (Score: 71.4%, Expected issues: 1, Affected Qs: ['1'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 16.67 | 16.67 | 100.0% | Yes | No | **MISSED** |
| Q2 | 16.67 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION |
| Q3 | 16.67 | 16.67 | 100.0% | No | No | CORRECT |
| Q4 | 16.67 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION |
| Q5 | 16.67 | 16.67 | 100.0% | No | No | CORRECT |
| Q6 | 16.67 | 16.67 | 100.0% | No | No | CORRECT |
| Q7 | 16.67 | 16.67 | 100.0% | No | No | CORRECT |

**Issues:**
- Spark Q1: Affected in manifest but evaluator gave full marks (missed deduction)
- Spark Q2: NOT affected in manifest but evaluator deducted points (false deduction)
- Spark Q4: NOT affected in manifest but evaluator deducted points (false deduction)

**Correct Behaviors:**
- SQL Q1: Correctly identified and deducted for affected question
- Python Q2: Correctly identified and deducted for affected question

#### Set 4 - 2wrong

**Manifest:** 8 total issues, affected questions: ['1', '2']  
**Final Score:** 67.0  

**SQL** (Score: 40.0%, Expected issues: 2, Affected Qs: ['1'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 20.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q2 | 40.0 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION |
| Q3 | 40.0 | 40.0 | 100.0% | No | No | CORRECT |

**Python** (Score: 70.0%, Expected issues: 3, Affected Qs: ['2'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 30.0 | 30.0 | 100.0% | No | No | CORRECT |
| Q2 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q3 | 40.0 | 40.0 | 100.0% | No | No | CORRECT |

**Spark** (Score: 71.4%, Expected issues: 3, Affected Qs: ['1'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 16.67 | 16.67 | 100.0% | Yes | No | **MISSED** |
| Q2 | 16.67 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION |
| Q3 | 16.67 | 16.67 | 100.0% | No | No | CORRECT |
| Q4 | 16.67 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION |
| Q5 | 16.67 | 16.67 | 100.0% | No | No | CORRECT |
| Q6 | 16.67 | 16.67 | 100.0% | No | No | CORRECT |
| Q7 | 16.67 | 16.67 | 100.0% | No | No | CORRECT |

**Issues:**
- SQL Q2: NOT affected in manifest but evaluator deducted points (false deduction)
- Spark Q1: Affected in manifest but evaluator gave full marks (missed deduction)
- Spark Q2: NOT affected in manifest but evaluator deducted points (false deduction)
- Spark Q4: NOT affected in manifest but evaluator deducted points (false deduction)

**Correct Behaviors:**
- SQL Q1: Correctly identified and deducted for affected question
- Python Q2: Correctly identified and deducted for affected question

#### Set 4 - 3wrong

**Manifest:** 10 total issues, affected questions: ['1', '2']  
**Final Score:** 42.0  

**SQL** (Score: 0.0%, Expected issues: 3, Affected Qs: ['1', '2'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 20.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q2 | 40.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q3 | 40.0 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION |

**Python** (Score: 70.0%, Expected issues: 3, Affected Qs: ['2'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 30.0 | 30.0 | 100.0% | No | No | CORRECT |
| Q2 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q3 | 40.0 | 40.0 | 100.0% | No | No | CORRECT |

**Spark** (Score: 42.9%, Expected issues: 4, Affected Qs: ['1'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 16.67 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q2 | 16.67 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION |
| Q3 | 16.67 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION |
| Q4 | 16.67 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION |
| Q5 | 16.67 | 16.67 | 100.0% | No | No | CORRECT |
| Q6 | 16.67 | 16.67 | 100.0% | No | No | CORRECT |
| Q7 | 16.67 | 16.67 | 100.0% | No | No | CORRECT |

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

#### Set 4 - 4wrong

**Manifest:** 16 total issues, affected questions: ['1', '2']  
**Final Score:** 42.0  

**SQL** (Score: 0.0%, Expected issues: 5, Affected Qs: ['1', '2'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 20.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q2 | 40.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q3 | 40.0 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION |

**Python** (Score: 70.0%, Expected issues: 5, Affected Qs: ['2'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 30.0 | 30.0 | 100.0% | No | No | CORRECT |
| Q2 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q3 | 40.0 | 40.0 | 100.0% | No | No | CORRECT |

**Spark** (Score: 42.9%, Expected issues: 6, Affected Qs: ['1'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 16.67 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q2 | 16.67 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION |
| Q3 | 16.67 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION |
| Q4 | 16.67 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION |
| Q5 | 16.67 | 16.67 | 100.0% | No | No | CORRECT |
| Q6 | 16.67 | 16.67 | 100.0% | No | No | CORRECT |
| Q7 | 16.67 | 16.67 | 100.0% | No | No | CORRECT |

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

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 20.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q2 | 40.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q3 | 40.0 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION |

**Python** (Score: 70.0%, Expected issues: 5, Affected Qs: ['2'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 30.0 | 30.0 | 100.0% | No | No | CORRECT |
| Q2 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q3 | 40.0 | 40.0 | 100.0% | No | No | CORRECT |

**Spark** (Score: 42.9%, Expected issues: 7, Affected Qs: ['1'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 16.67 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q2 | 16.67 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION |
| Q3 | 16.67 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION |
| Q4 | 16.67 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION |
| Q5 | 16.67 | 16.67 | 100.0% | No | No | CORRECT |
| Q6 | 16.67 | 16.67 | 100.0% | No | No | CORRECT |
| Q7 | 16.67 | 16.67 | 100.0% | No | No | CORRECT |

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
| 2wrong | success | 64.0 | 40.0% | 40.0% | 100.0% | 2 | 1 | 1 |
| 3wrong | success | 40.0 | 0.0% | 0.0% | 100.0% | 3 | 1 | 2 |
| 4wrong | success | 40.0 | 0.0% | 0.0% | 100.0% | 4 | 2 | 2 |
| 5wrong | success | 49.0 | 0.0% | 30.0% | 100.0% | 5 | 3 | 2 |

#### Set 5 - fullcorrect

**Manifest:** 0 total issues, affected questions: ['none']  
**Final Score:** 100.0  

**SQL** (Score: 100.0%, Expected issues: 0, Affected Qs: ['none'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 30.0 | 30.0 | 100.0% | No | No | CORRECT |
| Q2 | 30.0 | 30.0 | 100.0% | No | No | CORRECT |
| Q3 | 40.0 | 40.0 | 100.0% | No | No | CORRECT |

**Python** (Score: 100.0%, Expected issues: 0, Affected Qs: ['none'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 30.0 | 30.0 | 100.0% | No | No | CORRECT |
| Q2 | 30.0 | 30.0 | 100.0% | No | No | CORRECT |
| Q3 | 40.0 | 40.0 | 100.0% | No | No | CORRECT |

**Spark** (Score: 100.0%, Expected issues: 0, Affected Qs: ['none'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 20.0 | 20.0 | 100.0% | No | No | CORRECT |
| Q2 | 20.0 | 20.0 | 100.0% | No | No | CORRECT |
| Q3 | 20.0 | 20.0 | 100.0% | No | No | CORRECT |
| Q4 | 20.0 | 20.0 | 100.0% | No | No | CORRECT |
| Q5 | 20.0 | 20.0 | 100.0% | No | No | CORRECT |
| Q6 | 20.0 | 20.0 | 100.0% | No | No | CORRECT |

**Correct Behaviors:**
- Fullcorrect variant correctly scored 100.0%

#### Set 5 - 1wrong

**Manifest:** 3 total issues, affected questions: ['1']  
**Final Score:** 82.0  

**SQL** (Score: 70.0%, Expected issues: 1, Affected Qs: ['1'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q2 | 30.0 | 30.0 | 100.0% | No | No | CORRECT |
| Q3 | 40.0 | 40.0 | 100.0% | No | No | CORRECT |

**Python** (Score: 70.0%, Expected issues: 1, Affected Qs: ['1'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q2 | 30.0 | 30.0 | 100.0% | No | No | CORRECT |
| Q3 | 40.0 | 40.0 | 100.0% | No | No | CORRECT |

**Spark** (Score: 100.0%, Expected issues: 1, Affected Qs: ['1'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 20.0 | 20.0 | 100.0% | Yes | No | **MISSED** |
| Q2 | 20.0 | 20.0 | 100.0% | No | No | CORRECT |
| Q3 | 20.0 | 20.0 | 100.0% | No | No | CORRECT |
| Q4 | 20.0 | 20.0 | 100.0% | No | No | CORRECT |
| Q5 | 20.0 | 20.0 | 100.0% | No | No | CORRECT |
| Q6 | 20.0 | 20.0 | 100.0% | No | No | CORRECT |

**Issues:**
- Spark Q1: Affected in manifest but evaluator gave full marks (missed deduction)

**Correct Behaviors:**
- SQL Q1: Correctly identified and deducted for affected question
- Python Q1: Correctly identified and deducted for affected question

#### Set 5 - 2wrong

**Manifest:** 8 total issues, affected questions: ['1', '2']  
**Final Score:** 64.0  

**SQL** (Score: 40.0%, Expected issues: 2, Affected Qs: ['1'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q2 | 30.0 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION |
| Q3 | 40.0 | 40.0 | 100.0% | No | No | CORRECT |

**Python** (Score: 40.0%, Expected issues: 3, Affected Qs: ['1', '2'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q2 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q3 | 40.0 | 40.0 | 100.0% | No | No | CORRECT |

**Spark** (Score: 100.0%, Expected issues: 3, Affected Qs: ['1'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 20.0 | 20.0 | 100.0% | Yes | No | **MISSED** |
| Q2 | 20.0 | 20.0 | 100.0% | No | No | CORRECT |
| Q3 | 20.0 | 20.0 | 100.0% | No | No | CORRECT |
| Q4 | 20.0 | 20.0 | 100.0% | No | No | CORRECT |
| Q5 | 20.0 | 20.0 | 100.0% | No | No | CORRECT |
| Q6 | 20.0 | 20.0 | 100.0% | No | No | CORRECT |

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

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q2 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q3 | 40.0 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION |

**Python** (Score: 0.0%, Expected issues: 4, Affected Qs: ['1', '2'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q2 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q3 | 40.0 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION |

**Spark** (Score: 100.0%, Expected issues: 4, Affected Qs: ['1'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 20.0 | 20.0 | 100.0% | Yes | No | **MISSED** |
| Q2 | 20.0 | 20.0 | 100.0% | No | No | CORRECT |
| Q3 | 20.0 | 20.0 | 100.0% | No | No | CORRECT |
| Q4 | 20.0 | 20.0 | 100.0% | No | No | CORRECT |
| Q5 | 20.0 | 20.0 | 100.0% | No | No | CORRECT |
| Q6 | 20.0 | 20.0 | 100.0% | No | No | CORRECT |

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

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q2 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q3 | 40.0 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION |

**Python** (Score: 0.0%, Expected issues: 6, Affected Qs: ['1', '2'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q2 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q3 | 40.0 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION |

**Spark** (Score: 100.0%, Expected issues: 6, Affected Qs: ['1', '2'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 20.0 | 20.0 | 100.0% | Yes | No | **MISSED** |
| Q2 | 20.0 | 20.0 | 100.0% | Yes | No | **MISSED** |
| Q3 | 20.0 | 20.0 | 100.0% | No | No | CORRECT |
| Q4 | 20.0 | 20.0 | 100.0% | No | No | CORRECT |
| Q5 | 20.0 | 20.0 | 100.0% | No | No | CORRECT |
| Q6 | 20.0 | 20.0 | 100.0% | No | No | CORRECT |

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

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q2 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q3 | 40.0 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION |

**Python** (Score: 30.0%, Expected issues: 5, Affected Qs: ['1', '2'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 30.0 | 0.0 | 0.0% | Yes | Yes | CORRECT |
| Q2 | 30.0 | 30.0 | 100.0% | Yes | No | **MISSED** |
| Q3 | 40.0 | 0.0 | 0.0% | No | Yes | FALSE DEDUCTION |

**Spark** (Score: 100.0%, Expected issues: 6, Affected Qs: ['1', '2'])

| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict |
|----|-----|----------|---|-------------------|----------|---------|
| Q1 | 20.0 | 20.0 | 100.0% | Yes | No | **MISSED** |
| Q2 | 20.0 | 20.0 | 100.0% | Yes | No | **MISSED** |
| Q3 | 20.0 | 20.0 | 100.0% | No | No | CORRECT |
| Q4 | 20.0 | 20.0 | 100.0% | No | No | CORRECT |
| Q5 | 20.0 | 20.0 | 100.0% | No | No | CORRECT |
| Q6 | 20.0 | 20.0 | 100.0% | No | No | CORRECT |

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

1. **Reduce false negatives:** 15 questions with known issues were given full marks. Review evaluation prompts and rubric instructions to improve detection of `removed_answer` and `broken_logic_or_syntax` issues.

2. **Reduce false positives:** 54 questions without known issues received point deductions. The evaluator may be over-penalizing or misinterpreting correct but unconventional solutions.

3. **Improve fullcorrect accuracy:** Some fullcorrect variants scored below 90% (minimum: 76.0%). The evaluator should give near-perfect scores to fully correct submissions.

4. **Score monotonicity:** Scores do not consistently decrease as more errors are introduced. This suggests the evaluator's sensitivity to error severity needs calibration.

5. **Fix evaluation failures:** 1 evaluations failed to complete. Review error logs and ensure the pipeline is robust.
