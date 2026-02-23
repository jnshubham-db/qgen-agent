# Evaluation Agent

AI-powered agent for evaluating candidate answers in Databricks live-coding interviews.

## Quick Start

```bash
# Install dependencies
uv sync

# Test Databricks connection and LLM endpoint
uv run evaluate test

# Validate a rubric file
uv run evaluate validate-rubric rubric/set_1.json

# Show current configuration and environment
uv run evaluate info
```

## Running an Evaluation

```bash
# Basic evaluation
uv run evaluate evaluate \
  --dbc-file submission.dbc \
  --rubric rubric/set_1.json \
  --candidate "John Doe"

# With custom workspace destination and output file
uv run evaluate evaluate \
  --dbc-file sample/Set.dbc \
  --rubric rubric/set_2.json \
  --candidate "John Doe" \
  --dest-dir "/Workspace/Shared/Evaluations" \
  --output results/results.json

# With verbose logging and custom retry count
uv run evaluate evaluate \
  --dbc-file submission.dbc \
  --rubric rubric/set_1.json \
  --candidate "John Doe" \
  --dest-dir "/Shared/CandidateSubmissions" \
  --max-retries 5 \
  --output results.json \
  --verbose
```

### CLI Options

| Option | Short | Description | Default |
|--------|-------|-------------|---------|
| `--dbc-file` | `-f` | Path to the .dbc archive file | *(required)* |
| `--rubric` | `-r` | Path to the rubric JSON file | *(required)* |
| `--candidate` | `-n` | Candidate name | *(required)* |
| `--dest-dir` | `-d` | Databricks workspace path for DBC expansion | `/Shared/ImportedFromDBC` |
| `--max-retries` | | Max judge re-evaluation attempts per section | `3` |
| `--output` | `-o` | Output file path for evaluation JSON | stdout |
| `--verbose` | `-v` | Enable verbose logging | off |

## Architecture

Built with:
- **DSPy** for prompt engineering with typed signatures
- **LangGraph** for workflow orchestration with parallel execution
- **Pydantic** for data validation
- **Databricks SDK** for workspace integration
- **Click + Rich** for CLI

## Workflow

```
upload_dbc → map_notebooks → read_notebooks_and_rubric
    → [parallel] evaluate_sql, evaluate_python/scala, evaluate_spark
    → summarize → calculate_score → output
```

Each evaluation branch runs: **evaluate → judge → (re-evaluate if invalid, up to 3x)**.

## Scoring

- SQL: 30% weight
- Python/Scala: 30% weight
- Spark: 40% weight
- Per-question scores capped at MaxPoints; section percentage capped at 100% for final score
