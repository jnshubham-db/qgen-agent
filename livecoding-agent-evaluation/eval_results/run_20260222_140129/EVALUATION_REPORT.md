# Evaluation Agent Test Report

**Generated:** 2026-02-22 14:03:26  
**Results Directory:** `/Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agent-evaluation/eval_results/run_20260222_140129`  

## Executive Summary

| Metric | Value |
|--------|-------|
| Total Evaluations | 30 |
| Successful | 0 |
| Failed | 30 |
| Issue Detection Accuracy | 0% (0/0) |
| False Deduction Rate | 0% (0/0) |
| Total Quality Issues | 30 |
| Total Correct Behaviors | 0 |

### Score Monotonicity (should decrease with more errors)

| Set | fullcorrect | 1wrong | 2wrong | 3wrong | 4wrong | 5wrong | Monotonic? |
|-----|-------------|--------|--------|--------|--------|--------|------------|
| Set 1 | N/A | N/A | N/A | N/A | N/A | N/A | Yes |
| Set 2 | N/A | N/A | N/A | N/A | N/A | N/A | Yes |
| Set 3 | N/A | N/A | N/A | N/A | N/A | N/A | Yes |
| Set 4 | N/A | N/A | N/A | N/A | N/A | N/A | Yes |
| Set 5 | N/A | N/A | N/A | N/A | N/A | N/A | Yes |

## Areas Working Well

No specific strengths identified from this run.

## Areas Needing Improvement

### Evaluation Failures
- **set1_1wrong**: Evaluation did not succeed: ╭───────────────────────────────────────╮
│ Evaluation Agent                      │
│ AI-powered interview notebook grading │
╰───────────────────────────────────────╯
[14:01:35] INFO     Starting evaluation...                                      
                            Evaluation Configuration                            
┌─────────────┬────────────────────────────────────────────────────────────────┐
│ Candidate   │ test_set1_1wrong                                               │
│ DBC File    │ /Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agen… │
│ Rubric      │ /Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agen… │
│ Destination │ /Shared/ImportedFromDBC                                        │
│ Max Retries │ 3                                                              │
└─────────────┴────────────────────────────────────────────────────────────────┘

           INFO     DSPy LLM: databricks/databricks-claude-opus-4-6             
           INFO     ▶ Uploading DBC archive                                     
[14:01:37] ERROR    Failed to upload DBC: The parent folder                     
                    (/Shared/ImportedFromDBC) does not exist.                   
           ERROR    [Workflow] Failed: DBC upload failed: The parent folder     
                    (/Shared/ImportedFromDBC) does not exist.                   
⠧ Running evaluation workflow...


Workflow failed: DBC upload failed: The parent folder (/Shared/ImportedFromDBC) 
does not exist.
The workflow stopped at the first failing step.

Full logs: logs/evaluation_20260222_140135.log

- **set1_2wrong**: Evaluation did not succeed: ╭───────────────────────────────────────╮
│ Evaluation Agent                      │
│ AI-powered interview notebook grading │
╰───────────────────────────────────────╯
[14:01:39] INFO     Starting evaluation...                                      
                            Evaluation Configuration                            
┌─────────────┬────────────────────────────────────────────────────────────────┐
│ Candidate   │ test_set1_2wrong                                               │
│ DBC File    │ /Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agen… │
│ Rubric      │ /Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agen… │
│ Destination │ /Shared/ImportedFromDBC                                        │
│ Max Retries │ 3                                                              │
└─────────────┴────────────────────────────────────────────────────────────────┘

           INFO     DSPy LLM: databricks/databricks-claude-opus-4-6             
           INFO     ▶ Uploading DBC archive                                     
[14:01:40] ERROR    Failed to upload DBC: The parent folder                     
                    (/Shared/ImportedFromDBC) does not exist.                   
           ERROR    [Workflow] Failed: DBC upload failed: The parent folder     
                    (/Shared/ImportedFromDBC) does not exist.                   
⠧ Running evaluation workflow...


Workflow failed: DBC upload failed: The parent folder (/Shared/ImportedFromDBC) 
does not exist.
The workflow stopped at the first failing step.

Full logs: logs/evaluation_20260222_140139.log

- **set1_3wrong**: Evaluation did not succeed: ╭───────────────────────────────────────╮
│ Evaluation Agent                      │
│ AI-powered interview notebook grading │
╰───────────────────────────────────────╯
[14:01:43] INFO     Starting evaluation...                                      
                            Evaluation Configuration                            
┌─────────────┬────────────────────────────────────────────────────────────────┐
│ Candidate   │ test_set1_3wrong                                               │
│ DBC File    │ /Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agen… │
│ Rubric      │ /Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agen… │
│ Destination │ /Shared/ImportedFromDBC                                        │
│ Max Retries │ 3                                                              │
└─────────────┴────────────────────────────────────────────────────────────────┘

           INFO     DSPy LLM: databricks/databricks-claude-opus-4-6             
           INFO     ▶ Uploading DBC archive                                     
[14:01:44] ERROR    Failed to upload DBC: The parent folder                     
                    (/Shared/ImportedFromDBC) does not exist.                   
           ERROR    [Workflow] Failed: DBC upload failed: The parent folder     
                    (/Shared/ImportedFromDBC) does not exist.                   
⠧ Running evaluation workflow...


Workflow failed: DBC upload failed: The parent folder (/Shared/ImportedFromDBC) 
does not exist.
The workflow stopped at the first failing step.

Full logs: logs/evaluation_20260222_140143.log

- **set1_4wrong**: Evaluation did not succeed: ╭───────────────────────────────────────╮
│ Evaluation Agent                      │
│ AI-powered interview notebook grading │
╰───────────────────────────────────────╯
[14:01:47] INFO     Starting evaluation...                                      
                            Evaluation Configuration                            
