# LiveCoding Agent

AI-powered interview notebook generator for Databricks. Automatically creates SQL, Python, and Spark interview notebooks with questions, solutions, and validation.

## Overview

LiveCoding Agent is a complete solution for generating technical interview notebooks on Databricks:

- **Automated Question Generation**: Creates interview questions for SQL, Python, and Spark optimization
- **Dataset Generation**: Generates realistic datasets based on domain descriptions
- **Multi-level Difficulty**: Three difficulty levels with customizable point values
- **Solution Generation**: Creates answers with hints for interviewers
- **Databricks Validation**: Validates all generated code on Databricks before export
- **Web UI**: Modern React-based interface for easy notebook generation
- **Databricks Apps**: Deploy as a Databricks App for team-wide access

## Architecture

```
LiveCodingAgent/
├── livecoding-agent/        # Core agent library (CLI + API)
│   ├── DSPy modules         # LLM orchestration
│   ├── LangGraph workflow   # Multi-step generation pipeline
│   └── CLI commands         # livecoding configure, generate, etc.
│
├── livecoding-agent-app/    # Full-stack web application
│   ├── FastAPI backend      # REST API with SSE streaming
│   ├── React frontend       # Modern UI with workflow visualization
│   └── Databricks App       # Deploy to Databricks Apps
│
└── .github/workflows/       # CI/CD for building releases
```

## Quick Start

### Option 1: Install from Release (Recommended)

```bash
# 1. Download both whl files from the latest GitHub release
#    - livecoding_agent-X.Y.Z-py3-none-any.whl
#    - livecoding_agent_app-X.Y.Z-py3-none-any.whl

# 2. Install both packages
pip install livecoding_agent-*.whl livecoding_agent_app-*.whl

# 3. Run the interactive setup wizard
livecoding configure
```

The setup wizard will guide you through:
1. Databricks profile selection
2. Unity Catalog setup (catalog/schema/volume)
3. Workspace path configuration
4. Validation jobs deployment
5. (Optional) Databricks App deployment

### Option 2: Development Setup

```bash
# Clone the repository
git clone https://github.com/your-org/livecoding-agent.git
cd livecoding-agent

# Install uv (Python package manager)
curl -LsSf https://astral.sh/uv/install.sh | sh

# Sync the workspace
uv sync

# Run the CLI
uv run livecoding --help
```

## CLI Commands

### `livecoding configure`

Interactive setup wizard for Databricks workspace.

```bash
livecoding configure                    # Full interactive setup
livecoding configure --config tool_config.json  # Use existing config
```

**What it creates:**
- Unity Catalog: catalog, schema, volume for datasets and history
- Workspace folders: code/, validation/
- Validation jobs for SQL, Python, Spark
- (Optional) Databricks App deployment

### `livecoding generate`

Generate interview notebooks.

```bash
# Generate with default settings
livecoding generate

# Generate with custom configuration
livecoding generate --config sample_config.json

# Generate with specific counts
livecoding generate --sql-count 5 --python-count 3 --spark-count 1

# Generate for a specific domain
livecoding generate --dataset-description "Generate an e-commerce dataset"
```

**Options:**
| Option | Description | Default |
|--------|-------------|---------|
| `-c, --config` | Path to JSON configuration file | - |
| `-d, --dataset-description` | Free-form description of dataset | E-commerce |
| `--sql-count` | Number of SQL questions | 3 |
| `--python-count` | Number of Python questions | 3 |
| `--spark-count` | Number of Spark questions | 1 |
| `-o, --output` | Output directory | ./output |
| `--dataset-output-path` | Databricks path for datasets | Volume path |
| `-v, --verbose` | Enable verbose output | False |

### `livecoding serve`

Start the FastAPI server with SSE streaming.

```bash
livecoding serve                    # Default: 0.0.0.0:8000
livecoding serve --port 8080        # Custom port
livecoding serve --reload           # Development mode with auto-reload
```

### `livecoding test`

Test Databricks connection and configuration.

```bash
livecoding test
```

### `livecoding app`

Manage Databricks App deployment.

```bash
# Deploy the app
livecoding app deploy --volume-path /Volumes/catalog/schema/volume

# Check app status
livecoding app status --app-name livecoding-agent

# Start/stop the app
livecoding app start --app-name livecoding-agent
livecoding app stop --app-name livecoding-agent

# Delete the app
livecoding app delete --app-name livecoding-agent
```

## Configuration

### Environment Variables

Create a `.env` file or set these environment variables:

```bash
# Databricks authentication (use profile or token)
DATABRICKS_CONFIG_PROFILE=your-profile

# Or use direct authentication
DATABRICKS_HOST=https://your-workspace.cloud.databricks.com
DATABRICKS_TOKEN=your-token

# LLM endpoint for generation
DATABRICKS_LLM_ENDPOINT=databricks-meta-llama-3-3-70b-instruct
```

### Configuration File

Create a `sample_config.json`:

```json
{
  "dataset": {
    "dataset_description": "Generate an e-commerce dataset with customers, orders, and products"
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
  },
  "output_dir_local": "./output"
}
```

## Output Structure

```
output/
├── ecommerce/                      # Domain folder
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

## Difficulty Levels

### SQL Questions

| Level | Concepts |
|-------|----------|
| Easy | GROUP BY, HAVING, Basic Joins, Basic Window Functions |
| Medium | Deduplication, Complex Joins, Explode, Duplicate Handling |
| Hard | LAG/LEAD, Multi-stage Aggregation, Data Correctness at Scale |

### Python Questions

| Level | Concepts |
|-------|----------|
| Easy | Lists, Loops, Dictionaries, String Manipulation |
| Medium | Hash Maps, Recursion, Custom Sorting, Data Cleaning |
| Hard | Sliding Window, Stateful Logic, In-memory Aggregation |

### Spark Questions

| Level | Concepts |
|-------|----------|
| Easy | Predicate Pushdown, Column Pruning, Schema on Read |
| Medium | Join Strategy, UDF Elimination, Cache/Persist |
| Hard | Skew Handling, Pre-Aggregation, Shuffle Reduction |

## Databricks Apps Deployment

Deploy the agent as a Databricks App for team-wide access:

```bash
# During configure wizard (interactive)
livecoding configure
# → Answer "Yes" to "Deploy as a Databricks App?"

# Or deploy separately
livecoding app deploy --volume-path /Volumes/catalog/schema/volume
```

**Requirements:**
- Both whl files in current directory or `./dist/`
- Databricks workspace with Apps enabled
- Volume for storing deployment files

**What gets deployed:**
```
/Volumes/{catalog}/{schema}/{volume}/whls/
├── livecoding_agent-X.Y.Z.whl
├── livecoding_agent_app-X.Y.Z.whl
├── requirements.txt
└── app.yml
```

## Development

### Building from Source

```bash
# Build livecoding-agent
cd livecoding-agent
uv build --wheel

# Build livecoding-agent-app (includes frontend)
cd ../livecoding-agent-app
bun install
bun run build
uv build --wheel
```

### Running Tests

```bash
cd livecoding-agent
uv run pytest tests/ -v
```

### Project Structure

See individual README files:
- [livecoding-agent/README.md](livecoding-agent/README.md) - Core agent library
- [livecoding-agent-app/README.md](livecoding-agent-app/README.md) - Web application

## Tech Stack

- **Python**: DSPy, LangGraph, FastAPI, Databricks SDK
- **Frontend**: React 19, TypeScript, Vite, TailwindCSS, Shadcn/UI
- **Package Management**: UV (Python), Bun (JavaScript)
- **Deployment**: Databricks Apps

## License

Proprietary - Internal use only.
