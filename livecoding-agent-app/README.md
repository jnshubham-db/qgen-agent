# LiveCoding Agent App

A full-stack web application for the LiveCoding Agent, providing a modern React UI for generating interview notebooks on Databricks.

## Features

- **Modern Web UI**: React-based interface with real-time workflow visualization
- **SSE Streaming**: Live progress updates during notebook generation
- **Workflow Graph**: Visual representation of the generation pipeline
- **History Management**: View and manage past generation executions
- **Databricks Apps**: Deploy as a managed Databricks App

## Tech Stack

### Backend
- **FastAPI**: High-performance REST API
- **SSE Streaming**: Server-Sent Events for real-time updates
- **Databricks SDK**: Unity Catalog and workspace integration
- **Pydantic**: Data validation and settings management

### Frontend
- **React 19**: Latest React with concurrent features
- **TypeScript**: Type-safe development
- **Vite**: Fast development and build tool
- **TailwindCSS 4**: Utility-first CSS framework
- **Shadcn/UI**: High-quality UI components
- **TanStack Router**: File-based routing
- **TanStack React Query**: Server state management
- **ReactFlow**: Workflow visualization

### Tooling
- **UV**: Fast Python package manager
- **Bun**: Fast JavaScript runtime and package manager
- **Orval**: OpenAPI client generation

## Quick Start

### Development Setup

```bash
# Install Python dependencies
uv sync

# Install JavaScript dependencies
bun install

# Generate initial OpenAPI schema and API client
bun run generate-api

# Start development servers (frontend + backend)
bun run dev:all
```

### Access Points

| Service | URL | Description |
|---------|-----|-------------|
| Frontend | http://localhost:5173 | React development server |
| Backend | http://localhost:8000 | FastAPI server |
| API Docs | http://localhost:8000/docs | OpenAPI documentation |

## Development Commands

### Frontend Commands

```bash
# Start frontend development server
bun run dev

# Build for production
bun run build

# Type checking
bun run typecheck

# Linting
bun run lint
```

### Backend Commands

```bash
# Start backend server
bun run dev:backend
# or
uv run uvicorn livecoding_agent_app.backend.app:app --reload

# Generate OpenAPI schema
bun run generate-schema

# Generate API client from schema
bun run generate-api
```

### Combined Commands

```bash
# Start both frontend and backend
bun run dev:all

# Build everything
bun run build
```

## Project Structure

```
livecoding-agent-app/
├── src/livecoding_agent_app/
│   ├── __init__.py
│   ├── _version.py              # Dynamic version from git
│   ├── __dist__/                # Built frontend assets
│   │   ├── index.html
│   │   └── assets/
│   │       ├── index-*.js
│   │       └── index-*.css
│   │
│   ├── backend/                 # FastAPI backend
│   │   ├── __init__.py
│   │   ├── app.py               # FastAPI application
│   │   ├── router.py            # API routes
│   │   ├── models.py            # Pydantic request/response models
│   │   ├── config.py            # Settings configuration
│   │   ├── dependencies.py      # FastAPI dependencies
│   │   ├── agent_service.py     # Agent execution service
│   │   ├── history_service.py   # Execution history management
│   │   ├── logger.py            # Logging utilities
│   │   └── utils.py             # Utility functions
│   │
│   └── ui/                      # React frontend
│       ├── main.tsx             # React entry point
│       ├── index.html           # HTML template
│       ├── routes/              # TanStack Router pages
│       │   ├── index.tsx        # Home page (generation form)
│       │   ├── monitor.tsx      # Generation monitoring
│       │   ├── history.tsx      # Execution history
│       │   └── settings.tsx     # Settings page
│       ├── components/          # React components
│       │   ├── config/          # Configuration form components
│       │   ├── layout/          # Layout components
│       │   ├── workflow/        # Workflow visualization
│       │   └── ui/              # Shadcn/UI components
│       ├── hooks/               # Custom React hooks
│       │   ├── useAgentStream.ts    # SSE streaming hook
│       │   └── useTheme.ts          # Theme management
│       ├── context/             # React context providers
│       ├── lib/                 # Utilities and API client
│       ├── styles/              # Global CSS
│       └── types/               # TypeScript definitions
│
├── pyproject.toml               # Python project config
├── package.json                 # Frontend dependencies
├── vite.config.ts               # Vite configuration
├── tsconfig.json                # TypeScript config
├── components.json              # Shadcn/UI config
├── app.yml                      # Databricks Apps config
└── databricks.yml               # Databricks Asset Bundle config
```

## API Endpoints

### Health Check

```http
GET /health
```

Returns server health status.

### Generate Notebooks

```http
POST /generate
Content-Type: application/json

{
  "dataset": {
    "dataset_description": "Generate an e-commerce dataset"
  },
  "sql_questions": {
    "difficulties": [{"level": "easy", "points": 10}]
  },
  "python_questions": {
    "difficulties": [{"level": "medium", "points": 25}]
  },
  "spark_questions": {
    "difficulties": [{"level": "medium", "points": 100}]
  }
}
```

### Generate with Streaming

```http
POST /generate/stream
Content-Type: application/json

{
  "dataset": {...},
  "sql_questions": {...},
  ...
}
```

Returns Server-Sent Events (SSE) stream with real-time updates:

