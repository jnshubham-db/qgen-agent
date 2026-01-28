"""API router for Q-gen Agent.

This module provides REST API endpoints for:
- Agent generation (streaming and non-streaming)
- Execution history
- Settings management (read-only from config.json)
- Health checks
"""

from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException, Query
from sse_starlette.sse import EventSourceResponse

from databricks.sdk import WorkspaceClient
from databricks.sdk.service.iam import User as UserOut

from .agent_service import (
    cancel_execution,
    generate_mock_streaming_no_db,
    generate_with_streaming_no_db,
    get_running_execution_id,
)
from .app_config import get_app_config
from .config import conf
from .dependencies import get_obo_ws
from .history_service import (
    count_executions,
    create_execution,
    get_all_executions,
    get_all_settings,
    get_execution,
    get_setting,
    update_execution,
)
from .models import (
    AllSettingsOut,
    ExecutionHistoryOut,
    ExecutionListOut,
    GenerateRequest,
    GenerateResponse,
    HealthOut,
    VersionOut,
)

api = APIRouter(prefix=conf.api_prefix)


# =============================================================================
# Version & Health Endpoints
# =============================================================================


@api.get("/version", response_model=VersionOut, operation_id="version")
async def version():
    """Get the application version."""
    return VersionOut.from_metadata()


@api.get("/health", response_model=HealthOut, operation_id="health")
async def health_check():
    """Health check endpoint."""
    from .. import __version__

    databricks_connected = False

    try:
        from .dependencies import get_workspace_client
        client = get_workspace_client()
        client.current_user.me()
        databricks_connected = True
    except Exception:
        pass

    return HealthOut(
        status="healthy",
        version=__version__,
        database_connected=True,  # Always true with JSON storage
        databricks_connected=databricks_connected,
    )


@api.get("/current-user", response_model=UserOut, operation_id="currentUser")
def me(obo_ws: Annotated[WorkspaceClient, Depends(get_obo_ws)]):
    """Get the current authenticated user."""
    return obo_ws.current_user.me()


# =============================================================================
# Agent Generation Endpoints
# =============================================================================


@api.post("/agent/generate", response_model=GenerateResponse, operation_id="generateNotebooks")
async def generate_notebooks(
    request: GenerateRequest,
    mock: bool = Query(default=False, description="Use mock streaming for testing"),
):
    """Generate interview notebooks (non-streaming).

    Runs the livecoding-agent and collects all events, returning final result.
    Use /agent/generate/stream for SSE streaming of events.
    """
    import json
    
    try:
        config = request.config
        events = []
        notebooks = []

        # Choose generator based on mock flag
        generator = generate_mock_streaming_no_db(config) if mock else generate_with_streaming_no_db(config)

        async for event_dict in generator:
            # event_dict is now {"event": "...", "data": "..."} format from sse-starlette
            if isinstance(event_dict, dict) and "data" in event_dict:
                data = json.loads(event_dict["data"])
                events.append(data)

                if data.get("event_type") == "notebook_generated":
                    notebooks.append({
                        "filename": data.get("metadata", {}).get("filename", ""),
                        "path": data.get("metadata", {}).get("filename", ""),
                        "is_solution": data.get("metadata", {}).get("is_solution", False),
                    })

        execution_id = events[0].get("metadata", {}).get("execution_id", "") if events else ""
        success = any(e.get("event_type") == "workflow_end" and e.get("metadata", {}).get("success") for e in events)

        return GenerateResponse(
            success=success,
            execution_id=execution_id,
            notebooks=notebooks,
            workspace_folder=config.output_dir_databricks,
        )
    except Exception as e:
        return GenerateResponse(
            success=False,
            execution_id="",
            error=str(e),
        )


