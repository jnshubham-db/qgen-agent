# Evaluation Agent

AI-powered agent that evaluates candidate notebook submissions for Databricks live-coding interviews. It reads a candidate's `.dbc` archive from the Databricks workspace, grades each section (SQL, Python/Scala, Spark) against a rubric using an LLM, validates scores with a judge pass, and produces a weighted final score with detailed feedback.

## What This Agent Does

**Problem:** Manually grading live-coding interview notebooks is time-consuming, inconsistent across interviewers, and lacks structured feedback.

**Solution:** This agent automates the grading process:

1. **Uploads** a candidate's `.dbc` archive to a Databricks workspace
2. **Maps** notebooks to rubric sections (SQL, Python or Scala, Spark)
3. **Evaluates** each section in parallel using domain-specific LLM prompts
4. **Judges** each evaluation for fairness and accuracy, re-evaluating if the judge rejects it
5. **Summarizes** strengths and weaknesses across all sections
6. **Scores** with configurable weights (SQL 30%, Python/Scala 30%, Spark 40%)

The agent runs in two modes:
- **CLI** — standalone command-line tool for batch evaluation
- **App** — integrated into [livecoding-agent-app](../livecoding-agent-app) as a WebSocket-streaming backend, providing real-time progress updates to the UI

### Streaming

Every workflow node emits structured `AgentEvent` objects (node start/end, LLM thinking, evaluation results, judge verdicts) through an `EventEmitter` callback system. When run from the app, these events flow through a multiprocessing queue to a WebSocket, giving the frontend live visibility into each step of the evaluation.

## Project Structure

```
livecoding-agent-evaluation/
├── pyproject.toml                        # Package config, dependencies, CLI entrypoint
├── rubric/                               # Grading rubrics (one JSON per interview set)
│   ├── set_1.json ... set_6.json
│
├── src/evaluation_agent/
│   ├── __init__.py
│   ├── main.py                           # CLI entrypoint (Click): evaluate, test, validate-rubric, info
│   ├── config.py                         # Settings, DSPy + Databricks configuration
│   ├── logger.py                         # Rich console + file logging
│   │
│   ├── graph/                            # LangGraph workflow
│   │   ├── __init__.py                   # Public exports: run_agent, WorkflowError
│   │   ├── state.py                      # EvaluationState TypedDict, section merge logic
│   │   ├── workflow.py                   # Graph definition, conditional edges, _build_output
│   │   └── nodes.py                      # Node functions: upload, map, read, evaluate, summarize, score
│   │
│   ├── signatures/                       # DSPy signatures (LLM prompt definitions)
│   │   ├── sql.py                        # SQL evaluation prompt + I/O fields
│   │   ├── python.py                     # Python evaluation prompt
│   │   ├── scala.py                      # Scala evaluation prompt
│   │   ├── spark.py                      # Spark/Optimization evaluation prompt
│   │   ├── judge.py                      # Judge validation prompt
│   │   └── summary.py                    # Cross-section summary prompt
│   │
│   ├── modules/                          # DSPy modules (ChainOfThought wrappers)
│   │   └── evaluator.py                  # SectionEvaluator, EvaluationJudge, EvaluationSummarizer
│   │
│   ├── models/                           # Pydantic data models
│   │   ├── config.py                     # EvaluationConfig
│   │   ├── evaluation.py                 # RubricResultItem, SectionEvaluation, EvaluationOutput
│   │   └── rubric.py                     # Rubric, RubricSection, RubricItem (rubric JSON parser)
│   │
│   ├── streaming.py                      # EventEmitter, AgentEvent, EventType, NodeContext
│   └── dspy_streaming.py                 # StreamingChainOfThought, wrap_dspy_module
│
├── tests/
│   ├── run_evaluation_tests.py           # End-to-end test runner with result comparison
│   └── testData/
│       ├── dbc_exports/                  # 30 test DBC archives (5 sets x 6 variants)
│       └── notebooks/                    # Raw notebook files per set/variant
│
└── prompts/                              # Design documents
    ├── appPrompt.md
    └── initialPRD.md
```

### Key Modules

| Module | Purpose |
|--------|---------|
| `graph/workflow.py` | LangGraph workflow: parallel fan-out to section evaluators, error gating, fan-in to summarize |
| `graph/nodes.py` | Node functions that run each workflow step (upload, evaluate, judge, score) |
| `signatures/` | DSPy `Signature` classes defining LLM prompts — one per section type plus judge and summary |
| `modules/evaluator.py` | `SectionEvaluator(signature)` wraps any section signature into a `dspy.Module` |
| `streaming.py` | Event system: `EventEmitter` with callbacks, `NodeContext` for thread-local node tracking |
| `dspy_streaming.py` | `StreamingChainOfThought` wraps DSPy calls to emit LLM start/thinking/response/end events |
| `models/` | Pydantic models for config, rubric parsing, and evaluation output |

## Prerequisites