┌─────────────┬────────────────────────────────────────────────────────────────┐
│ Candidate   │ test_set1_4wrong                                               │
│ DBC File    │ /Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agen… │
│ Rubric      │ /Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agen… │
│ Destination │ /Shared/ImportedFromDBC                                        │
│ Max Retries │ 3                                                              │
└─────────────┴────────────────────────────────────────────────────────────────┘

           INFO     DSPy LLM: databricks/databricks-claude-opus-4-6             
           INFO     ▶ Uploading DBC archive                                     
[14:01:48] ERROR    Failed to upload DBC: The parent folder                     
                    (/Shared/ImportedFromDBC) does not exist.                   
           ERROR    [Workflow] Failed: DBC upload failed: The parent folder     
                    (/Shared/ImportedFromDBC) does not exist.                   
⠧ Running evaluation workflow...


Workflow failed: DBC upload failed: The parent folder (/Shared/ImportedFromDBC) 
does not exist.
The workflow stopped at the first failing step.

Full logs: logs/evaluation_20260222_140147.log

- **set1_5wrong**: Evaluation did not succeed: ╭───────────────────────────────────────╮
│ Evaluation Agent                      │
│ AI-powered interview notebook grading │
╰───────────────────────────────────────╯
[14:01:50] INFO     Starting evaluation...                                      
                            Evaluation Configuration                            
┌─────────────┬────────────────────────────────────────────────────────────────┐
│ Candidate   │ test_set1_5wrong                                               │
│ DBC File    │ /Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agen… │
│ Rubric      │ /Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agen… │
│ Destination │ /Shared/ImportedFromDBC                                        │
│ Max Retries │ 3                                                              │
└─────────────┴────────────────────────────────────────────────────────────────┘

           INFO     DSPy LLM: databricks/databricks-claude-opus-4-6             
           INFO     ▶ Uploading DBC archive                                     
[14:01:52] ERROR    Failed to upload DBC: The parent folder                     
                    (/Shared/ImportedFromDBC) does not exist.                   
           ERROR    [Workflow] Failed: DBC upload failed: The parent folder     
                    (/Shared/ImportedFromDBC) does not exist.                   
⠇ Running evaluation workflow...


Workflow failed: DBC upload failed: The parent folder (/Shared/ImportedFromDBC) 
does not exist.
The workflow stopped at the first failing step.

Full logs: logs/evaluation_20260222_140150.log

- **set2_1wrong**: Evaluation did not succeed: ╭───────────────────────────────────────╮
│ Evaluation Agent                      │
│ AI-powered interview notebook grading │
╰───────────────────────────────────────╯
[14:01:58] INFO     Starting evaluation...                                      
                            Evaluation Configuration                            
┌─────────────┬────────────────────────────────────────────────────────────────┐
│ Candidate   │ test_set2_1wrong                                               │
│ DBC File    │ /Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agen… │
│ Rubric      │ /Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agen… │
│ Destination │ /Shared/ImportedFromDBC                                        │
│ Max Retries │ 3                                                              │
└─────────────┴────────────────────────────────────────────────────────────────┘

           INFO     DSPy LLM: databricks/databricks-claude-opus-4-6             
           INFO     ▶ Uploading DBC archive                                     
[14:02:00] ERROR    Failed to upload DBC: The parent folder                     
                    (/Shared/ImportedFromDBC) does not exist.                   
           ERROR    [Workflow] Failed: DBC upload failed: The parent folder     
                    (/Shared/ImportedFromDBC) does not exist.                   
⠧ Running evaluation workflow...


Workflow failed: DBC upload failed: The parent folder (/Shared/ImportedFromDBC) 
does not exist.
The workflow stopped at the first failing step.

Full logs: logs/evaluation_20260222_140158.log

- **set2_2wrong**: Evaluation did not succeed: ╭───────────────────────────────────────╮
│ Evaluation Agent                      │
│ AI-powered interview notebook grading │
╰───────────────────────────────────────╯
[14:02:02] INFO     Starting evaluation...                                      
                            Evaluation Configuration                            
┌─────────────┬────────────────────────────────────────────────────────────────┐
│ Candidate   │ test_set2_2wrong                                               │
│ DBC File    │ /Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agen… │
│ Rubric      │ /Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agen… │
│ Destination │ /Shared/ImportedFromDBC                                        │
│ Max Retries │ 3                                                              │
└─────────────┴────────────────────────────────────────────────────────────────┘

           INFO     DSPy LLM: databricks/databricks-claude-opus-4-6             
           INFO     ▶ Uploading DBC archive                                     
[14:02:04] ERROR    Failed to upload DBC: The parent folder                     
                    (/Shared/ImportedFromDBC) does not exist.                   
           ERROR    [Workflow] Failed: DBC upload failed: The parent folder     
                    (/Shared/ImportedFromDBC) does not exist.                   
⠇ Running evaluation workflow...


Workflow failed: DBC upload failed: The parent folder (/Shared/ImportedFromDBC) 
does not exist.
The workflow stopped at the first failing step.

Full logs: logs/evaluation_20260222_140202.log

- **set2_3wrong**: Evaluation did not succeed: ╭───────────────────────────────────────╮
│ Evaluation Agent                      │
│ AI-powered interview notebook grading │
╰───────────────────────────────────────╯
[14:02:06] INFO     Starting evaluation...                                      
                            Evaluation Configuration                            
┌─────────────┬────────────────────────────────────────────────────────────────┐
│ Candidate   │ test_set2_3wrong                                               │
│ DBC File    │ /Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agen… │
│ Rubric      │ /Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agen… │
│ Destination │ /Shared/ImportedFromDBC                                        │
│ Max Retries │ 3                                                              │
└─────────────┴────────────────────────────────────────────────────────────────┘

           INFO     DSPy LLM: databricks/databricks-claude-opus-4-6             
           INFO     ▶ Uploading DBC archive                                     