@api.post("/agent/generate/stream", operation_id="generateNotebooksStream")
async def generate_notebooks_stream(
    request: GenerateRequest,
    mock: bool = Query(default=False, description="Use mock streaming for UI development/testing"),
) -> EventSourceResponse:
    """Generate interview notebooks with SSE streaming.

    Returns a stream of Server-Sent Events (SSE) with agent progress.
    
    This endpoint executes the livecoding-agent and streams events in real-time.
    The agent runs in a background thread while events are pushed to an SSE stream.
    
    Query params:
    - mock=false (default): Run the actual livecoding-agent with live streaming
    - mock=true: Use synthetic mock events for UI development/testing
    """
    config = request.config

    if mock:
        # Use simplified mock streaming for UI development
        generator = generate_mock_streaming_no_db(config)
    else:
        # Run actual agent with live streaming
        generator = generate_with_streaming_no_db(config)

    # Use EventSourceResponse with ping enabled to keep connection alive
    # ping parameter sends a comment every N seconds to prevent proxy timeouts
    # 
    # CRITICAL HEADERS for Databricks Apps:
    # - X-Accel-Buffering: no - prevents proxy buffering which breaks SSE
    # - Cache-Control: no-cache - prevents caching
    # - Connection: keep-alive - keeps connection open
    sse_headers = {
        "Cache-Control": "no-cache",
        "Connection": "keep-alive",
        "X-Accel-Buffering": "no",  # CRITICAL: prevents Databricks proxy buffering
    }
    
    return EventSourceResponse(
        generator,
        headers=sse_headers,
        ping=5,  # Send ping every 5 seconds to prevent connection timeout
        ping_message_factory=lambda: {"comment": "ping"},
    )


@api.post("/agent/cancel", operation_id="cancelExecution")
async def cancel_agent_execution(
    execution_id: str = Query(default=None, description="Execution ID to cancel (optional, cancels current if not specified)"),
) -> dict:
    """Cancel a running agent execution.
    
    If execution_id is not provided, cancels the currently running execution.
    Returns success status and message.
    """
    # If no execution_id provided, try to find the running one
    target_id = execution_id or get_running_execution_id()
    
    if not target_id:
        return {
            "success": False,
            "message": "No running execution found to cancel",
        }
    
    # Attempt to cancel
    cancelled = cancel_execution(target_id)
    
    if cancelled:
        # Update the execution record
        update_execution(target_id, status="CANCELLED", error_message="Cancelled by user")
        return {
            "success": True,
            "message": f"Execution {target_id} cancelled successfully",
            "execution_id": target_id,
        }
    else:
        return {
            "success": False,
            "message": f"Execution {target_id} not found or already completed",
            "execution_id": target_id,
        }


@api.get("/agent/status", operation_id="getAgentStatus")
async def get_agent_status() -> dict:
    """Get the status of any running agent execution."""
    running_id = get_running_execution_id()
    
    return {
        "is_running": running_id is not None,
        "execution_id": running_id,
    }


# =============================================================================
# Execution History Endpoints
# =============================================================================


