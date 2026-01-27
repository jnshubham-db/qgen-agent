# LiveCoding Agent - Core Library

AI-powered agent that generates Databricks live-coding notebooks for SQL, Python, and Spark interview rounds.

## Features

- **Automated Question Generation**: Creates interview questions for SQL, Python, and Spark optimization
- **Dataset Generation**: Generates realistic datasets with joinable tables based on domain
- **Difficulty Levels**: Three levels (Easy, Medium, Hard) with customizable point values
- **Answer Generation with Hints**: Generates solutions with hints for interviewers
- **Databricks Validation**: Validates generated code on Databricks before export
- **Notebook Export**: Produces Databricks-compatible Python source notebooks
- **FastAPI Server**: REST API with SSE streaming for real-time progress updates
- **Databricks Apps**: Deploy as a managed Databricks App

## Tech Stack

- **DSPy**: LLM orchestration with ChainOfThought prompts
- **LangGraph**: Workflow orchestration with validation loops
- **Databricks SDK**: Model serving and code execution
- **FastAPI**: REST API with SSE streaming
- **Click**: CLI interface
- **Rich**: Beautiful terminal output

## Installation

### From Release (Recommended)

```bash
# Download whl from GitHub release
pip install livecoding_agent-*.whl

# Verify installation
livecoding --help
```

### Development Setup

```bash
# Using uv (recommended)
cd livecoding-agent
uv sync

# Verify installation
uv run livecoding --help
```

## Configuration

### Environment Variables

Set the following environment variables or create a `.env` file:

```bash
# Use Databricks CLI profile (recommended)
DATABRICKS_CONFIG_PROFILE=your-profile

# Or direct authentication
DATABRICKS_HOST=https://your-workspace.cloud.databricks.com
DATABRICKS_TOKEN=your-token

# LLM endpoint for generation
DATABRICKS_LLM_ENDPOINT=databricks-meta-llama-3-3-70b-instruct

# For validation (optional)
DATABRICKS_CLUSTER_ID=your-cluster-id
```

### Configuration File (tool_config.json)

Created automatically by `livecoding configure`:

```json
{
  "volume_base_path": "/Volumes/livecoding_agent/livecoding_agent/qgen_data",
  "workspace_base_path": "/Workspace/app/QgenAgent",
  "dataset_output_path": "/Volumes/livecoding_agent/livecoding_agent/qgen_data/datasets",
  "history_path": "/Volumes/livecoding_agent/livecoding_agent/qgen_data/history",
  "output_path": "/Workspace/app/QgenAgent/code",
  "validation_path": "/Workspace/app/QgenAgent/validation",
  "tools": [...]
}
```

---

## CLI Commands

### Global Options

```bash
livecoding [OPTIONS] COMMAND [ARGS]...

Options:
  --version      Show version and exit
  --debug        Enable debug mode with detailed logging
  --help         Show this message and exit
```

---

### `livecoding configure`

Interactive setup wizard for Databricks workspace.

```bash
livecoding configure [OPTIONS]
```

**Options:**

| Option | Description | Default |
|--------|-------------|---------|
| `-c, --config PATH` | Path to existing tool_config.json | - |
| `--save-config / --no-save-config` | Save tool_config.json locally | True |

**Interactive Steps:**

1. **Databricks Connection**: Select profile and test connection
2. **Unity Catalog Setup**: Configure catalog, schema, and volume
3. **Workspace Paths**: Set base paths for notebooks
4. **Validation Jobs**: Deploy validation notebooks and jobs
5. **Databricks App** (Optional): Deploy as a Databricks App

**Examples:**

```bash
# Full interactive setup
livecoding configure

# Use existing configuration (skip path prompts)
livecoding configure --config tool_config.json

# Setup without saving config file
livecoding configure --no-save-config
```

**What it creates:**

```
Unity Catalog:
├── {catalog}
│   └── {schema}
│       └── {volume}
│           ├── datasets/    # CSV files
│           └── history/     # Execution history

Workspace:
├── {workspace_base_path}/
│   ├── code/                # Generated notebooks
│   └── validation/          # Validation notebooks
│       ├── dataset_validation.py
│       ├── sql_validation.py
│       ├── python_validation.py
│       └── spark_validation.py

Jobs:
├── [LCA]Dataset_Validation_Job
├── [LCA]Sql_Validation_Job
├── [LCA]Python_Validation_Job
└── [LCA]Spark_Validation_Job
```

---

### `livecoding generate`

Generate interview notebooks.

```bash
livecoding generate [OPTIONS]
```

**Options:**

