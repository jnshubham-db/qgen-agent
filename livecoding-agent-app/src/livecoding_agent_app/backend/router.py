"""API router for Q-gen Agent.

This module provides REST API endpoints for:
- Agent generation (streaming via WebSocket and non-streaming)
- Execution history
- Settings management (read-only from config.json)
- Health checks
"""

from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException, Query, WebSocket, WebSocketDisconnect
from fastapi.responses import Response

from databricks.sdk import WorkspaceClient
from databricks.sdk.service.iam import User as UserOut

from .agent_service import (
    cancel_execution,
    generate_mock_websocket,
    generate_with_websocket,
    get_running_execution_id,
    resume_websocket_stream,
)


def _resolve_interviewer_email(websocket: WebSocket) -> str:
    """Resolve interviewer email from request headers or Databricks WorkspaceClient."""
    email = websocket.headers.get("x-forwarded-email", "")
    if email:
        return email
    try:
        w = WorkspaceClient()
        me = w.current_user.me()
        return me.user_name or me.display_name or ""
    except Exception:
        return ""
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
    Use WebSocket endpoint /ws/agent/generate for real-time streaming of events.
    """
    from .agent_service import generate_collect_events
    
    try:
        config = request.config
        
        # Collect all events from the agent run
        events, notebooks = await generate_collect_events(config, mock=mock)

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


@api.websocket("/ws/agent/generate")
async def websocket_generate(
    websocket: WebSocket,
    mock: bool = Query(default=False, description="Use mock streaming for UI development/testing"),
):
    """Generate interview notebooks with WebSocket streaming.

    Accepts a WebSocket connection and streams agent events in real-time.
    
    Protocol:
    1. Client connects to WebSocket
    2. Client sends: {"type": "start", "config": {...agent config...}}
       Or for reconnection: {"type": "resume", "execution_id": "..."}
    3. Server streams: {"type": "event", "data": {...streaming event...}}
    4. Server sends heartbeats: {"type": "heartbeat", "timestamp": "...", "count": N}
    5. Client can send: {"type": "cancel"} to stop execution
    6. Server sends: {"type": "complete"} when done
    
    Query params:
    - mock=false (default): Run the actual livecoding-agent with live streaming
    - mock=true: Use synthetic mock events for UI development/testing
    """
    await websocket.accept()
    
    execution_started = False
    
    try:
        # Wait for start message with config
        message = await websocket.receive_json()
        msg_type = message.get("type")
        
        if msg_type == "resume":
            # Client is trying to resume an existing execution
            execution_id = message.get("execution_id")
            running_id = get_running_execution_id()
            
            if running_id and running_id == execution_id:
                # Execution is still running - reconnect to it
                from .agent_service import resume_websocket_stream
                execution_started = True
                await resume_websocket_stream(websocket, execution_id)
            else:
                # Execution not found or already completed
                await websocket.send_json({
                    "type": "error",
                    "message": f"Execution {execution_id} not found or already completed"
                })
                await websocket.close(code=1008, reason="Execution not found")
            return
        
        if msg_type != "start":
            await websocket.send_json({
                "type": "error",
                "message": "Expected 'start' or 'resume' message"
            })
            await websocket.close(code=1008, reason="Expected start message")
            return
        
        # Check if there's already a running execution
        running_id = get_running_execution_id()
        if running_id:
            await websocket.send_json({
                "type": "error",
                "message": f"An execution is already running (ID: {running_id}). Please wait or cancel it first."
            })
            await websocket.close(code=1008, reason="Execution already running")
            return
        
        # Parse config from message
        from .models import AgentConfigIn
        try:
            config = AgentConfigIn(**message["config"])
        except Exception as e:
            await websocket.send_json({
                "type": "error",
                "message": f"Invalid config: {e}"
            })
            await websocket.close(code=1008, reason="Invalid config")
            return
        
        execution_started = True

        interviewer_email = _resolve_interviewer_email(websocket)

        if mock:
            await generate_mock_websocket(websocket, config)
        else:
            await generate_with_websocket(websocket, config, interviewer_email)
            
    except WebSocketDisconnect:
        # Client disconnected
        # Only cancel if we actually started an execution and the process is still running
        if execution_started:
            running_id = get_running_execution_id()
            if running_id:
                # Don't cancel immediately - the agent process will continue
                # and the execution can be resumed if client reconnects quickly
                # The process will eventually complete and update the execution status
                print(f"[WebSocket] Client disconnected during execution {running_id}")
                # Note: We don't cancel here to allow for reconnection
                # The process will complete in the background and update the execution
    except Exception as e:
        try:
            await websocket.send_json({
                "type": "error",
                "message": str(e)
            })
        except Exception:
            pass  # Connection may already be closed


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


@api.delete("/history/{execution_id}", operation_id="deleteExecution")
async def delete_execution_record(execution_id: str) -> dict:
    """Delete an execution history record."""
    from .history_service import delete_execution
    
    deleted = delete_execution(execution_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Execution not found")
    return {"success": True, "message": f"Execution {execution_id} deleted successfully"}


def _extract_workspace_path(workspace_folder_url: str) -> str:
    """Extract the raw workspace path from a full Databricks URL.

    Input:  https://host/#workspace/Workspace/Shared/...
    Output: /Workspace/Shared/...
    """
    if "#workspace" in workspace_folder_url:
        return workspace_folder_url.split("#workspace", 1)[1]
    return workspace_folder_url


@api.get("/history/{execution_id}/rubric", operation_id="downloadRubric")
async def download_rubric(execution_id: str):
    """Download the rubric JSON for a completed execution."""
    import base64

    execution = get_execution(execution_id)
    if not execution:
        raise HTTPException(status_code=404, detail="Execution not found")

    # Prefer stored rubric_url (has the exact workspace path)
    rubric_path = ""
    rubric_fname = execution.get("rubric_filename", "")
    if execution.get("rubric_url"):
        rubric_path = _extract_workspace_path(execution["rubric_url"])
    elif execution.get("workspace_folder"):
        ws_path = _extract_workspace_path(execution["workspace_folder"])
        rubric_fname = rubric_fname or "rubric.json"
        rubric_path = f"{ws_path.rstrip('/')}/{rubric_fname}"

    if not rubric_path:
        raise HTTPException(status_code=404, detail="No rubric path available for this execution")

    try:
        from .dependencies import get_workspace_client
        from databricks.sdk.service.workspace import ExportFormat

        ws = get_workspace_client()
        resp = ws.workspace.export(rubric_path, format=ExportFormat.AUTO)
        if resp.content:
            content = base64.b64decode(resp.content)
            download_name = rubric_fname or rubric_path.rsplit("/", 1)[-1] or "rubric.json"
            return Response(
                content=content,
                media_type="application/json",
                headers={"Content-Disposition": f'attachment; filename="{download_name}"'},
            )
    except Exception as e:
        raise HTTPException(status_code=404, detail=f"Rubric not found: {e}")

    raise HTTPException(status_code=404, detail="Rubric file is empty")


@api.get("/history/{execution_id}/export-dbc", operation_id="exportDbc")
async def export_dbc(execution_id: str):
    """Export the workspace folder for a completed execution as a DBC archive."""
    import base64

    execution = get_execution(execution_id)
    if not execution:
        raise HTTPException(status_code=404, detail="Execution not found")

    workspace_folder = execution.get("workspace_folder", "")
    if not workspace_folder:
        raise HTTPException(status_code=404, detail="No workspace folder for this execution")

    ws_path = _extract_workspace_path(workspace_folder)

    try:
        from .dependencies import get_workspace_client
        from databricks.sdk.service.workspace import ExportFormat

        ws = get_workspace_client()
        resp = ws.workspace.export(ws_path, format=ExportFormat.DBC)
        if resp.content:
            content = base64.b64decode(resp.content)
            domain = ws_path.rstrip("/").split("/")[-1] or "notebooks"
            return Response(
                content=content,
                media_type="application/octet-stream",
                headers={"Content-Disposition": f'attachment; filename="{domain}.dbc"'},
            )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to export DBC: {e}")

    raise HTTPException(status_code=404, detail="Export returned empty content")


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
