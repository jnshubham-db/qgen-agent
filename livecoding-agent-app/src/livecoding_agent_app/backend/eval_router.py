"""API router for Evaluation Agent.

Provides REST API and WebSocket endpoints for:
- Evaluation execution (streaming via WebSocket)
- DBC file upload
- Rubric set management (CRUD)
- Evaluation execution history
"""

import json
import shutil
import tempfile
from pathlib import Path
from typing import Any

from fastapi import APIRouter, HTTPException, Query, UploadFile, File, WebSocket, WebSocketDisconnect

from .config import conf
from .eval_agent_service import (
    cancel_execution,
    generate_eval_mock_websocket,
    generate_eval_with_websocket,
    get_running_execution_id,
    resume_eval_websocket_stream,
)
from .eval_history_service import (
    count_executions as eval_count_executions,
    get_all_executions as eval_get_all_executions,
    get_execution as eval_get_execution,
    update_execution as eval_update_execution,
    delete_execution as eval_delete_execution,
)
from .eval_models import (
    EvalConfigIn,
    EvalExecutionHistoryOut,
    EvalExecutionListOut,
    RubricSetCreateIn,
    RubricSetListOut,
    RubricSetOut,
    RubricSetUpdateIn,
)
from .rubric_service import (
    create_set,
    delete_set,
    get_set,
    list_sets,
    update_set,
)

eval_api = APIRouter(prefix=conf.api_prefix)


# =============================================================================
# DBC File Upload
# =============================================================================


