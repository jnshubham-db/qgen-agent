"""FastAPI server for LiveCoding Agent with SSE streaming.

This module provides a REST API server that:
1. Exposes an endpoint to run the agent
2. Streams all events (node status, CoT reasoning, progress) via SSE
3. Keeps Databricks validation tools working

Usage:
    # Run the server
    uvicorn livecoding_agent.server:app --reload
    
    # Or via CLI
    livecoding serve --port 8000
"""

import asyncio
import json
import logging
import uuid
from contextlib import asynccontextmanager
from queue import Queue, Empty
from threading import Thread
from typing import AsyncGenerator, Optional

# Suppress noisy logs from mlflow/alembic (loaded by dspy)
logging.getLogger("mlflow").setLevel(logging.WARNING)
logging.getLogger("alembic").setLevel(logging.WARNING)

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from .config import configure_dspy, get_configured_llm_endpoint, get_workspace_client
from .graph.workflow import run_agent
from .models import AgentConfig, AgentOutput
from .streaming import AgentEvent, EventEmitter, EventType, reset_emitter


# =============================================================================
# Request/Response Models
# =============================================================================


class GenerateRequest(BaseModel):
    """Request to generate interview notebooks."""
    
    config: dict = Field(
        default_factory=dict,
        description="Agent configuration (dataset, questions, etc.)",
    )
    output_dir: str = Field(
        default="./output",
        description="Local directory to write generated notebooks",
    )
    output_dir_databricks: str = Field(
        default="",
        description="Databricks workspace path to upload notebooks (optional)",
    )


class GenerateResponse(BaseModel):
    """Response from non-streaming generate endpoint."""
    
    success: bool
    notebooks: list[str]
    sections: dict
    error: Optional[str] = None


class HealthResponse(BaseModel):
    """Health check response."""
    
    status: str
    version: str = "0.1.0"
    databricks_connected: bool = False


# =============================================================================
# SSE Event Queue
# =============================================================================


class SSEEventQueue:
    """Thread-safe queue for SSE events.
    
    This bridges the synchronous agent execution with async SSE streaming.
    """
    
    def __init__(self):
        self._queue: Queue[Optional[AgentEvent]] = Queue()
        self._closed = False
    
    def put(self, event: AgentEvent) -> None:
        """Add an event to the queue."""
        if not self._closed:
            self._queue.put(event)
    
    def close(self) -> None:
        """Signal that no more events will be added."""
        self._closed = True
        self._queue.put(None)  # Sentinel to unblock get()
    
    async def get_async(self, timeout: float = 0.1) -> Optional[AgentEvent]:
        """Get an event from the queue asynchronously."""
        try:
            return self._queue.get_nowait()
        except Empty:
            await asyncio.sleep(timeout)
            try:
                return self._queue.get_nowait()
            except Empty:
                return None
    
    @property
    def is_closed(self) -> bool:
        return self._closed


# =============================================================================
# Agent Runner
# =============================================================================


def run_agent_with_events(
    config: dict,
    output_dir: str,
    output_dir_databricks: str,
    event_queue: SSEEventQueue,
) -> None:
    """Run the agent in a background thread, pushing events to the queue.
    
    Args:
        config: Agent configuration dict
        output_dir: Local output directory for notebooks
        output_dir_databricks: Databricks workspace path to upload notebooks
        event_queue: Queue to push events to
    """
    try:
        # IMPORTANT: Set up emitter FIRST so all events are captured
        emitter = reset_emitter()
        emitter.add_callback(event_queue.put)
        
        # Configure DSPy (after emitter is ready)
        configure_dspy()
        llm_endpoint = get_configured_llm_endpoint()
        
        # Create agent config
        agent_config = AgentConfig(**config) if config else AgentConfig()
        
        # Emit workflow start
        config_summary = {
            "domain": config.get("dataset", {}).get("domain", "unknown"),
            "sql_questions": len(config.get("sql_questions", {}).get("difficulties", [])),
            "python_questions": len(config.get("python_questions", {}).get("difficulties", [])),
            "spark_questions": len(config.get("spark_questions", {}).get("difficulties", [])),
        }
        emitter.emit_workflow_start(config_summary)
        
        # Emit LLM endpoint as first status event (now that emitter is connected)
        emitter.emit_status(f"LLM: {llm_endpoint}", level="info")
        
        # Run the agent
        result: AgentOutput = run_agent(
            agent_config,
            output_dir=output_dir,
            output_dir_databricks=output_dir_databricks,
        )
        
        # Track which sections were fixed after retry
        # Note: section_complete events are already emitted by the consolidate node
        # during workflow execution, so we don't emit them again here
        sections_fixed = []
        for section_name, section_output in [
            ("SQL", result.sql_output),
            ("Python", result.python_output),
            ("Spark", result.spark_output),
        ]:
            if section_output.validation_passed and section_output.retry_count > 0:
                sections_fixed.append(section_name)
        
        # Build workspace folder URL
        workspace_folder_url = None
        if output_dir_databricks:
            try:
                from .config import get_workspace_client
                ws_client = get_workspace_client()
                host = ws_client.config.host.rstrip("/") if ws_client.config.host else ""
                domain = result.dataset_schema.domain if result.dataset_schema else "default"
                workspace_path = f"{output_dir_databricks.rstrip('/')}/{domain}"
                workspace_folder_url = f"{host}/#workspace{workspace_path}" if host else None
            except Exception:
                pass
        
        # Emit workflow end with enhanced info
        emitter.emit_workflow_end(
            result.success,
            [nb.filename for nb in result.notebooks],
            workspace_folder_url=workspace_folder_url,
            sections_fixed=sections_fixed if sections_fixed else None,
        )
        
    except Exception as e:
        # Emit error event
        emitter = reset_emitter()
        emitter.add_callback(event_queue.put)
        emitter.emit_workflow_error(str(e))
    
    finally:
        event_queue.close()