| Option | Description | Default |
|--------|-------------|---------|
| `-c, --config PATH` | Path to JSON configuration file | - |
| `-d, --dataset-description TEXT` | Free-form description of the dataset | "Generate an e-commerce dataset..." |
| `--sql-count INTEGER` | Number of SQL questions | 3 |
| `--python-count INTEGER` | Number of Python questions | 3 |
| `--spark-count INTEGER` | Number of Spark optimization questions | 1 |
| `-o, --output PATH` | Output directory for notebooks | ./output |
| `--dataset-output-path TEXT` | Databricks path for generated datasets | From config |
| `-v, --verbose` | Enable verbose output | False |

**Examples:**

```bash
# Generate with defaults
livecoding generate

# Generate with custom configuration
livecoding generate --config sample_config.json

# Generate with specific counts
livecoding generate --sql-count 5 --python-count 3 --spark-count 2

# Generate for specific domain
livecoding generate -d "Generate a financial trading dataset with orders and portfolios"

# Generate with custom output path
livecoding generate -o ./interview_notebooks

# Verbose mode for debugging
livecoding generate -v
```

---

### `livecoding serve`

Start the FastAPI server with SSE streaming.

```bash
livecoding serve [OPTIONS]
```

**Options:**

| Option | Description | Default |
|--------|-------------|---------|
| `-h, --host TEXT` | Host to bind the server to | 0.0.0.0 |
| `-p, --port INTEGER` | Port to listen on | 8000 |
| `--reload` | Enable auto-reload for development | False |

**Endpoints:**

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Health check |
| `/generate` | POST | Generate notebooks (returns immediately) |
| `/generate/stream` | POST | Generate notebooks with SSE streaming |
| `/docs` | GET | OpenAPI documentation |

**Examples:**

```bash
# Start server on default port
livecoding serve

# Start on custom port
livecoding serve --port 8080

# Development mode with auto-reload
livecoding serve --reload

# Bind to specific host
livecoding serve --host 127.0.0.1 --port 8000
```

---

### `livecoding test`

Test Databricks connection and configuration.

```bash
livecoding test [OPTIONS]
```

**Options:**

| Option | Description | Default |
|--------|-------------|---------|
| `--profile TEXT` | Databricks config profile name | DEFAULT |

**Examples:**

```bash
# Test with default profile
livecoding test

# Test specific profile
livecoding test --profile my-workspace
```

---

### `livecoding init`

Create a sample configuration file.

```bash
livecoding init [OPTIONS]
```

**Options:**

| Option | Description | Default |
|--------|-------------|---------|
| `-o, --output PATH` | Output path for config file | sample_config.json |
| `--force` | Overwrite existing file | False |

**Example:**

```bash
livecoding init -o my_config.json
```

---

### `livecoding validate-config`

Validate a configuration file.

```bash
livecoding validate-config CONFIG_FILE
```

**Example:**

```bash
livecoding validate-config sample_config.json
```

---

### `livecoding list-history`

List execution history.

```bash
livecoding list-history [OPTIONS]
```

**Options:**

| Option | Description | Default |
|--------|-------------|---------|
| `--limit INTEGER` | Number of recent executions to show | 10 |

---

### `livecoding app`

Manage Databricks App deployment.

```bash
livecoding app COMMAND [OPTIONS]
```

**Subcommands:**

#### `livecoding app deploy`

Deploy the LiveCoding Agent as a Databricks App.

```bash
livecoding app deploy [OPTIONS]
```

| Option | Description | Default |
|--------|-------------|---------|
| `--app-name TEXT` | Name for the Databricks App | livecoding-agent |
| `--volume-path TEXT` | Volume path for deployment files (required) | - |
| `--whl-dir PATH` | Directory containing whl files | Current dir / ./dist |
| `--no-start` | Don't start the app after deployment | False |

**Prerequisites:**
- Download both whl files from release
- Place them in current directory or `./dist/`

**Examples:**

```bash
# Deploy with whls in current directory
livecoding app deploy --volume-path /Volumes/my_catalog/my_schema/my_volume

# Deploy from specific directory
livecoding app deploy --volume-path /Volumes/... --whl-dir ./downloads

# Deploy without starting
livecoding app deploy --volume-path /Volumes/... --no-start
```

#### `livecoding app status`

Get the status of a deployed Databricks App.

```bash
livecoding app status [OPTIONS]
```

| Option | Description | Default |
|--------|-------------|---------|
| `--app-name TEXT` | Name of the Databricks App | livecoding-agent |

#### `livecoding app start`

Start a stopped Databricks App.

```bash
livecoding app start [OPTIONS]
```

| Option | Description | Default |
|--------|-------------|---------|
| `--app-name TEXT` | Name of the Databricks App | livecoding-agent |

#### `livecoding app stop`

Stop a running Databricks App.

```bash
livecoding app stop [OPTIONS]
```

| Option | Description | Default |
|--------|-------------|---------|
| `--app-name TEXT` | Name of the Databricks App | livecoding-agent |

#### `livecoding app delete`

Delete a Databricks App.

```bash
livecoding app delete [OPTIONS]
```

