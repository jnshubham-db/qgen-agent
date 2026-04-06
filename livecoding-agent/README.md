# LiveCoding Agent

AI-powered agent that generates Databricks live-coding interview notebooks for SQL, Python, and Spark. It creates realistic datasets, generates questions at configurable difficulty levels, validates all code on a Databricks cluster, and exports ready-to-use Databricks notebooks.

## How It Works

1. **Dataset Generation** — LLM generates a domain-specific schema and PySpark code to create tables
2. **Validation** — Dataset code is executed on Databricks to verify correctness (retries with auto-fix on failure)
3. **Parallel Question Generation** — SQL, Python, and Spark questions are generated in parallel using LangGraph fan-out
4. **Code Validation** — Each question's solution is validated on Databricks
5. **Export** — Outputs Databricks-compatible `.py` notebooks (questions + solutions)

## Prerequisites

- Python 3.11+
- [uv](https://docs.astral.sh/uv/) package manager
- Databricks workspace with a running cluster
- Databricks CLI profile or host/token credentials

## Setup

```bash
cd livecoding-agent
uv sync
```

Create a `.env` file in the project root or `src/livecoding_agent/`:

```env
DATABRICKS_CONFIG_PROFILE=DEFAULT
DATABRICKS_API_KEY=<your-databricks-api-token>
DATABRICKS_API_BASE=https://adb-984752964297111.11.azuredatabricks.net/serving-endpoints
DATABRICKS_LLM_ENDPOINT=databricks/databricks-claude-opus-4-6

# Optional (needed for code validation on a cluster)
DATABRICKS_CLUSTER_ID=0123-456789-abcdefgh
```

| Variable | Description |
|----------|-------------|
| `DATABRICKS_CONFIG_PROFILE` | Databricks CLI profile name for workspace SDK auth |
| `DATABRICKS_API_KEY` | API token for the Model Serving endpoint |
| `DATABRICKS_API_BASE` | Base URL of the Databricks serving endpoints |
| `DATABRICKS_LLM_ENDPOINT` | Model endpoint to use for generation (DSPy format: `databricks/<endpoint-name>`) |
| `DATABRICKS_CLUSTER_ID` | *(optional)* Cluster ID for validating generated code |

Run the one-time workspace setup:

```bash
uv run livecoding configure
```

This creates Unity Catalog resources, workspace folders, and validation jobs.

## Usage

### CLI

```bash
# Generate notebooks from config file
uv run livecoding generate --config sample_config.json

# Generate with inline options
uv run livecoding generate --domain ecommerce --sql-count 5 --python-count 3

# Test Databricks connection
uv run livecoding test

# Start FastAPI server
uv run livecoding serve --port 8000
```

### Python API

```python
from livecoding_agent import LiveCodingAgent, AgentConfig

agent = LiveCodingAgent(config)
result = agent.run({"output_dir": "./output"})
```

### Config File Format

```json
{
  "dataset": {
    "domain": "ecommerce",
    "description": "E-commerce platform with customers, orders, products"
  },
  "sql_questions": {
    "difficulties": [{"level": "easy"}, {"level": "medium"}, {"level": "hard"}]
  },
  "python_questions": {
    "difficulties": [{"level": "easy"}, {"level": "medium"}]
  },
  "spark_questions": {
    "difficulties": [{"level": "medium"}]
  }
}
```

## Running Tests

```bash
# Unit tests (no LLM needed)
uv run pytest tests/unit/ -v

# Integration tests (requires configured LLM)
uv run pytest tests/integration/ -v -m integration

# E2E tests
uv run pytest tests/e2e/ -v -m integration

# All with coverage
uv run pytest --cov=src/livecoding_agent --cov-report=html
```

## Project Structure

```
src/livecoding_agent/
├── main.py              # CLI (Click)
├── config.py            # Settings & DSPy configuration
├── server.py            # FastAPI server with SSE streaming
├── agent.py             # LiveCodingAgent wrapper
├── streaming.py         # Event emitter for real-time updates
├── dspy_streaming.py    # DSPy Chain-of-Thought streaming
├── logger.py            # Structured logging (Rich)
├── deploy.py            # Databricks App deployment
├── tool_config.py       # Workspace setup utilities
├── graph/               # LangGraph workflow
│   ├── workflow.py      # Graph definition & compilation
│   ├── nodes.py         # Node functions (generate, validate, fix)
│   └── state.py         # AgentState definition
├── models/              # Pydantic data models
├── modules/             # DSPy generation modules
├── signatures/          # DSPy signatures (LLM prompts)
├── notebook/            # Notebook exporter
└── tools/               # Databricks validation tools
```

## Tech Stack

- **DSPy** — LLM orchestration and structured outputs
- **LangGraph** — Workflow management with parallel execution
- **Databricks SDK** — Workspace and cluster integration
- **FastAPI** — REST API with SSE streaming
- **Click + Rich** — CLI interface
