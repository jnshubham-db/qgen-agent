# LiveCoding Agent

AI-powered interview notebook generator for Databricks. Automatically creates SQL, Python, and Spark interview notebooks with questions, solutions, and validation.

## What It Does

- **Generates Interview Questions**: SQL, Python, and Spark optimization questions at multiple difficulty levels
- **Creates Datasets**: Generates realistic datasets based on your domain description
- **Validates Code**: Runs all generated code on Databricks to ensure correctness
- **Exports Notebooks**: Produces Databricks-compatible Python source notebooks
- **Web UI**: Modern React interface for easy generation
- **Databricks Apps**: Deploy as a managed app for team-wide access

## Project Structure

```
LiveCodingAgent/
├── livecoding-agent/        # Core agent library (CLI + generation logic)
│   ├── DSPy modules         # LLM orchestration
│   ├── LangGraph workflow   # Multi-step generation pipeline
│   └── CLI commands         # livecoding configure, generate, etc.
│
├── livecoding-agent-app/    # Full-stack web application
│   ├── FastAPI backend      # REST API with SSE streaming
│   └── React frontend       # UI with workflow visualization
│
└── .github/workflows/       # CI/CD for building releases
```

## Quick Start

### Install from Release

```bash
# 1. Download both whl files from GitHub release
# 2. Install both packages
pip install livecoding_agent-*.whl livecoding_agent_app-*.whl

# 3. Run the interactive setup wizard
livecoding configure
```

### Development Setup

```bash
# Install uv
curl -LsSf https://astral.sh/uv/install.sh | sh

# Sync dependencies
uv sync

# Run CLI
uv run livecoding --help
```

### Building from Source

```bash
# From root directory, build both packages to dist/
uv build --wheel -o dist livecoding-agent
uv build --wheel -o dist livecoding-agent-app

# Install from local builds
pip install dist/livecoding_agent-*.whl dist/livecoding_agent_app-*.whl
```

## CLI Commands

| Command | Description |
|---------|-------------|
| `livecoding configure` | Interactive setup wizard (Databricks connection, Unity Catalog, app deployment) |
| `livecoding generate` | Generate interview notebooks |
| `livecoding serve` | Start the FastAPI server |
| `livecoding test` | Test Databricks connection |
| `livecoding app deploy` | Deploy as Databricks App (to workspace path) |
| `livecoding app status` | Check app status |
| `livecoding app start/stop` | Start or stop the app |

## Configuration

Create a `.env` file:

```bash
DATABRICKS_CONFIG_PROFILE=your-profile
DATABRICKS_LLM_ENDPOINT=databricks-meta-llama-3-3-70b-instruct
```

## Output

```
output/
├── 00_Dataset_Setup.py      # Dataset creation
├── 01_SQL.py                # SQL questions
├── 02_Python.py             # Python questions
├── 03_Spark.py              # Spark optimization
└── Solutions/
    ├── 01_SQL_Solution.py
    ├── 02_Python_Solution.py
    └── 03_Spark_Solution.py
```

## Documentation

- [livecoding-agent/README.md](livecoding-agent/README.md) - Core library details
- [livecoding-agent-app/README.md](livecoding-agent-app/README.md) - Web app details