[14:02:07] ERROR    Failed to upload DBC: The parent folder                     
                    (/Shared/ImportedFromDBC) does not exist.                   
           ERROR    [Workflow] Failed: DBC upload failed: The parent folder     
                    (/Shared/ImportedFromDBC) does not exist.                   
⠧ Running evaluation workflow...


Workflow failed: DBC upload failed: The parent folder (/Shared/ImportedFromDBC) 
does not exist.
The workflow stopped at the first failing step.

Full logs: logs/evaluation_20260222_140206.log

- **set2_4wrong**: Evaluation did not succeed: ╭───────────────────────────────────────╮
│ Evaluation Agent                      │
│ AI-powered interview notebook grading │
╰───────────────────────────────────────╯
[14:02:10] INFO     Starting evaluation...                                      
                            Evaluation Configuration                            
┌─────────────┬────────────────────────────────────────────────────────────────┐
│ Candidate   │ test_set2_4wrong                                               │
│ DBC File    │ /Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agen… │
│ Rubric      │ /Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agen… │
│ Destination │ /Shared/ImportedFromDBC                                        │
│ Max Retries │ 3                                                              │
└─────────────┴────────────────────────────────────────────────────────────────┘

           INFO     DSPy LLM: databricks/databricks-claude-opus-4-6             
           INFO     ▶ Uploading DBC archive                                     
[14:02:11] ERROR    Failed to upload DBC: The parent folder                     
                    (/Shared/ImportedFromDBC) does not exist.                   
           ERROR    [Workflow] Failed: DBC upload failed: The parent folder     
                    (/Shared/ImportedFromDBC) does not exist.                   
⠧ Running evaluation workflow...


Workflow failed: DBC upload failed: The parent folder (/Shared/ImportedFromDBC) 
does not exist.
The workflow stopped at the first failing step.

Full logs: logs/evaluation_20260222_140210.log

- **set2_5wrong**: Evaluation did not succeed: ╭───────────────────────────────────────╮
│ Evaluation Agent                      │
│ AI-powered interview notebook grading │
╰───────────────────────────────────────╯
[14:02:14] INFO     Starting evaluation...                                      
                            Evaluation Configuration                            
┌─────────────┬────────────────────────────────────────────────────────────────┐
│ Candidate   │ test_set2_5wrong                                               │
│ DBC File    │ /Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agen… │
│ Rubric      │ /Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agen… │
│ Destination │ /Shared/ImportedFromDBC                                        │
│ Max Retries │ 3                                                              │
└─────────────┴────────────────────────────────────────────────────────────────┘

           INFO     DSPy LLM: databricks/databricks-claude-opus-4-6             
           INFO     ▶ Uploading DBC archive                                     
[14:02:15] ERROR    Failed to upload DBC: The parent folder                     
                    (/Shared/ImportedFromDBC) does not exist.                   
           ERROR    [Workflow] Failed: DBC upload failed: The parent folder     
                    (/Shared/ImportedFromDBC) does not exist.                   
⠧ Running evaluation workflow...


Workflow failed: DBC upload failed: The parent folder (/Shared/ImportedFromDBC) 
does not exist.
The workflow stopped at the first failing step.

Full logs: logs/evaluation_20260222_140214.log

- **set3_1wrong**: Evaluation did not succeed: ╭───────────────────────────────────────╮
│ Evaluation Agent                      │
│ AI-powered interview notebook grading │
╰───────────────────────────────────────╯
[14:02:22] INFO     Starting evaluation...                                      
                            Evaluation Configuration                            
┌─────────────┬────────────────────────────────────────────────────────────────┐
│ Candidate   │ test_set3_1wrong                                               │
│ DBC File    │ /Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agen… │
│ Rubric      │ /Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agen… │
│ Destination │ /Shared/ImportedFromDBC                                        │
│ Max Retries │ 3                                                              │
└─────────────┴────────────────────────────────────────────────────────────────┘

           INFO     DSPy LLM: databricks/databricks-claude-opus-4-6             
           INFO     ▶ Uploading DBC archive                                     
[14:02:23] ERROR    Failed to upload DBC: The parent folder                     
                    (/Shared/ImportedFromDBC) does not exist.                   
           ERROR    [Workflow] Failed: DBC upload failed: The parent folder     
                    (/Shared/ImportedFromDBC) does not exist.                   
⠧ Running evaluation workflow...


Workflow failed: DBC upload failed: The parent folder (/Shared/ImportedFromDBC) 
does not exist.
The workflow stopped at the first failing step.

Full logs: logs/evaluation_20260222_140222.log

- **set3_2wrong**: Evaluation did not succeed: ╭───────────────────────────────────────╮
│ Evaluation Agent                      │
│ AI-powered interview notebook grading │
╰───────────────────────────────────────╯
[14:02:26] INFO     Starting evaluation...                                      
                            Evaluation Configuration                            
┌─────────────┬────────────────────────────────────────────────────────────────┐
│ Candidate   │ test_set3_2wrong                                               │
│ DBC File    │ /Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agen… │
│ Rubric      │ /Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agen… │
│ Destination │ /Shared/ImportedFromDBC                                        │
│ Max Retries │ 3                                                              │
└─────────────┴────────────────────────────────────────────────────────────────┘

           INFO     DSPy LLM: databricks/databricks-claude-opus-4-6             
           INFO     ▶ Uploading DBC archive                                     
[14:02:27] ERROR    Failed to upload DBC: The parent folder                     
                    (/Shared/ImportedFromDBC) does not exist.                   
           ERROR    [Workflow] Failed: DBC upload failed: The parent folder     
                    (/Shared/ImportedFromDBC) does not exist.                   
⠧ Running evaluation workflow...