```
event: node_status
data: {"node": "generate_dataset", "status": "running"}

event: thought
data: {"node": "generate_dataset", "content": "Creating tables..."}

event: node_status
data: {"node": "generate_dataset", "status": "completed"}

event: complete
data: {"execution_id": "exec-123", "status": "success"}
```

### Execution History

```http
GET /history
```

Returns list of past executions.

```http
GET /history/{execution_id}
```

Returns details of a specific execution.

```http
DELETE /history/{execution_id}
```

Deletes an execution from history.

## Frontend Routes

| Route | Component | Description |
|-------|-----------|-------------|
| `/` | `index.tsx` | Configuration form and generation trigger |
| `/monitor` | `monitor.tsx` | Real-time generation monitoring |
| `/history` | `history.tsx` | View past executions |
| `/settings` | `settings.tsx` | Application settings |

## Adding UI Components

The project uses Shadcn/UI for components. Add new components with:

```bash
# Add a single component
bunx shadcn@latest add button --yes

# Add multiple components
bunx shadcn@latest add card input label --yes

# Available components: https://ui.shadcn.com/docs/components
```

## Building for Production

### 1. Build Frontend

```bash
bun run build
```

This builds the React app and outputs to `src/livecoding_agent_app/__dist__/`.

### 2. Build Python Wheel

```bash
uv build --wheel
```

The wheel includes the built frontend assets in `__dist__/`.

## Databricks Apps Deployment

### Option 1: Via CLI (Recommended)

```bash
# During configure wizard
livecoding configure
# → Answer "Yes" to "Deploy as a Databricks App?"

# Or deploy separately
livecoding app deploy --volume-path /Volumes/catalog/schema/volume
```

### Option 2: Manual Deployment

1. **Prepare deployment files:**

   Create a folder with:
   ```
   whls/
   ├── livecoding_agent-*.whl
   ├── livecoding_agent_app-*.whl
   ├── requirements.txt
   └── app.yml
   ```

   `requirements.txt`:
   ```
   ./livecoding_agent-0.1.0-py3-none-any.whl
   ./livecoding_agent_app-0.1.0-py3-none-any.whl
   ```

   `app.yml`:
   ```yaml
   command: ["uvicorn", "livecoding_agent_app.backend.app:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "2"]
   ```

2. **Upload to Databricks Volume:**
   ```bash
   databricks fs cp -r ./whls/ dbfs:/Volumes/catalog/schema/volume/whls/
   ```

3. **Create and deploy the app:**
   ```python
   from databricks.sdk import WorkspaceClient
   from databricks.sdk.service.apps import App, AppDeployment

   w = WorkspaceClient()
   
   # Create app
   app = w.apps.create_and_wait(
       app=App(name="livecoding-agent"),
       no_compute=True
   )
   
   # Deploy
   deployment = w.apps.deploy_and_wait(
       app_name="livecoding-agent",
       app_deployment=AppDeployment(
           source_code_path="/Volumes/catalog/schema/volume/whls"
       )
   )
   
   # Start
   w.apps.start_and_wait(name="livecoding-agent")
   ```

### Option 3: Databricks Asset Bundles

```bash
# Configure bundle
databricks bundle init

# Deploy
databricks bundle deploy -p your-profile

# Run
databricks bundle run -p your-profile
```

## Environment Variables

### Backend Configuration

```bash
# Databricks authentication
DATABRICKS_CONFIG_PROFILE=your-profile
# or
DATABRICKS_HOST=https://your-workspace.cloud.databricks.com
DATABRICKS_TOKEN=your-token

# LLM endpoint
DATABRICKS_LLM_ENDPOINT=databricks-meta-llama-3-3-70b-instruct

# History storage (optional)
HISTORY_PATH=/Volumes/catalog/schema/volume/history
```

### Frontend Configuration

The frontend uses Vite environment variables:

```bash
# .env.development
VITE_API_URL=http://localhost:8000

# .env.production  
VITE_API_URL=/api
```

## Workflow Visualization

The app includes a ReactFlow-based workflow graph that shows:

- **Node Status**: pending, running, completed, failed
- **Real-time Updates**: Nodes update as the agent progresses
- **Thought Stream**: Shows LLM reasoning in real-time
- **Error Handling**: Failed nodes show error details

```
┌─────────────────────────────────────────────────────────────┐
│                                                             │
│   [Dataset] ──► [SQL] ──► [Python] ──► [Spark] ──► [Export] │
│      ✓           ●          ○           ○            ○      │
│                                                             │
│   ✓ = completed   ● = running   ○ = pending                 │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

## Troubleshooting

### Frontend not loading

1. Ensure frontend is built: `bun run build`
2. Check that `__dist__/` folder exists
3. Verify static file serving in FastAPI

### SSE streaming not working

1. Check CORS settings if running on different ports
2. Verify the `/generate/stream` endpoint returns `text/event-stream`
3. Check browser network tab for SSE connection

### API client out of sync

```bash
# Regenerate OpenAPI schema and client
bun run generate-api
```

### Databricks App not starting

1. Check app logs: `databricks apps logs livecoding-agent`
2. Verify whl files are uploaded to the volume
3. Check `app.yml` command is correct
4. Ensure serving endpoint access is configured

## License

Proprietary - Internal use only.
