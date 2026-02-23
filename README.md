# LiveCoding Agent

AI-powered interview notebook generator and evaluator for Databricks. Automatically creates SQL, Python, and Spark interview notebooks with questions, solutions, and validation — then evaluates candidate submissions against rubrics.

## What It Does

- **Generates Interview Questions**: SQL, Python, and Spark optimization questions at multiple difficulty levels
- **Creates Datasets**: Generates realistic datasets based on your domain description
- **Validates Code**: Runs all generated code on Databricks to ensure correctness
- **Exports Notebooks**: Produces Databricks-compatible Python source notebooks
- **Evaluates Submissions**: Scores candidate notebooks against rubric criteria with LLM-powered judging
- **Web UI**: Modern React interface with real-time workflow visualization
- **Databricks Apps**: Deploy as a managed app for team-wide access

## Project Structure

```
LiveCodingAgent/
├── livecoding-agent/             # Core Q-gen agent (CLI + generation logic)
│   ├── DSPy modules              # LLM orchestration
│   ├── LangGraph workflow        # Multi-step generation pipeline
│   └── CLI commands              # livecoding configure, generate, etc.
│
├── livecoding-agent-evaluation/  # Evaluation agent (notebook scoring)
│   ├── LangGraph workflow        # Parallel section evaluation
│   └── Rubric-based judging      # Structured grading with retries
│
├── livecoding-agent-app/         # Full-stack web application
│   ├── FastAPI backend           # REST API + WebSocket streaming
│   └── React frontend            # UI with workflow graphs, history, PDF export
│
├── build.sh                      # Full build script (all packages + configure)
└── pyproject.toml                # uv workspace root
```

## Prerequisites

- **Python** >= 3.11
- **[uv](https://docs.astral.sh/uv/)** — Python package manager
- **Node.js** >= 18 and **npm** (or **bun**) — for the frontend
- **Databricks CLI** profile configured (or `DATABRICKS_HOST` / `DATABRICKS_TOKEN` env vars)

## Local Development

### 1. Clone and install dependencies

```bash
git clone <repo-url> && cd LiveCodingAgent

# Install uv if you don't have it
curl -LsSf https://astral.sh/uv/install.sh | sh

# Sync all Python workspace packages
uv sync

# Install frontend dependencies
cd livecoding-agent-app && npm install && cd ..
```

### 2. Run the app locally (two terminals)

**Terminal 1 — Backend (FastAPI with hot reload):**

```bash
uv run --package livecoding-agent-app uvicorn livecoding_agent_app.backend.app:app --reload --port 8000
```

**Terminal 2 — Frontend (Vite dev server):**

```bash
cd livecoding-agent-app && npm run dev
```

The frontend runs on `http://localhost:5173` and proxies API calls to the backend on port 8000.

### 3. Run the CLI directly

```bash
# Show available commands
uv run --package livecoding-agent livecoding --help

# Test Databricks connection
uv run --package livecoding-agent livecoding test

# Configure workspace (creates folders, deploys app)
uv run --package livecoding-agent livecoding configure

# Generate notebooks via CLI
uv run --package livecoding-agent livecoding generate --domain ecommerce
```

### 4. Build the frontend (production bundle)

```bash
cd livecoding-agent-app && npm run build
```

This outputs the built assets to `src/livecoding_agent_app/__dist__/`, which the FastAPI backend serves in production.

## Building from Source

### Full build (all packages)

```bash
./build.sh
```

This runs all 5 steps: build `livecoding-agent` whl, build `evaluation-agent` whl, build frontend, build `livecoding-agent-app` whl, and run `livecoding configure`.

### Build individual packages

```bash
# Q-gen agent
cd livecoding-agent && uv build

# Evaluation agent
cd livecoding-agent-evaluation && uv build

# Frontend + App (build frontend first, then package)
cd livecoding-agent-app && npm run build && uv build
```

### Install from local builds

```bash
pip install livecoding-agent/dist/livecoding_agent-*.whl \
            livecoding-agent-evaluation/dist/evaluation_agent-*.whl \
            livecoding-agent-app/dist/livecoding_agent_app-*.whl
```

## Configuration

Create a `.env` file at the root:

```bash
DATABRICKS_CONFIG_PROFILE=your-profile
DATABRICKS_LLM_ENDPOINT=databricks-meta-llama-3-3-70b-instruct
```

Or set environment variables directly:

```bash
export DATABRICKS_HOST=https://your-workspace.databricks.com
export DATABRICKS_TOKEN=dapi...
export DATABRICKS_LLM_ENDPOINT=databricks-meta-llama-3-3-70b-instruct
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

## Output

```
output/
├── 00_Dataset_Setup.py         # Dataset creation
├── 01_SQL.py                   # SQL questions
├── 02_Python.py                # Python questions
├── 03_Spark.py                 # Spark optimization
├── ecommerce_rubric.json       # Grading rubric
└── Solutions/
    ├── 01_SQL_Solution.py
    ├── 02_Python_Solution.py
    └── 03_Spark_Solution.py
```

## Documentation

- [livecoding-agent/README.md](livecoding-agent/README.md) — Core Q-gen agent details
- [livecoding-agent-app/README.md](livecoding-agent-app/README.md) — Web app details
- [livecoding-agent-evaluation/README.md](livecoding-agent-evaluation/README.md) — Evaluation agent details