Workflow failed: DBC upload failed: The parent folder (/Shared/ImportedFromDBC) 
does not exist.
The workflow stopped at the first failing step.

Full logs: logs/evaluation_20260222_140226.log

- **set3_3wrong**: Evaluation did not succeed: ╭───────────────────────────────────────╮
│ Evaluation Agent                      │
│ AI-powered interview notebook grading │
╰───────────────────────────────────────╯
[14:02:30] INFO     Starting evaluation...                                      
                            Evaluation Configuration                            
┌─────────────┬────────────────────────────────────────────────────────────────┐
│ Candidate   │ test_set3_3wrong                                               │
│ DBC File    │ /Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agen… │
│ Rubric      │ /Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agen… │
│ Destination │ /Shared/ImportedFromDBC                                        │
│ Max Retries │ 3                                                              │
└─────────────┴────────────────────────────────────────────────────────────────┘

           INFO     DSPy LLM: databricks/databricks-claude-opus-4-6             
           INFO     ▶ Uploading DBC archive                                     
[14:02:31] ERROR    Failed to upload DBC: The parent folder                     
                    (/Shared/ImportedFromDBC) does not exist.                   
           ERROR    [Workflow] Failed: DBC upload failed: The parent folder     
                    (/Shared/ImportedFromDBC) does not exist.                   
⠧ Running evaluation workflow...


Workflow failed: DBC upload failed: The parent folder (/Shared/ImportedFromDBC) 
does not exist.
The workflow stopped at the first failing step.

Full logs: logs/evaluation_20260222_140230.log

- **set3_4wrong**: Evaluation did not succeed: ╭───────────────────────────────────────╮
│ Evaluation Agent                      │
│ AI-powered interview notebook grading │
╰───────────────────────────────────────╯
[14:02:33] INFO     Starting evaluation...                                      
                            Evaluation Configuration                            
┌─────────────┬────────────────────────────────────────────────────────────────┐
│ Candidate   │ test_set3_4wrong                                               │
│ DBC File    │ /Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agen… │
│ Rubric      │ /Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agen… │
│ Destination │ /Shared/ImportedFromDBC                                        │
│ Max Retries │ 3                                                              │
└─────────────┴────────────────────────────────────────────────────────────────┘

           INFO     DSPy LLM: databricks/databricks-claude-opus-4-6             
           INFO     ▶ Uploading DBC archive                                     
[14:02:35] ERROR    Failed to upload DBC: The parent folder                     
                    (/Shared/ImportedFromDBC) does not exist.                   
           ERROR    [Workflow] Failed: DBC upload failed: The parent folder     
                    (/Shared/ImportedFromDBC) does not exist.                   
⠇ Running evaluation workflow...


Workflow failed: DBC upload failed: The parent folder (/Shared/ImportedFromDBC) 
does not exist.
The workflow stopped at the first failing step.

Full logs: logs/evaluation_20260222_140233.log

- **set3_5wrong**: Evaluation did not succeed: ╭───────────────────────────────────────╮
│ Evaluation Agent                      │
│ AI-powered interview notebook grading │
╰───────────────────────────────────────╯
[14:02:37] INFO     Starting evaluation...                                      
                            Evaluation Configuration                            
┌─────────────┬────────────────────────────────────────────────────────────────┐
│ Candidate   │ test_set3_5wrong                                               │
│ DBC File    │ /Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agen… │
│ Rubric      │ /Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agen… │
│ Destination │ /Shared/ImportedFromDBC                                        │
│ Max Retries │ 3                                                              │
└─────────────┴────────────────────────────────────────────────────────────────┘

           INFO     DSPy LLM: databricks/databricks-claude-opus-4-6             
           INFO     ▶ Uploading DBC archive                                     
[14:02:39] ERROR    Failed to upload DBC: The parent folder                     
                    (/Shared/ImportedFromDBC) does not exist.                   
           ERROR    [Workflow] Failed: DBC upload failed: The parent folder     
                    (/Shared/ImportedFromDBC) does not exist.                   
⠧ Running evaluation workflow...


Workflow failed: DBC upload failed: The parent folder (/Shared/ImportedFromDBC) 
does not exist.
The workflow stopped at the first failing step.

Full logs: logs/evaluation_20260222_140237.log

- **set4_1wrong**: Evaluation did not succeed: ╭───────────────────────────────────────╮
│ Evaluation Agent                      │
│ AI-powered interview notebook grading │
╰───────────────────────────────────────╯
[14:02:45] INFO     Starting evaluation...                                      
                            Evaluation Configuration                            
┌─────────────┬────────────────────────────────────────────────────────────────┐
│ Candidate   │ test_set4_1wrong                                               │
│ DBC File    │ /Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agen… │
│ Rubric      │ /Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agen… │
│ Destination │ /Shared/ImportedFromDBC                                        │
│ Max Retries │ 3                                                              │
└─────────────┴────────────────────────────────────────────────────────────────┘

           INFO     DSPy LLM: databricks/databricks-claude-opus-4-6             
           INFO     ▶ Uploading DBC archive                                     
[14:02:46] ERROR    Failed to upload DBC: The parent folder                     
                    (/Shared/ImportedFromDBC) does not exist.                   
           ERROR    [Workflow] Failed: DBC upload failed: The parent folder     
                    (/Shared/ImportedFromDBC) does not exist.                   
⠧ Running evaluation workflow...


Workflow failed: DBC upload failed: The parent folder (/Shared/ImportedFromDBC) 
does not exist.
The workflow stopped at the first failing step.

Full logs: logs/evaluation_20260222_140245.log

- **set4_2wrong**: Evaluation did not succeed: ╭───────────────────────────────────────╮
│ Evaluation Agent                      │
│ AI-powered interview notebook grading │
╰───────────────────────────────────────╯
[14:02:49] INFO     Starting evaluation...                                      
                            Evaluation Configuration                            
