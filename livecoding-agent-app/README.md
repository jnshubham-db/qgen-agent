# LiveCoding Agent App

Full-stack web application for the LiveCoding Agent with a React frontend and FastAPI backend. Supports both notebook generation (coding agent) and candidate evaluation (evaluation agent) workflows.

## Features

- Real-time workflow visualization via WebSocket streaming and ReactFlow graphs
- Notebook generation with configurable SQL, Python, and Spark questions
- Candidate evaluation with rubric-based scoring and judge loops
- Execution history with DBC export and rubric downloads
- Rubric set management (CRUD)
- Deploy as a Databricks App with Databricks Asset Bundles

## Quick Start

```bash
# Install dependencies
uv sync
bun install

# Start both frontend and backend
bun run dev:all
```

**Access:**
- Frontend: http://localhost:5173
- Backend: http://localhost:8000
- API Docs: http://localhost:8000/docs

## Development Commands

```bash
# Frontend only
bun run dev

# Backend only
bun run dev:backend

# Both together
bun run dev:all

# Build frontend for production
bun run build
```

## Build & Deploy

```bash
# Build frontend
bun run build

# Build Python wheel (includes frontend)
uv build --wheel

# Deploy via Databricks Asset Bundles
databricks bundle deploy

# Or use the CLI
livecoding app deploy --workspace-path /Workspace/app/QgenAgent
```

## Project Structure

```
livecoding-agent-app/
├── src/livecoding_agent_app/
│   ├── __dist__/                  # Built frontend assets (Vite output)
│   ├── backend/
│   │   ├── app.py                 # FastAPI entry point, mounts routers + static UI
│   │   ├── config.py              # Environment-based config (APP_NAME, API_PREFIX)
│   │   ├── app_config.py          # App config from config.json (paths, settings)
│   │   ├── dependencies.py        # Databricks WorkspaceClient, shared helpers
│   │   ├── models.py              # Pydantic request/response models
│   │   ├── router.py              # Coding agent API routes
│   │   ├── agent_service.py       # Coding agent execution (multiprocessing + WebSocket)
│   │   ├── history_service.py     # Coding agent history (local JSON + Volume upload)
│   │   ├── eval_router.py         # Evaluation agent API routes
│   │   ├── eval_agent_service.py  # Evaluation agent execution
│   │   ├── eval_history_service.py# Evaluation history
│   │   ├── eval_models.py         # Evaluation Pydantic models
│   │   ├── rubric_service.py      # Rubric set CRUD (Databricks Workspace)
│   │   ├── logger.py              # Logging setup
│   │   └── utils.py               # SPA 404 handler
│   └── ui/
│       ├── main.tsx               # App entry point, routing, providers
│       ├── lib/utils.ts           # Shared utilities (cn, getWebSocketUrl, formatters)
│       ├── context/               # React contexts (Generation, Evaluation, Transition)
│       ├── hooks/                 # Custom hooks (useTheme)
│       ├── routes/                # Page components (home, monitor, history, settings)
│       │   └── eval/              # Evaluation pages
│       └── components/
│           ├── ui/                # Shadcn/UI primitives
│           ├── layout/            # AppLayout, Sidebar, PixelTransitionOverlay
│           ├── config/            # Coding agent config form
│           ├── eval-config/       # Evaluation config form
│           ├── workflow/          # ReactFlowGraph, LogPanel
│           └── eval-workflow/     # EvalReactFlowGraph, eval graph utils
├── package.json
├── pyproject.toml
├── vite.config.ts
├── tsconfig.json
├── config.json                    # Runtime app config (workspace/volume paths)
├── tool_config.json               # Databricks validation tool settings
├── app.yml                        # Databricks Apps runtime config
└── databricks.yml                 # Databricks Asset Bundle config
```

## API Endpoints

All endpoints are prefixed with `/api`.

### Coding Agent

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/version` | GET | App version |
| `/api/health` | GET | Health check (Databricks connectivity) |
| `/api/current-user` | GET | Current authenticated user (OBO) |
| `/api/agent/generate` | POST | Generate notebooks (non-streaming) |
| `/api/ws/agent/generate` | WebSocket | Generate with real-time streaming |
| `/api/agent/cancel` | POST | Cancel a running execution |
| `/api/agent/status` | GET | Check if an execution is running |
| `/api/history` | GET | List execution history (paginated) |
| `/api/history/{id}` | GET | Get execution details |
| `/api/history/{id}` | DELETE | Delete an execution record |
| `/api/history/{id}/rubric` | GET | Download rubric JSON |
| `/api/history/{id}/export-dbc` | GET | Export workspace folder as DBC |
| `/api/settings` | GET | Get app settings |
| `/api/config` | GET/PUT | Get or update app configuration |

### Evaluation Agent

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/eval/upload-dbc` | POST | Upload a DBC file for evaluation |
| `/api/ws/eval/generate` | WebSocket | Run evaluation with real-time streaming |
| `/api/eval/cancel` | POST | Cancel a running evaluation |
| `/api/eval/status` | GET | Check if an evaluation is running |
| `/api/eval/history` | GET | List evaluation history (paginated) |
| `/api/eval/history/{id}` | GET/DELETE | Get or delete evaluation record |
| `/api/eval/history/{id}/result` | PATCH | Edit evaluation result |
| `/api/eval/sets` | GET/POST | List or create rubric sets |
| `/api/eval/sets/{name}` | GET/PUT/DELETE | Get, update, or delete a rubric set |
| `/api/eval/config` | GET/PUT | Get or update evaluation config |

## Tech Stack

- **Backend**: FastAPI, Databricks SDK, Pydantic, uvicorn
- **Frontend**: React 19, TypeScript, Vite, TailwindCSS, Shadcn/UI, ReactFlow
- **Package Managers**: uv (Python), Bun (JavaScript)
- **Deployment**: Databricks Asset Bundles, Databricks Apps