@eval_api.post("/eval/upload-dbc", operation_id="uploadDbcFile")
async def upload_dbc_file(file: UploadFile = File(...)) -> dict:
    """Upload a .dbc file for evaluation.

    Saves the uploaded file to a temporary directory and returns the path.
    """
    if not file.filename or not file.filename.endswith(".dbc"):
        raise HTTPException(status_code=400, detail="File must be a .dbc archive")

    try:
        upload_dir = Path(tempfile.gettempdir()) / "eval_dbc_uploads"
        upload_dir.mkdir(parents=True, exist_ok=True)

        dest_path = upload_dir / file.filename
        with open(dest_path, "wb") as f:
            shutil.copyfileobj(file.file, f)

        return {
            "success": True,
            "filename": file.filename,
            "path": str(dest_path),
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Upload failed: {e}")


# =============================================================================
# Evaluation Agent WebSocket
# =============================================================================


def _resolve_interviewer_email(websocket: WebSocket) -> str:
    """Resolve interviewer email from request headers or Databricks WorkspaceClient."""
    email = websocket.headers.get("x-forwarded-email", "")
    if email:
        return email

    try:
        from databricks.sdk import WorkspaceClient
        w = WorkspaceClient()
        me = w.current_user.me()
        return me.user_name or me.display_name or ""
    except Exception:
        return ""


@eval_api.websocket("/ws/eval/generate")
async def websocket_eval_generate(
    websocket: WebSocket,
    mock: bool = Query(default=False, description="Use mock streaming for testing"),
):
    """Run evaluation with WebSocket streaming.

    Same protocol as the coding agent WebSocket:
    1. Client connects
    2. Client sends: {"type": "start", "config": {...}}
       Or: {"type": "resume", "execution_id": "..."}
    3. Server streams: {"type": "event", "data": {...}}
    4. Server sends heartbeats: {"type": "heartbeat", ...}
    5. Client can send: {"type": "cancel"}
    6. Server sends: {"type": "complete"} when done
    """
    await websocket.accept()

    execution_started = False

    try:
        message = await websocket.receive_json()
        msg_type = message.get("type")

        if msg_type == "resume":
            execution_id = message.get("execution_id")
            running_id = get_running_execution_id()

            if running_id and running_id == execution_id:
                execution_started = True
                await resume_eval_websocket_stream(websocket, execution_id)
            else:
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

        running_id = get_running_execution_id()
        if running_id:
            await websocket.send_json({
                "type": "error",
                "message": f"An evaluation is already running (ID: {running_id}). Please wait or cancel it first."
            })
            await websocket.close(code=1008, reason="Execution already running")
            return

        try:
            config = EvalConfigIn(**message["config"])
        except Exception as e:
            await websocket.send_json({
                "type": "error",
                "message": f"Invalid config: {e}"
            })
            await websocket.close(code=1008, reason="Invalid config")
            return

        # Resolve rubric set to a temporary JSON file path
        rubric_data = get_set(config.rubric_set_name)
        if not rubric_data:
            await websocket.send_json({
                "type": "error",
                "message": f"Rubric set '{config.rubric_set_name}' not found"
            })
            await websocket.close(code=1008, reason="Rubric set not found")
            return

        rubric_temp = Path(tempfile.gettempdir()) / f"rubric_{config.rubric_set_name}.json"
        with open(rubric_temp, "w") as f:
            json.dump(rubric_data, f, indent=2)

        execution_started = True
        interviewer_email = _resolve_interviewer_email(websocket)

        if mock:
            await generate_eval_mock_websocket(websocket, config)
        else:
            await generate_eval_with_websocket(websocket, config, str(rubric_temp), interviewer_email)

    except WebSocketDisconnect:
        if execution_started:
            running_id = get_running_execution_id()
            if running_id:
                print(f"[Eval WebSocket] Client disconnected during execution {running_id}")
    except Exception as e:
        try:
            await websocket.send_json({"type": "error", "message": str(e)})
        except Exception:
            pass


@eval_api.post("/eval/cancel", operation_id="cancelEvalExecution")
async def cancel_eval_execution(
    execution_id: str = Query(default=None),
) -> dict:
    """Cancel a running evaluation execution."""
    target_id = execution_id or get_running_execution_id()

    if not target_id:
        return {"success": False, "message": "No running evaluation found to cancel"}

    cancelled = cancel_execution(target_id)

    if cancelled:
        from .eval_history_service import update_execution
        update_execution(target_id, status="CANCELLED", error_message="Cancelled by user")
        return {
            "success": True,
            "message": f"Evaluation {target_id} cancelled successfully",
            "execution_id": target_id,
        }
    return {
        "success": False,
        "message": f"Evaluation {target_id} not found or already completed",
        "execution_id": target_id,
    }


@eval_api.get("/eval/status", operation_id="getEvalStatus")
async def get_eval_status() -> dict:
    """Get the status of any running evaluation."""
    running_id = get_running_execution_id()
    return {"is_running": running_id is not None, "execution_id": running_id}


# =============================================================================
# Evaluation History
# =============================================================================


@eval_api.get("/eval/history", response_model=EvalExecutionListOut, operation_id="listEvalExecutions")
async def list_eval_executions(
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    """List evaluation execution history."""
    try:
        executions = eval_get_all_executions(limit=limit, offset=offset)
        total = eval_count_executions()

        items = [
            EvalExecutionHistoryOut(
                id=e["id"],
                timestamp=e["timestamp"],
                config=e["config"],
                status=e["status"],
                duration_seconds=e.get("duration_seconds"),
                logs=e.get("logs") or [],
                error_message=e.get("error_message"),
                node_statuses=e.get("node_statuses") or {},
                node_logs=e.get("node_logs") or {},
                result=e.get("result"),
            )
            for e in executions
        ]
        return EvalExecutionListOut(items=items, total=total, limit=limit, offset=offset)
    except Exception as e:
        print(f"Error listing eval executions: {e}")
        return EvalExecutionListOut(items=[], total=0, limit=limit, offset=offset)


@eval_api.get("/eval/history/{execution_id}", response_model=EvalExecutionHistoryOut, operation_id="getEvalExecution")
async def get_eval_execution_by_id(execution_id: str):
    """Get a specific evaluation execution."""
    execution = eval_get_execution(execution_id)
    if not execution:
        raise HTTPException(status_code=404, detail="Execution not found")

    return EvalExecutionHistoryOut(
        id=execution["id"],
        timestamp=execution["timestamp"],
        config=execution["config"],
        status=execution["status"],
        duration_seconds=execution.get("duration_seconds"),
        logs=execution.get("logs") or [],
        error_message=execution.get("error_message"),
        node_statuses=execution.get("node_statuses") or {},
        node_logs=execution.get("node_logs") or {},
        result=execution.get("result"),
    )


@eval_api.delete("/eval/history/{execution_id}", operation_id="deleteEvalExecution")
async def delete_eval_execution_record(execution_id: str) -> dict:
    """Delete an evaluation execution record."""
    deleted = eval_delete_execution(execution_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Execution not found")
    return {"success": True, "message": f"Evaluation {execution_id} deleted"}


@eval_api.patch("/eval/history/{execution_id}/result", operation_id="patchEvalResult")
async def patch_eval_execution_result(execution_id: str, body: dict) -> dict:
    """Patch the result field of an evaluation execution (for editing comments/feedback before PDF export)."""
    execution = eval_get_execution(execution_id)
    if not execution:
        raise HTTPException(status_code=404, detail="Execution not found")

    result = execution.get("result") or {}
    result_patch: dict = body.get("result", {})

    if "summary" in result_patch and isinstance(result_patch["summary"], dict):
        existing_summary = result.get("summary") or {}
        existing_summary.update(result_patch["summary"])
        result["summary"] = existing_summary

    if "section_evaluations" in result_patch and isinstance(result_patch["section_evaluations"], dict):
        existing_sections = result.get("section_evaluations") or {}
        for section_name, section_patch in result_patch["section_evaluations"].items():
            if section_name not in existing_sections:
                continue
            section_data = existing_sections[section_name]
            if "evaluation_result" in section_patch and isinstance(section_patch["evaluation_result"], dict):
                existing_eval = section_data.get("evaluation_result") or {}
                existing_eval.update(section_patch["evaluation_result"])
                section_data["evaluation_result"] = existing_eval
            if "rubric_result" in section_patch and isinstance(section_patch["rubric_result"], list):
                section_data["rubric_result"] = section_patch["rubric_result"]
        result["section_evaluations"] = existing_sections

    eval_update_execution(execution_id, result=result)
    return {"success": True}


# =============================================================================
# Rubric Sets CRUD
# =============================================================================


@eval_api.get("/eval/sets", response_model=RubricSetListOut, operation_id="listRubricSets")
async def list_rubric_sets(
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    """List rubric sets with pagination."""
    all_items_raw = list_sets()
    total = len(all_items_raw)
    paginated = all_items_raw[offset : offset + limit]
    items = [RubricSetOut(**item) for item in paginated]
    return RubricSetListOut(items=items, total=total)


@eval_api.get("/eval/sets/{name}", operation_id="getRubricSet")
async def get_rubric_set(name: str) -> dict:
    """Get a specific rubric set with its full data."""
    data = get_set(name)
    if data is None:
        raise HTTPException(status_code=404, detail=f"Rubric set '{name}' not found")
    return {"name": name, "data": data}


@eval_api.post("/eval/sets", operation_id="createRubricSet")
async def create_rubric_set(body: RubricSetCreateIn) -> dict:
    """Create a new rubric set."""
    existing = get_set(body.name)
    if existing is not None:
        raise HTTPException(status_code=409, detail=f"Rubric set '{body.name}' already exists")

    success = create_set(body.name, body.data)
    if not success:
        raise HTTPException(status_code=500, detail="Failed to create rubric set")
    return {"success": True, "name": body.name}


@eval_api.put("/eval/sets/{name}", operation_id="updateRubricSet")
async def update_rubric_set(name: str, body: RubricSetUpdateIn) -> dict:
    """Update an existing rubric set."""
    existing = get_set(name)
    if existing is None:
        raise HTTPException(status_code=404, detail=f"Rubric set '{name}' not found")

    if body.data is not None:
        success = update_set(name, body.data)
        if not success:
            raise HTTPException(status_code=500, detail="Failed to update rubric set")

    if body.name and body.name != name:
        new_data = get_set(name)
        if new_data:
            create_set(body.name, new_data)
            delete_set(name)

    return {"success": True, "name": body.name or name}


@eval_api.delete("/eval/sets/{name}", operation_id="deleteRubricSet")
async def delete_rubric_set(name: str) -> dict:
    """Delete a rubric set."""
    existing = get_set(name)
    if existing is None:
        raise HTTPException(status_code=404, detail=f"Rubric set '{name}' not found")

    success = delete_set(name)
    if not success:
        raise HTTPException(status_code=500, detail="Failed to delete rubric set")
    return {"success": True, "name": name}


# =============================================================================
# Eval Agent Configuration
# =============================================================================


@eval_api.get("/eval/config", operation_id="getEvalConfig")
async def get_eval_config() -> dict:
    """Get the evaluation agent configuration."""
    from .app_config import get_app_config
    config = get_app_config()
    return config.eval.model_dump()


@eval_api.put("/eval/config", operation_id="updateEvalConfig")
async def update_eval_config(new_eval_config: dict) -> dict:
    """Update the evaluation agent configuration."""
    from .app_config import EvalConfig, get_app_config, save_config, reload_config, AppConfig

    try:
        current = get_app_config()
        updated_eval = EvalConfig(**new_eval_config)
        updated_app = AppConfig(
            workspace_base_path=current.workspace_base_path,
            volume_base_path=current.volume_base_path,
            agent=current.agent,
            eval=updated_eval,
        )
        save_config(updated_app)
        reloaded = reload_config()
        return reloaded.eval.model_dump()
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid configuration: {e}")