┌─────────────┬────────────────────────────────────────────────────────────────┐
│ Candidate   │ test_set4_2wrong                                               │
│ DBC File    │ /Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agen… │
│ Rubric      │ /Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agen… │
│ Destination │ /Shared/ImportedFromDBC                                        │
│ Max Retries │ 3                                                              │
└─────────────┴────────────────────────────────────────────────────────────────┘

           INFO     DSPy LLM: databricks/databricks-claude-opus-4-6             
           INFO     ▶ Uploading DBC archive                                     
[14:02:51] ERROR    Failed to upload DBC: The parent folder                     
                    (/Shared/ImportedFromDBC) does not exist.                   
           ERROR    [Workflow] Failed: DBC upload failed: The parent folder     
                    (/Shared/ImportedFromDBC) does not exist.                   
⠙ Running evaluation workflow...


Workflow failed: DBC upload failed: The parent folder (/Shared/ImportedFromDBC) 
does not exist.
The workflow stopped at the first failing step.

Full logs: logs/evaluation_20260222_140249.log

- **set4_3wrong**: Evaluation did not succeed: ╭───────────────────────────────────────╮
│ Evaluation Agent                      │
│ AI-powered interview notebook grading │
╰───────────────────────────────────────╯
[14:02:53] INFO     Starting evaluation...                                      
                            Evaluation Configuration                            
┌─────────────┬────────────────────────────────────────────────────────────────┐
│ Candidate   │ test_set4_3wrong                                               │
│ DBC File    │ /Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agen… │
│ Rubric      │ /Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agen… │
│ Destination │ /Shared/ImportedFromDBC                                        │
│ Max Retries │ 3                                                              │
└─────────────┴────────────────────────────────────────────────────────────────┘

           INFO     DSPy LLM: databricks/databricks-claude-opus-4-6             
           INFO     ▶ Uploading DBC archive                                     
[14:02:54] ERROR    Failed to upload DBC: The parent folder                     
                    (/Shared/ImportedFromDBC) does not exist.                   
           ERROR    [Workflow] Failed: DBC upload failed: The parent folder     
                    (/Shared/ImportedFromDBC) does not exist.                   
⠧ Running evaluation workflow...


Workflow failed: DBC upload failed: The parent folder (/Shared/ImportedFromDBC) 
does not exist.
The workflow stopped at the first failing step.

Full logs: logs/evaluation_20260222_140253.log

- **set4_4wrong**: Evaluation did not succeed: ╭───────────────────────────────────────╮
│ Evaluation Agent                      │
│ AI-powered interview notebook grading │
╰───────────────────────────────────────╯
[14:02:57] INFO     Starting evaluation...                                      
                            Evaluation Configuration                            
┌─────────────┬────────────────────────────────────────────────────────────────┐
│ Candidate   │ test_set4_4wrong                                               │
│ DBC File    │ /Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agen… │
│ Rubric      │ /Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agen… │
│ Destination │ /Shared/ImportedFromDBC                                        │
│ Max Retries │ 3                                                              │
└─────────────┴────────────────────────────────────────────────────────────────┘

           INFO     DSPy LLM: databricks/databricks-claude-opus-4-6             
           INFO     ▶ Uploading DBC archive                                     
[14:02:59] ERROR    Failed to upload DBC: The parent folder                     
                    (/Shared/ImportedFromDBC) does not exist.                   
           ERROR    [Workflow] Failed: DBC upload failed: The parent folder     
                    (/Shared/ImportedFromDBC) does not exist.                   
⠋ Running evaluation workflow...


Workflow failed: DBC upload failed: The parent folder (/Shared/ImportedFromDBC) 
does not exist.
The workflow stopped at the first failing step.

Full logs: logs/evaluation_20260222_140257.log

- **set4_5wrong**: Evaluation did not succeed: ╭───────────────────────────────────────╮
│ Evaluation Agent                      │
│ AI-powered interview notebook grading │
╰───────────────────────────────────────╯
[14:03:01] INFO     Starting evaluation...                                      
                            Evaluation Configuration                            
┌─────────────┬────────────────────────────────────────────────────────────────┐
│ Candidate   │ test_set4_5wrong                                               │
│ DBC File    │ /Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agen… │
│ Rubric      │ /Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agen… │
│ Destination │ /Shared/ImportedFromDBC                                        │
│ Max Retries │ 3                                                              │
└─────────────┴────────────────────────────────────────────────────────────────┘

           INFO     DSPy LLM: databricks/databricks-claude-opus-4-6             
           INFO     ▶ Uploading DBC archive                                     
[14:03:03] ERROR    Failed to upload DBC: The parent folder                     
                    (/Shared/ImportedFromDBC) does not exist.                   
           ERROR    [Workflow] Failed: DBC upload failed: The parent folder     
                    (/Shared/ImportedFromDBC) does not exist.                   
⠋ Running evaluation workflow...


Workflow failed: DBC upload failed: The parent folder (/Shared/ImportedFromDBC) 
does not exist.
The workflow stopped at the first failing step.

Full logs: logs/evaluation_20260222_140301.log

- **set5_1wrong**: Evaluation did not succeed: ╭───────────────────────────────────────╮
│ Evaluation Agent                      │
│ AI-powered interview notebook grading │
╰───────────────────────────────────────╯
[14:03:09] INFO     Starting evaluation...                                      
                            Evaluation Configuration                            
┌─────────────┬────────────────────────────────────────────────────────────────┐
│ Candidate   │ test_set5_1wrong                                               │
│ DBC File    │ /Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agen… │
│ Rubric      │ /Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agen… │
│ Destination │ /Shared/ImportedFromDBC                                        │
│ Max Retries │ 3                                                              │
└─────────────┴────────────────────────────────────────────────────────────────┘

           INFO     DSPy LLM: databricks/databricks-claude-opus-4-6             
           INFO     ▶ Uploading DBC archive                                     