| Option | Description | Default |
|--------|-------------|---------|
| `--app-name TEXT` | Name of the Databricks App | livecoding-agent |
| `-y, --yes` | Skip confirmation prompt | False |

---

## Generation Configuration File

### Full Example

```json
{
  "dataset": {
    "dataset_description": "Generate an e-commerce dataset with customers, orders, products, and reviews",
    "output_path": "/Volumes/catalog/schema/volume/datasets"
  },
  "sql_questions": {
    "difficulties": [
      {"level": "easy", "points": 10},
      {"level": "easy", "points": 15},
      {"level": "medium", "points": 25},
      {"level": "medium", "points": 25},
      {"level": "hard", "points": 25}
    ]
  },
  "python_questions": {
    "difficulties": [
      {"level": "easy", "points": 25},
      {"level": "medium", "points": 25},
      {"level": "hard", "points": 50}
    ]
  },
  "spark_questions": {
    "difficulties": [
      {"level": "medium", "points": 100}
    ]
  },
  "output_dir_local": "./output",
  "output_dir_databricks": "/Workspace/app/QgenAgent/code"
}
```

### Difficulty Levels

**SQL Questions:**

| Level | Concepts |
|-------|----------|
| easy | GROUP BY, HAVING, Basic Joins, Basic Window Functions |
| medium | Deduplication, Complex Joins, Explode, Duplicate Handling |
| hard | LAG/LEAD, Multi-stage Aggregation, Data Correctness at Scale |

**Python Questions:**

| Level | Concepts |
|-------|----------|
| easy | Lists, Loops, Dictionaries, String Manipulation |
| medium | Hash Maps, Recursion, Custom Sorting, Data Cleaning |
| hard | Sliding Window, Stateful Logic, In-memory Aggregation |

**Spark Questions:**

| Level | Concepts |
|-------|----------|
| easy | Predicate Pushdown, Column Pruning, Schema on Read |
| medium | Join Strategy, UDF Elimination, Cache/Persist |
| hard | Skew Handling, Pre-Aggregation, Shuffle Reduction |

---

## Output Structure

```
output/
├── {domain}/
│   ├── 00_Dataset_Setup.py         # Dataset creation notebook
│   ├── 01_SQL.py                   # SQL questions
│   ├── 02_Python.py                # Python questions
│   ├── 03_Spark.py                 # Spark optimization questions
│   ├── questions_metadata.csv      # Question metadata
│   └── Solutions/
│       ├── 01_SQL_Solution.py      # SQL answers with hints
│       ├── 02_Python_Solution.py   # Python answers with hints
│       └── 03_Spark_Solution.py    # Spark answers with hints
```

---

## Workflow Architecture

The agent uses a LangGraph workflow with the following nodes:

```
start
  │
  ▼
generate_dataset ──► validate_dataset ──► [retry if failed]
  │
  ▼
generate_sql ──► validate_sql ──► [retry if failed]
  │
  ▼
generate_python ──► validate_python ──► [retry if failed]
  │
  ▼
generate_spark ──► validate_spark ──► [retry if failed]
  │
  ▼
export_notebooks
  │
  ▼
end
```

Each validation step runs the generated code on Databricks using serverless jobs.

---

## Development

### Running Tests

```bash
uv run pytest tests/ -v

# Skip integration tests
uv run pytest tests/ -v -m "not integration"

# With coverage
uv run pytest tests/ --cov=src/livecoding_agent
```

### Building

```bash
uv build --wheel
```

### Project Structure

```
livecoding-agent/
├── src/livecoding_agent/
│   ├── __init__.py
│   ├── main.py              # CLI entry point
│   ├── config.py            # Settings and DSPy configuration
│   ├── deploy.py            # Databricks Apps deployment
│   ├── tool_config.py       # Tool configuration loader
│   ├── server.py            # FastAPI server
│   ├── streaming.py         # SSE streaming utilities
│   ├── logger.py            # Logging utilities
│   ├── graph/               # LangGraph workflow
│   │   ├── workflow.py      # Main workflow definition
│   │   ├── nodes.py         # Workflow nodes
│   │   └── state.py         # State management
│   ├── models/              # Pydantic models
│   │   ├── config.py        # Configuration models
│   │   ├── dataset.py       # Dataset models
│   │   └── questions.py     # Question models
│   ├── modules/             # DSPy modules
│   │   ├── dataset_generator.py
│   │   ├── sql_generator.py
│   │   ├── python_generator.py
│   │   └── spark_generator.py
│   ├── signatures/          # DSPy signatures
│   │   ├── dataset.py
│   │   ├── sql.py
│   │   ├── python.py
│   │   └── spark.py
│   ├── notebook/            # Notebook export
│   │   └── exporter.py
│   └── tools/               # Databricks tools
│       └── databricks_validation.py
├── tests/
├── pyproject.toml
└── README.md
```