- **Python 3.11+**
- **[uv](https://docs.astral.sh/uv/)** package manager
- **Databricks workspace** with:
  - A Model Serving endpoint (default: `databricks-meta-llama-3-3-70b-instruct`)
  - Authentication configured (CLI profile, env vars, or `.env` file)

## Build and Run Locally

### 1. Install Dependencies

From the monorepo root:

```bash
uv sync
```

Or from this package directory:

```bash
cd livecoding-agent-evaluation
uv sync
```

### 2. Configure Environment

Create a `.env` file in the project root or `src/evaluation_agent/`:

```env
DATABRICKS_CONFIG_PROFILE=DEFAULT
DATABRICKS_API_KEY=<your-databricks-api-token>
DATABRICKS_API_BASE=https://adb-984752964297111.11.azuredatabricks.net/serving-endpoints
DATABRICKS_LLM_ENDPOINT=databricks/databricks-claude-opus-4-6
```

| Variable | Description |
|----------|-------------|
| `DATABRICKS_CONFIG_PROFILE` | Databricks CLI profile name for workspace SDK auth |
| `DATABRICKS_API_KEY` | API token for the Model Serving endpoint |
| `DATABRICKS_API_BASE` | Base URL of the Databricks serving endpoints |
| `DATABRICKS_LLM_ENDPOINT` | Model endpoint to use for evaluation (DSPy format: `databricks/<endpoint-name>`) |

### 3. Verify the Setup

```bash
# Test Databricks connection + LLM
uv run evaluate test

# Check current config
uv run evaluate info
```

### 4. Run the CLI

```bash
# Validate a rubric file
uv run evaluate validate-rubric rubric/set_1.json

# Run an evaluation
uv run evaluate evaluate \
  --dbc-file tests/testData/dbc_exports/set1_fullcorrect.dbc \
  --rubric rubric/set_1.json \
  --candidate "Jane Doe" \
  --dest-dir "/Workspace/Shared/Evaluations" \
  --output results/output.json

# With debug logging
uv run evaluate --debug evaluate \
  --dbc-file submission.dbc \
  --rubric rubric/set_2.json \
  --candidate "John Doe" \
  --verbose
```

### 5. Run via the App (WebSocket Streaming)

The evaluation agent integrates with [livecoding-agent-app](../livecoding-agent-app). From the monorepo root:

```bash
# Start the backend (FastAPI)
cd livecoding-agent-app
uv run uvicorn livecoding_agent_app.backend.app:app --port 8000 --reload

# In another terminal, start the frontend
bun run dev
```

Open `http://localhost:5173`, navigate to the Evaluation tab, upload a `.dbc` file, select a rubric set, and start the evaluation. The UI shows real-time progress as each workflow node executes.

### CLI Reference

```
evaluate [OPTIONS] COMMAND [ARGS]...
```

**Global options:**

| Option | Description |
|--------|-------------|
| `--version` | Show version |
| `--debug` | Enable debug logging (verbose console + full file log) |

**Commands:**

| Command | Description |
|---------|-------------|
| `evaluate` | Run a full evaluation against a rubric |
| `test` | Verify Databricks connection and LLM endpoint |
| `validate-rubric FILE` | Check that a rubric JSON file is valid |
| `info` | Display current configuration and environment |

**`evaluate` options:**

| Option | Short | Description | Default |
|--------|-------|-------------|---------|
| `--dbc-file` | `-f` | Path to the `.dbc` archive | *(required)* |
| `--rubric` | `-r` | Path to the rubric JSON | *(required)* |
| `--candidate` | `-n` | Candidate name | *(required)* |
| `--dest-dir` | `-d` | Databricks workspace path for DBC expansion | `/Shared/ImportedFromDBC` |
| `--max-retries` | | Max judge retry attempts per section | `3` |
| `--output` | `-o` | Output file path (JSON) | stdout |
| `--verbose` | `-v` | Enable verbose output | off |

## Workflow

```
Preparation (sequential):
    upload_dbc ─► map_notebooks ─► read_notebooks_and_rubric ─► FAN-OUT

Evaluation (parallel):
    run_sql_evaluation    ─► (evaluate ─► judge ─► retry?) ──┐
    run_python_evaluation ─► (evaluate ─► judge ─► retry?) ──┼─► check_eval_results
    run_scala_evaluation  ─► (evaluate ─► judge ─► retry?) ──┤        │
    run_spark_evaluation  ─► (evaluate ─► judge ─► retry?) ──┘   ┌────┴────┐
                                                                 ▼         ▼
                                                            summarize    fail ─► END
                                                                 │
                                                                 ▼
                                                          calculate_score ─► END
```

Only 3 branches run per evaluation — either Python or Scala, not both (determined by the rubric).

Each branch runs evaluate-then-judge in a loop: if the judge rejects the evaluation (scoring errors, rubric misalignment), the evaluator re-runs with the judge's feedback, up to `max_retries` attempts.

## Scoring

| Section | Weight |
|---------|--------|
| SQL | 30% |
| Python / Scala | 30% |
| Spark | 40% |

Per-question scores are clamped to `[0, MaxPoints]`. The final score is `ceil(sum(section_score * weight))`, capped at 100.