[14:03:10] ERROR    Failed to upload DBC: The parent folder                     
                    (/Shared/ImportedFromDBC) does not exist.                   
           ERROR    [Workflow] Failed: DBC upload failed: The parent folder     
                    (/Shared/ImportedFromDBC) does not exist.                   
⠧ Running evaluation workflow...


Workflow failed: DBC upload failed: The parent folder (/Shared/ImportedFromDBC) 
does not exist.
The workflow stopped at the first failing step.

Full logs: logs/evaluation_20260222_140309.log

- **set5_2wrong**: Evaluation did not succeed: ╭───────────────────────────────────────╮
│ Evaluation Agent                      │
│ AI-powered interview notebook grading │
╰───────────────────────────────────────╯
[14:03:13] INFO     Starting evaluation...                                      
                            Evaluation Configuration                            
┌─────────────┬────────────────────────────────────────────────────────────────┐
│ Candidate   │ test_set5_2wrong                                               │
│ DBC File    │ /Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agen… │
│ Rubric      │ /Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agen… │
│ Destination │ /Shared/ImportedFromDBC                                        │
│ Max Retries │ 3                                                              │
└─────────────┴────────────────────────────────────────────────────────────────┘

           INFO     DSPy LLM: databricks/databricks-claude-opus-4-6             
           INFO     ▶ Uploading DBC archive                                     
[14:03:14] ERROR    Failed to upload DBC: The parent folder                     
                    (/Shared/ImportedFromDBC) does not exist.                   
           ERROR    [Workflow] Failed: DBC upload failed: The parent folder     
                    (/Shared/ImportedFromDBC) does not exist.                   
⠇ Running evaluation workflow...


Workflow failed: DBC upload failed: The parent folder (/Shared/ImportedFromDBC) 
does not exist.
The workflow stopped at the first failing step.

Full logs: logs/evaluation_20260222_140313.log

- **set5_3wrong**: Evaluation did not succeed: ╭───────────────────────────────────────╮
│ Evaluation Agent                      │
│ AI-powered interview notebook grading │
╰───────────────────────────────────────╯
[14:03:17] INFO     Starting evaluation...                                      
                            Evaluation Configuration                            
┌─────────────┬────────────────────────────────────────────────────────────────┐
│ Candidate   │ test_set5_3wrong                                               │
│ DBC File    │ /Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agen… │
│ Rubric      │ /Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agen… │
│ Destination │ /Shared/ImportedFromDBC                                        │
│ Max Retries │ 3                                                              │
└─────────────┴────────────────────────────────────────────────────────────────┘

           INFO     DSPy LLM: databricks/databricks-claude-opus-4-6             
           INFO     ▶ Uploading DBC archive                                     
[14:03:18] ERROR    Failed to upload DBC: The parent folder                     
                    (/Shared/ImportedFromDBC) does not exist.                   
           ERROR    [Workflow] Failed: DBC upload failed: The parent folder     
                    (/Shared/ImportedFromDBC) does not exist.                   
⠧ Running evaluation workflow...


Workflow failed: DBC upload failed: The parent folder (/Shared/ImportedFromDBC) 
does not exist.
The workflow stopped at the first failing step.

Full logs: logs/evaluation_20260222_140317.log

- **set5_4wrong**: Evaluation did not succeed: ╭───────────────────────────────────────╮
│ Evaluation Agent                      │
│ AI-powered interview notebook grading │
╰───────────────────────────────────────╯
[14:03:20] INFO     Starting evaluation...                                      
                            Evaluation Configuration                            
┌─────────────┬────────────────────────────────────────────────────────────────┐
│ Candidate   │ test_set5_4wrong                                               │
│ DBC File    │ /Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agen… │
│ Rubric      │ /Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agen… │
│ Destination │ /Shared/ImportedFromDBC                                        │
│ Max Retries │ 3                                                              │
└─────────────┴────────────────────────────────────────────────────────────────┘

           INFO     DSPy LLM: databricks/databricks-claude-opus-4-6             
           INFO     ▶ Uploading DBC archive                                     
[14:03:22] ERROR    Failed to upload DBC: The parent folder                     
                    (/Shared/ImportedFromDBC) does not exist.                   
           ERROR    [Workflow] Failed: DBC upload failed: The parent folder     
                    (/Shared/ImportedFromDBC) does not exist.                   
⠧ Running evaluation workflow...


Workflow failed: DBC upload failed: The parent folder (/Shared/ImportedFromDBC) 
does not exist.
The workflow stopped at the first failing step.

Full logs: logs/evaluation_20260222_140320.log

- **set5_5wrong**: Evaluation did not succeed: ╭───────────────────────────────────────╮
│ Evaluation Agent                      │
│ AI-powered interview notebook grading │
╰───────────────────────────────────────╯
[14:03:24] INFO     Starting evaluation...                                      
                            Evaluation Configuration                            
┌─────────────┬────────────────────────────────────────────────────────────────┐
│ Candidate   │ test_set5_5wrong                                               │
│ DBC File    │ /Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agen… │
│ Rubric      │ /Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agen… │
│ Destination │ /Shared/ImportedFromDBC                                        │
│ Max Retries │ 3                                                              │
└─────────────┴────────────────────────────────────────────────────────────────┘

           INFO     DSPy LLM: databricks/databricks-claude-opus-4-6             
           INFO     ▶ Uploading DBC archive                                     
[14:03:26] ERROR    Failed to upload DBC: The parent folder                     
                    (/Shared/ImportedFromDBC) does not exist.                   
           ERROR    [Workflow] Failed: DBC upload failed: The parent folder     
                    (/Shared/ImportedFromDBC) does not exist.                   
⠧ Running evaluation workflow...


