# Evaluation Agent Test Report

**Generated:** 2026-02-22 14:15:29  
**Results Directory:** `/Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agent-evaluation/eval_results/run_20260222_141521`  

## Executive Summary

| Metric | Value |
|--------|-------|
| Total Evaluations | 1 |
| Successful | 1 |
| Failed | 0 |
| Issue Detection Accuracy | 0% (0/0) |
| False Deduction Rate | 0% (0/0) |
| Total Quality Issues | 1 |
| Total Correct Behaviors | 0 |

### Fullcorrect Variant Scoring

Fullcorrect submissions should score ~100%. Avg: **76.0%**, Min: **76.0%**, Max: **76.0%**

### Score Monotonicity (should decrease with more errors)

| Set | fullcorrect | 1wrong | 2wrong | 3wrong | 4wrong | 5wrong | Monotonic? |
|-----|-------------|--------|--------|--------|--------|--------|------------|
| Set 1 | 76.0 | N/A | N/A | N/A | N/A | N/A | Yes |

## Areas Working Well

No specific strengths identified from this run.

## Areas Needing Improvement

### Fullcorrect Scoring
- **set1_fullcorrect**: Fullcorrect variant scored only 76.0% (expected ~100%)

## Per-Section Performance Across All Sets

| Section | Avg Score | FC Avg | Correct Deductions | Missed | False Positives | Detection Rate |
|---------|-----------|--------|--------------------|--------|-----------------|----------------|
| Python | 50.0% | 50.0% | 0 | 0 | 0 | 100% |
| SQL | 70.0% | 70.0% | 0 | 0 | 0 | 100% |
| Spark | 100.0% | 100.0% | 0 | 0 | 0 | 100% |

---

## Detailed Per-Set Analysis

### Set 1

**Rubric sections:** SQL, Python, Spark  

| Variant | Status | Final Score | SQL | Python | Spark | Issues Found | Missed Deductions | False Deductions |
|---------|--------|-------------|------|------|------|--------------|-------------------|------------------|
| fullcorrect | success | 76.0 | 70.0% | 50.0% | 100.0% | 1 | 0 | 0 |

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

---

## Recommendations

1. **Improve fullcorrect accuracy:** Some fullcorrect variants scored below 90% (minimum: 76.0%). The evaluator should give near-perfect scores to fully correct submissions.