@api.get("/history", response_model=ExecutionListOut, operation_id="listExecutions")
async def list_executions(
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    """List execution history, ordered by timestamp descending."""
    try:
        executions = get_all_executions(limit=limit, offset=offset)
        total = count_executions()
        
        items = [
            ExecutionHistoryOut(
                id=e["id"],
                timestamp=e["timestamp"],
                config=e["config"],
                status=e["status"],
                duration_seconds=e.get("duration_seconds"),
                artifacts=e.get("artifacts") or [],
                logs=e.get("logs") or [],
                workspace_folder=e.get("workspace_folder"),
                notebooks=e.get("notebooks") or [],  # Handle None case
                error_message=e.get("error_message"),
                node_statuses=e.get("node_statuses") or {},
                node_logs=e.get("node_logs") or {},
            )
            for e in executions
        ]
        return ExecutionListOut(
            items=items,
            total=total,
            limit=limit,
            offset=offset,
        )
    except Exception as e:
        print(f"Error listing executions: {e}")
        return ExecutionListOut(items=[], total=0, limit=limit, offset=offset)


@api.get("/history/{execution_id}", response_model=ExecutionHistoryOut, operation_id="getExecution")
async def get_execution_by_id(execution_id: str):
    """Get a specific execution by ID."""
    execution = get_execution(execution_id)
    if not execution:
        raise HTTPException(status_code=404, detail="Execution not found")

    return ExecutionHistoryOut(
        id=execution["id"],
        timestamp=execution["timestamp"],
        config=execution["config"],
        status=execution["status"],
        duration_seconds=execution.get("duration_seconds"),
        artifacts=execution.get("artifacts") or [],
        logs=execution.get("logs") or [],
        workspace_folder=execution.get("workspace_folder"),
        notebooks=execution.get("notebooks") or [],  # Handle None case
        error_message=execution.get("error_message"),
        node_statuses=execution.get("node_statuses") or {},
        node_logs=execution.get("node_logs") or {},
    )


@api.post("/history", operation_id="createExecution")
async def create_execution_record(config: dict) -> dict:
    """Create a new execution history record."""
    return create_execution(config)


@api.put("/history/{execution_id}", operation_id="updateExecution")
async def update_execution_record(execution_id: str, updates: dict) -> dict:
    """Update an execution history record."""
    execution = update_execution(execution_id, **updates)
    if not execution:
        raise HTTPException(status_code=404, detail="Execution not found")
    return execution


# =============================================================================
# Settings Endpoints (Read-only from config.json)
# =============================================================================


@api.get("/settings", response_model=AllSettingsOut, operation_id="getSettings")
async def get_settings():
    """Get all application settings from config.json."""
    settings = get_all_settings()
    return AllSettingsOut(
        workspace_base_path=settings.get("workspace_base_path", "/Workspace/app/QgenAgent"),
        volume_base_path=settings.get("volume_base_path", "/Volumes/livecoding_agent/livecoding_agent/qgen_data"),
        agent=settings.get("agent", {}),
        derived_paths=settings.get("derived_paths", {}),
    )


@api.get("/settings/{key}", operation_id="getSetting")
async def get_setting_by_key(key: str) -> dict[str, Any]:
    """Get a specific setting by key."""
    value = get_setting(key)
    if value is None:
        raise HTTPException(status_code=404, detail=f"Setting '{key}' not found")
    return {"key": key, "value": value}


# =============================================================================
# Config Endpoint
# =============================================================================


@api.get("/config", operation_id="getAppConfig")
async def get_config() -> dict:
    """Get the application configuration."""
    config = get_app_config()
    return config.model_dump()


@api.put("/config", operation_id="updateAppConfig")
async def update_config(new_config: dict) -> dict:
    """Update the application configuration."""
    from .app_config import AppConfig, save_config, reload_config
    
    try:
        # Validate and create config object
        config = AppConfig(**new_config)
        save_config(config)
        return reload_config().model_dump()
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid configuration: {e}")


@api.get("/config/sample", operation_id="getSampleConfig")
async def get_sample_config() -> dict:
    """Get a sample configuration for the agent.
    
    The paths here are derived from the app config base paths.
    """
    config = get_app_config()
    return {
        "dataset": {
            "domain": "ecommerce",
            "description": "E-commerce platform with customer orders, products, and transactions.",
            "output_path": config.dataset_path,  # Derived from volume_base_path
            "large_table_rows": 1000000,
            "small_table_rows": 10000,
            "complex_dataset": True,
            "generate_third_table": False,
        },
        "sql_questions": {
            "difficulties": [
                {"level": "easy", "points": 20},
                {"level": "medium", "points": 30},
                {"level": "hard", "points": 50},
            ]
        },
        "python_questions": {
            "difficulties": [
                {"level": "easy", "points": 25},
                {"level": "medium", "points": 40},
            ]
        },
        "spark_questions": {
            "difficulties": [
                {"level": "medium", "points": 100},
            ]
        },
        "output_dir_local": "./output",
        "output_dir_databricks": config.output_dir,  # Derived from workspace_base_path
    }