Workflow failed: DBC upload failed: The parent folder (/Shared/ImportedFromDBC) 
does not exist.
The workflow stopped at the first failing step.

Full logs: logs/evaluation_20260222_140324.log


### Fullcorrect Scoring
- **set1_fullcorrect**: Evaluation did not succeed: ╭───────────────────────────────────────╮
│ Evaluation Agent                      │
│ AI-powered interview notebook grading │
╰───────────────────────────────────────╯
[14:01:31] INFO     Starting evaluation...                                      
                            Evaluation Configuration                            
┌─────────────┬────────────────────────────────────────────────────────────────┐
│ Candidate   │ test_set1_fullcorrect                                          │
│ DBC File    │ /Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agen… │
│ Rubric      │ /Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agen… │
│ Destination │ /Shared/ImportedFromDBC                                        │
│ Max Retries │ 3                                                              │
└─────────────┴────────────────────────────────────────────────────────────────┘

           INFO     DSPy LLM: databricks/databricks-claude-opus-4-6             
           INFO     ▶ Uploading DBC archive                                     
[14:01:33] ERROR    Failed to upload DBC: The parent folder                     
                    (/Shared/ImportedFromDBC) does not exist.                   
           ERROR    [Workflow] Failed: DBC upload failed: The parent folder     
                    (/Shared/ImportedFromDBC) does not exist.                   
⠇ Running evaluation workflow...


Workflow failed: DBC upload failed: The parent folder (/Shared/ImportedFromDBC) 
does not exist.
The workflow stopped at the first failing step.

Full logs: logs/evaluation_20260222_140131.log

- **set2_fullcorrect**: Evaluation did not succeed: ╭───────────────────────────────────────╮
│ Evaluation Agent                      │
│ AI-powered interview notebook grading │
╰───────────────────────────────────────╯
[14:01:54] INFO     Starting evaluation...                                      
                            Evaluation Configuration                            
┌─────────────┬────────────────────────────────────────────────────────────────┐
│ Candidate   │ test_set2_fullcorrect                                          │
│ DBC File    │ /Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agen… │
│ Rubric      │ /Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agen… │
│ Destination │ /Shared/ImportedFromDBC                                        │
│ Max Retries │ 3                                                              │
└─────────────┴────────────────────────────────────────────────────────────────┘

           INFO     DSPy LLM: databricks/databricks-claude-opus-4-6             
           INFO     ▶ Uploading DBC archive                                     
[14:01:56] ERROR    Failed to upload DBC: The parent folder                     
                    (/Shared/ImportedFromDBC) does not exist.                   
           ERROR    [Workflow] Failed: DBC upload failed: The parent folder     
                    (/Shared/ImportedFromDBC) does not exist.                   
⠧ Running evaluation workflow...


Workflow failed: DBC upload failed: The parent folder (/Shared/ImportedFromDBC) 
does not exist.
The workflow stopped at the first failing step.

Full logs: logs/evaluation_20260222_140154.log

- **set3_fullcorrect**: Evaluation did not succeed: ╭───────────────────────────────────────╮
│ Evaluation Agent                      │
│ AI-powered interview notebook grading │
╰───────────────────────────────────────╯
[14:02:18] INFO     Starting evaluation...                                      
                            Evaluation Configuration                            
┌─────────────┬────────────────────────────────────────────────────────────────┐
│ Candidate   │ test_set3_fullcorrect                                          │
│ DBC File    │ /Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agen… │
│ Rubric      │ /Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agen… │
│ Destination │ /Shared/ImportedFromDBC                                        │
│ Max Retries │ 3                                                              │
└─────────────┴────────────────────────────────────────────────────────────────┘

           INFO     DSPy LLM: databricks/databricks-claude-opus-4-6             
           INFO     ▶ Uploading DBC archive                                     
[14:02:19] ERROR    Failed to upload DBC: The parent folder                     
                    (/Shared/ImportedFromDBC) does not exist.                   
           ERROR    [Workflow] Failed: DBC upload failed: The parent folder     
                    (/Shared/ImportedFromDBC) does not exist.                   
⠧ Running evaluation workflow...


Workflow failed: DBC upload failed: The parent folder (/Shared/ImportedFromDBC) 
does not exist.
The workflow stopped at the first failing step.

Full logs: logs/evaluation_20260222_140218.log

- **set4_fullcorrect**: Evaluation did not succeed: ╭───────────────────────────────────────╮
│ Evaluation Agent                      │
│ AI-powered interview notebook grading │
╰───────────────────────────────────────╯
[14:02:41] INFO     Starting evaluation...                                      
                            Evaluation Configuration                            
┌─────────────┬────────────────────────────────────────────────────────────────┐
│ Candidate   │ test_set4_fullcorrect                                          │
│ DBC File    │ /Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agen… │
│ Rubric      │ /Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agen… │
│ Destination │ /Shared/ImportedFromDBC                                        │
│ Max Retries │ 3                                                              │
└─────────────┴────────────────────────────────────────────────────────────────┘

           INFO     DSPy LLM: databricks/databricks-claude-opus-4-6             
           INFO     ▶ Uploading DBC archive                                     
[14:02:43] ERROR    Failed to upload DBC: The parent folder                     
                    (/Shared/ImportedFromDBC) does not exist.                   
           ERROR    [Workflow] Failed: DBC upload failed: The parent folder     
                    (/Shared/ImportedFromDBC) does not exist.                   
⠧ Running evaluation workflow...


Workflow failed: DBC upload failed: The parent folder (/Shared/ImportedFromDBC) 
does not exist.
The workflow stopped at the first failing step.

Full logs: logs/evaluation_20260222_140241.log

- **set5_fullcorrect**: Evaluation did not succeed: ╭───────────────────────────────────────╮
│ Evaluation Agent                      │
│ AI-powered interview notebook grading │
╰───────────────────────────────────────╯
[14:03:05] INFO     Starting evaluation...                                      
                            Evaluation Configuration                            