# =============================================================================
# FastAPI Application
# =============================================================================


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler."""
    # Startup
    print("LiveCoding Agent Server starting...")
    yield
    # Shutdown
    print("LiveCoding Agent Server shutting down...")


app = FastAPI(
    title="LiveCoding Agent API",
    description="AI-powered agent that generates Databricks live-coding notebooks",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS middleware for frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    """Health check endpoint."""
    databricks_connected = False
    try:
        client = get_workspace_client()
        client.current_user.me()
        databricks_connected = True
    except Exception:
        pass
    
    return HealthResponse(
        status="healthy",
        databricks_connected=databricks_connected,
    )


@app.post("/generate", response_model=GenerateResponse)
async def generate_notebooks(request: GenerateRequest) -> GenerateResponse:
    """Generate interview notebooks (non-streaming).
    
    Use /generate/stream for SSE streaming of events.
    """
    try:
        configure_dspy()
        agent_config = AgentConfig(**request.config) if request.config else AgentConfig()
        result = run_agent(
            agent_config,
            output_dir=request.output_dir,
            output_dir_databricks=request.output_dir_databricks,
        )
        
        return GenerateResponse(
            success=result.success,
            notebooks=[nb.filename for nb in result.notebooks],
            sections={
                "sql": {
                    "passed": result.sql_output.validation_passed,
                    "questions": len(result.sql_output.questions),
                    "retries": result.sql_output.retry_count,
                },
                "python": {
                    "passed": result.python_output.validation_passed,
                    "questions": len(result.python_output.questions),
                    "retries": result.python_output.retry_count,
                },
                "spark": {
                    "passed": result.spark_output.validation_passed,
                    "questions": len(result.spark_output.questions),
                    "retries": result.spark_output.retry_count,
                },
            },
        )
    except Exception as e:
        return GenerateResponse(
            success=False,
            notebooks=[],
            sections={},
            error=str(e),
        )


async def sse_event_generator(
    config: dict,
    output_dir: str,
    output_dir_databricks: str = "",
) -> AsyncGenerator[str, None]:
    """Generate SSE events from agent execution.
    
    Yields SSE-formatted events as the agent runs.
    """
    # Create event queue
    event_queue = SSEEventQueue()
    
    # Start agent in background thread
    agent_thread = Thread(
        target=run_agent_with_events,
        args=(config, output_dir, output_dir_databricks, event_queue),
        daemon=True,
    )
    agent_thread.start()
    
    # Stream events as SSE
    try:
        while not event_queue.is_closed or not event_queue._queue.empty():
            event = await event_queue.get_async(timeout=0.05)
            
            if event is None:
                if event_queue.is_closed:
                    break
                continue
            
            # Format as SSE
            # SSE format: "event: <type>\ndata: <json>\n\n"
            sse_data = json.dumps(event.to_dict())
            yield f"event: {event.event_type.value}\ndata: {sse_data}\n\n"
    
    finally:
        # Ensure thread completes
        agent_thread.join(timeout=5.0)


@app.post("/generate/stream")
async def generate_notebooks_stream(request: GenerateRequest) -> StreamingResponse:
    """Generate interview notebooks with SSE streaming.
    
    Returns a stream of Server-Sent Events (SSE) with agent progress:
    - workflow_start: When generation begins
    - node_start/end: When each workflow node executes
    - llm_thinking: Chain-of-thought reasoning from the LLM
    - question_generated: When each question is generated
    - validation_result: When code validation completes
    - section_complete: When SQL/Python/Spark sections complete
    - notebook_generated: When notebooks are written
    - workflow_end: When generation completes
    
    Example usage with JavaScript:
        const eventSource = new EventSource('/generate/stream', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ config: { dataset: { domain: 'ecommerce' } } })
        });
        
        eventSource.onmessage = (event) => {
            const data = JSON.parse(event.data);
            console.log(data.event_type, data.content);
        };
    
    Note: For POST SSE, you may need to use fetch() with ReadableStream:
        const response = await fetch('/generate/stream', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(request)
        });
        const reader = response.body.getReader();
        // ... read stream
    """
    return StreamingResponse(
        sse_event_generator(request.config, request.output_dir, request.output_dir_databricks),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",  # Disable nginx buffering
        },
    )


@app.get("/config/sample")
async def get_sample_config() -> dict:
    """Get a sample configuration for the agent."""
    return {
        "dataset": {
            "input_type": "description",
            "domain": "ecommerce",
            "description": "E-commerce platform with orders and customers",
        },
        "sql_questions": {
            "difficulties": [
                {"level": "easy", "points": 10},
                {"level": "medium", "points": 25},
            ]
        },
        "python_questions": {
            "difficulties": [
                {"level": "easy", "points": 25},
                {"level": "hard", "points": 50},
            ]
        },
        "spark_questions": {
            "difficulties": [
                {"level": "medium", "points": 100},
            ]
        },
        "output_dir_local": "./output",
        "output_dir_databricks": "/Workspace/Shared/livecoding_agent/output",
    }


# =============================================================================
# CLI Integration
# =============================================================================


def run_server(
    host: str = "0.0.0.0",
    port: int = 8000,
    reload: bool = False,
) -> None:
    """Run the FastAPI server.
    
    Args:
        host: Host to bind to
        port: Port to listen on
        reload: Enable auto-reload for development
    """
    import uvicorn
    uvicorn.run(
        "livecoding_agent.server:app",
        host=host,
        port=port,
        reload=reload,
    )
