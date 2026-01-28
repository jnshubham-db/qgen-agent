# LiveCoding Agent - Core Library

AI-powered agent that generates Databricks interview notebooks for SQL, Python, and Spark.

## What It Does

- Generates interview questions with configurable difficulty levels
- Creates realistic datasets based on domain descriptions
- Validates all code on Databricks before export
- Exports Databricks-compatible Python notebooks
- Provides REST API with SSE streaming

## Installation

```bash
# From release
pip install livecoding_agent-*.whl

# Development
uv sync
uv run livecoding --help
```

## Configuration

Create a `.env` file:

```bash
DATABRICKS_CONFIG_PROFILE=your-profile
DATABRICKS_LLM_ENDPOINT=databricks-meta-llama-3-3-70b-instruct
```

## CLI Commands

### `livecoding configure`

Interactive setup wizard for Databricks workspace.

```bash
livecoding configure                          # Full interactive setup
livecoding configure --config tool_config.json  # Use existing config
```

Creates: Unity Catalog resources, workspace folders, validation jobs, and optionally deploys the Databricks App.

### `livecoding generate`

Generate interview notebooks.

```bash
livecoding generate                                    # Default settings
livecoding generate --config sample_config.json        # From config file
livecoding generate --sql-count 5 --python-count 3     # Custom counts
livecoding generate -d "Financial trading dataset"     # Custom domain
livecoding generate -o ./notebooks                     # Custom output
```

### `livecoding serve`

Start the FastAPI server.

```bash
livecoding serve                  # Default: 0.0.0.0:8000
livecoding serve --port 8080      # Custom port
livecoding serve --reload         # Development mode
```

### `livecoding test`

Test Databricks connection.

```bash
livecoding test
livecoding test --profile my-workspace
```

### `livecoding app`

Manage Databricks App deployment.

```bash
# Deploy to workspace path (same as validation/code)
livecoding app deploy --workspace-path /Workspace/app/QgenAgent

# App files go to {workspace_path}/app/
# - livecoding_agent-*.whl
# - livecoding_agent_app-*.whl
# - requirements.txt
# - app.yml

livecoding app status
livecoding app start
livecoding app stop
livecoding app delete
```

## Configuration File Example

```json
{
  "dataset": {
    "dataset_description": "E-commerce dataset with customers, orders, products"
  },
  "sql_questions": {
    "difficulties": [
      {"level": "easy", "points": 10},
      {"level": "medium", "points": 25},
      {"level": "hard", "points": 35}
    ]
  },
  "python_questions": {
    "difficulties": [
      {"level": "easy", "points": 15},
      {"level": "medium", "points": 25}
    ]
  },
  "spark_questions": {
    "difficulties": [
      {"level": "medium", "points": 100}
    ]
  }
}
```

## Project Structure

```
livecoding-agent/
├── src/livecoding_agent/
│   ├── main.py              # CLI entry point
│   ├── config.py            # Settings
│   ├── deploy.py            # Databricks Apps deployment
│   ├── tool_config.py       # Workspace configuration
│   ├── server.py            # FastAPI server
│   ├── graph/               # LangGraph workflow
│   │   ├── workflow.py
│   │   ├── nodes.py
│   │   └── state.py
│   ├── models/              # Pydantic models
│   ├── modules/             # DSPy generation modules
│   ├── signatures/          # DSPy signatures
│   └── tools/               # Databricks validation tools
├── tests/
└── pyproject.toml

# Databricks Workspace Structure (after configure)
{workspace_base_path}/
├── app/           # Databricks App deployment (whls, app.yml)
├── code/          # Generated notebooks
└── validation/    # Validation notebooks
```

## Tech Stack

- **DSPy**: LLM orchestration
- **LangGraph**: Workflow management
- **Databricks SDK**: Workspace integration
- **FastAPI**: REST API
- **Click + Rich**: CLI interface
