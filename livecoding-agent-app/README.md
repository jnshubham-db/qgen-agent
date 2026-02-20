# LiveCoding Agent App

Full-stack web application for the LiveCoding Agent with React frontend and FastAPI backend.

## What It Does

- Modern web UI for generating interview notebooks
- Real-time progress updates via SSE streaming
- Visual workflow graph showing generation progress
- Execution history management
- Deploy as a Databricks App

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

# Deploy to Databricks Apps (uses same workspace path as validation/code)
livecoding app deploy --workspace-path /Workspace/app/QgenAgent

# Or run 'livecoding configure' and choose to deploy app interactively
```

## Project Structure

```
livecoding-agent-app/
├── src/livecoding_agent_app/
│   ├── __dist__/            # Built frontend assets
│   ├── backend/             # FastAPI backend
│   │   ├── app.py           # Main application
│   │   ├── router.py        # API routes
│   │   ├── models.py        # Request/response models
│   │   ├── agent_service.py # Agent execution
│   │   └── history_service.py
│   └── ui/                  # React frontend
│       ├── main.tsx
│       ├── routes/          # Page components
│       ├── components/      # UI components
│       └── hooks/           # Custom hooks
├── package.json
├── pyproject.toml
├── vite.config.ts
└── app.yml                  # Databricks Apps config
```

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Health check |
| `/generate` | POST | Generate notebooks |
| `/generate/stream` | POST | Generate with SSE streaming |
| `/history` | GET | List executions |
| `/history/{id}` | GET | Get execution details |

## Tech Stack

- **Backend**: FastAPI, Databricks SDK, Pydantic
- **Frontend**: React 19, TypeScript, Vite, TailwindCSS, Shadcn/UI, ReactFlow
- **Package Managers**: UV (Python), Bun (JavaScript)