┌─────────────┬────────────────────────────────────────────────────────────────┐
│ Candidate   │ test_set5_fullcorrect                                          │
│ DBC File    │ /Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agen… │
│ Rubric      │ /Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agen… │
│ Destination │ /Shared/ImportedFromDBC                                        │
│ Max Retries │ 3                                                              │
└─────────────┴────────────────────────────────────────────────────────────────┘

           INFO     DSPy LLM: databricks/databricks-claude-opus-4-6             
           INFO     ▶ Uploading DBC archive                                     
[14:03:07] ERROR    Failed to upload DBC: The parent folder                     
                    (/Shared/ImportedFromDBC) does not exist.                   
           ERROR    [Workflow] Failed: DBC upload failed: The parent folder     
                    (/Shared/ImportedFromDBC) does not exist.                   
⠧ Running evaluation workflow...


Workflow failed: DBC upload failed: The parent folder (/Shared/ImportedFromDBC) 
does not exist.
The workflow stopped at the first failing step.

Full logs: logs/evaluation_20260222_140305.log


## Per-Section Performance Across All Sets

---

## Detailed Per-Set Analysis

### Set 1

**Rubric sections:** SQL, Python, Spark  

| Variant | Status | Final Score | SQL | Python | Spark | Issues Found | Missed Deductions | False Deductions |
|---------|--------|-------------|------|------|------|--------------|-------------------|------------------|
| fullcorrect | eval_failed | N/A | N/A | N/A | N/A | 1 | 0 | 0 |
| 1wrong | eval_failed | N/A | N/A | N/A | N/A | 1 | 0 | 0 |
| 2wrong | eval_failed | N/A | N/A | N/A | N/A | 1 | 0 | 0 |
| 3wrong | eval_failed | N/A | N/A | N/A | N/A | 1 | 0 | 0 |
| 4wrong | eval_failed | N/A | N/A | N/A | N/A | 1 | 0 | 0 |
| 5wrong | eval_failed | N/A | N/A | N/A | N/A | 1 | 0 | 0 |

### Set 2

**Rubric sections:** SQL, Python, Spark  

| Variant | Status | Final Score | SQL | Python | Spark | Issues Found | Missed Deductions | False Deductions |
|---------|--------|-------------|------|------|------|--------------|-------------------|------------------|
| fullcorrect | eval_failed | N/A | N/A | N/A | N/A | 1 | 0 | 0 |
| 1wrong | eval_failed | N/A | N/A | N/A | N/A | 1 | 0 | 0 |
| 2wrong | eval_failed | N/A | N/A | N/A | N/A | 1 | 0 | 0 |
| 3wrong | eval_failed | N/A | N/A | N/A | N/A | 1 | 0 | 0 |
| 4wrong | eval_failed | N/A | N/A | N/A | N/A | 1 | 0 | 0 |
| 5wrong | eval_failed | N/A | N/A | N/A | N/A | 1 | 0 | 0 |

### Set 3

**Rubric sections:** SQL, Python, Spark  

| Variant | Status | Final Score | SQL | Python | Spark | Issues Found | Missed Deductions | False Deductions |
|---------|--------|-------------|------|------|------|--------------|-------------------|------------------|
| fullcorrect | eval_failed | N/A | N/A | N/A | N/A | 1 | 0 | 0 |
| 1wrong | eval_failed | N/A | N/A | N/A | N/A | 1 | 0 | 0 |
| 2wrong | eval_failed | N/A | N/A | N/A | N/A | 1 | 0 | 0 |
| 3wrong | eval_failed | N/A | N/A | N/A | N/A | 1 | 0 | 0 |
| 4wrong | eval_failed | N/A | N/A | N/A | N/A | 1 | 0 | 0 |
| 5wrong | eval_failed | N/A | N/A | N/A | N/A | 1 | 0 | 0 |

### Set 4

**Rubric sections:** SQL, Python, Spark  

| Variant | Status | Final Score | SQL | Python | Spark | Issues Found | Missed Deductions | False Deductions |
|---------|--------|-------------|------|------|------|--------------|-------------------|------------------|
| fullcorrect | eval_failed | N/A | N/A | N/A | N/A | 1 | 0 | 0 |
| 1wrong | eval_failed | N/A | N/A | N/A | N/A | 1 | 0 | 0 |
| 2wrong | eval_failed | N/A | N/A | N/A | N/A | 1 | 0 | 0 |
| 3wrong | eval_failed | N/A | N/A | N/A | N/A | 1 | 0 | 0 |
| 4wrong | eval_failed | N/A | N/A | N/A | N/A | 1 | 0 | 0 |
| 5wrong | eval_failed | N/A | N/A | N/A | N/A | 1 | 0 | 0 |

### Set 5

**Rubric sections:** SQL, Python, Spark  

| Variant | Status | Final Score | SQL | Python | Spark | Issues Found | Missed Deductions | False Deductions |
|---------|--------|-------------|------|------|------|--------------|-------------------|------------------|
| fullcorrect | eval_failed | N/A | N/A | N/A | N/A | 1 | 0 | 0 |
| 1wrong | eval_failed | N/A | N/A | N/A | N/A | 1 | 0 | 0 |
| 2wrong | eval_failed | N/A | N/A | N/A | N/A | 1 | 0 | 0 |
| 3wrong | eval_failed | N/A | N/A | N/A | N/A | 1 | 0 | 0 |
| 4wrong | eval_failed | N/A | N/A | N/A | N/A | 1 | 0 | 0 |
| 5wrong | eval_failed | N/A | N/A | N/A | N/A | 1 | 0 | 0 |

---

## Recommendations

1. **Fix evaluation failures:** 30 evaluations failed to complete. Review error logs and ensure the pipeline is robust.
