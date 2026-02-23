"""Agent service for running the livecoding agent with WebSocket streaming.

This module provides:
- WebSocket streaming for real-time agent events
- Direct agent execution with event streaming
- Execution history management (JSON-based)
- Cancel support for running executions
- Debug mode: saves raw streaming logs to JSON file
"""

import asyncio
import json
import os
import uuid
from datetime import datetime
from multiprocessing import Process, Queue as MPQueue
from pathlib import Path
from queue import Empty, Queue
from typing import AsyncGenerator, Optional
import threading

from fastapi import WebSocket

from .history_service import create_execution, get_execution, update_execution
from .models import AgentConfigIn


def _resolve_workspace_host() -> str:
    """Resolve the Databricks workspace host URL.

    Tries (in order):
    1. DATABRICKS_HOST environment variable
    2. WorkspaceClient().config.host
    """
    import os
    host = os.environ.get("DATABRICKS_HOST", "").rstrip("/")
    if host:
        return host
    try:
        from .dependencies import get_workspace_client
        ws = get_workspace_client()
        host = (ws.config.host or "").rstrip("/")
        if host:
            return host
    except Exception:
        pass
    return ""


def _build_workspace_folder_url(workspace_path: str) -> str:
    """Build a full Databricks workspace URL from a workspace path.

    Returns the full URL (https://host/#workspace/path) or the raw path
    if the host cannot be resolved.
    """
    if not workspace_path:
        return ""
    host = _resolve_workspace_host()
    if host:
        return f"{host}/#workspace{workspace_path}"
    return workspace_path


# =============================================================================
# Debug Mode: Save Streaming Logs to JSON File
# =============================================================================


def save_debug_streaming_logs(
    execution_id: str,
    events: list[dict],
    local_output_dir: str,
    config: dict,
    start_time: str,
    end_time: str,
    duration_seconds: int,
    success: bool,
) -> None:
    """Save raw streaming events to a JSON file for debugging.
    
    Saves to: {local_output_dir}/debug_logs/streaming_{execution_id}.json
    
    This saves to the LOCAL filesystem for development debugging purposes.
    
    The JSON file contains:
    - execution_id: Unique identifier for this execution
    - config: The agent configuration used
    - start_time: When execution started
    - end_time: When execution ended
    - duration_seconds: Total duration
    - success: Whether workflow succeeded
    - events: List of all streaming events in order received
    """
    try:
        # Create debug_logs directory in the LOCAL output directory
        debug_dir = Path(local_output_dir) / "debug_logs"
        debug_dir.mkdir(parents=True, exist_ok=True)
        
        # Generate filename with timestamp and execution_id
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        filename = f"streaming_{timestamp}_{execution_id[:8]}.json"
        filepath = debug_dir / filename
        
        # Prepare debug data
        debug_data = {
            "execution_id": execution_id,
            "config": config,
            "start_time": start_time,
            "end_time": end_time,
            "duration_seconds": duration_seconds,
            "success": success,
            "total_events": len(events),
            "events": events,
        }
        
        # Write to file
        with open(filepath, "w") as f:
            json.dump(debug_data, f, indent=2, default=str)
        
        print(f"[DEBUG MODE] Streaming logs saved to: {filepath}")
        
    except Exception as e:
        # Don't fail the execution if debug logging fails
        print(f"[DEBUG MODE] Failed to save streaming logs: {e}")


# =============================================================================
# Global Process Registry for Cancellation and Resume Support
# =============================================================================

# Thread-safe registry of running agent processes
# Maps execution_id -> (Process, cancel_event, mp_queue, config_dict)
_running_processes: dict[str, tuple[Process, threading.Event, MPQueue, dict]] = {}
_process_lock = threading.Lock()


def register_process(
    execution_id: str,
    process: Process,
    cancel_event: threading.Event,
    mp_queue: Optional[MPQueue] = None,
    config_dict: Optional[dict] = None,
) -> None:
    """Register a running process for potential cancellation or resume."""
    with _process_lock:
        _running_processes[execution_id] = (process, cancel_event, mp_queue, config_dict or {})


def unregister_process(execution_id: str) -> None:
    """Unregister a process after it completes."""
    with _process_lock:
        _running_processes.pop(execution_id, None)


def get_running_process_info(execution_id: str) -> Optional[tuple[Process, threading.Event, MPQueue, dict]]:
    """Get the process info for a running execution."""
    with _process_lock:
        if execution_id in _running_processes:
            return _running_processes[execution_id]
        return None


def cancel_execution(execution_id: str) -> bool:
    """Cancel a running execution by execution_id.
    
    Returns True if the process was found and terminated, False otherwise.
    """
    with _process_lock:
        if execution_id not in _running_processes:
            return False
        
        process, cancel_event, mp_queue, _ = _running_processes[execution_id]
        
        # Set the cancel flag
        cancel_event.set()
        
        # Terminate the process
        if process.is_alive():
            process.terminate()
            process.join(timeout=5)
            
            # Force kill if still alive
            if process.is_alive():
                process.kill()
                process.join(timeout=2)
        
        # Remove from registry
        del _running_processes[execution_id]
        
        return True


def get_running_execution_id() -> Optional[str]:
    """Get the execution_id of the currently running process, if any."""
    with _process_lock:
        for exec_id, (process, _, _, _) in _running_processes.items():
            if process.is_alive():
                return exec_id
        return None


# =============================================================================
# Event Types (matching livecoding-agent streaming.py)
# =============================================================================


EVENT_TYPES = {
    "workflow_start": "workflow_start",
    "workflow_end": "workflow_end",
    "workflow_error": "workflow_error",
    "node_start": "node_start",
    "node_end": "node_end",
    "node_error": "node_error",
    "llm_start": "llm_start",
    "llm_thinking": "llm_thinking",
    "llm_response": "llm_response",
    "llm_end": "llm_end",
    "tool_call": "tool_call",
    "tool_running": "tool_running",
    "tool_result": "tool_result",
    "tool_error": "tool_error",
    "question_generated": "question_generated",
    "validation_start": "validation_start",
    "validation_result": "validation_result",
    "fix_start": "fix_start",
    "fix_applied": "fix_applied",
    "fix_failed": "fix_failed",
    "notebook_generated": "notebook_generated",
    "section_complete": "section_complete",
    "progress": "progress",
    "status": "status",
}

# =============================================================================
# Node Status Computation from Events
# =============================================================================

# Mapping from event node_name to React Flow node ID
# Note: Individual export nodes removed; all export events go to single export_notebooks node
NODE_NAME_TO_ID = {
    "generate_dataset": "gen_dataset",
    "validate_dataset": "val_dataset",
    "check_dataset": "check_dataset",
    "fix_dataset": "fix_dataset",
    "run_sql_branch": "gen_sql",
    "run_python_branch": "gen_py",
    "run_spark_branch": "gen_spark",
    "generate_sql": "gen_sql",
    "generate_python": "gen_py",
    "generate_spark": "gen_spark",
    "validate_sql": "val_sql",
    "validate_python": "val_py",
    "validate_spark": "val_spark",
    "check_sql": "check_sql",
    "check_python": "check_py",
    "check_spark": "check_spark",
    "fix_sql": "fix_sql",
    "fix_python": "fix_py",
    "fix_spark": "fix_spark",
    "consolidate": "consolidate",
    "export_notebooks": "export_notebooks",
    "parallel_split": "fork",
}


def map_event_node_to_graph_id(node_name: str | None) -> str | None:
    """Map event node_name to React Flow graph node ID."""
    if not node_name:
        return None
    
    # Direct mapping
    if node_name in NODE_NAME_TO_ID:
        return NODE_NAME_TO_ID[node_name]
    
    # Check partial matches
    lower = node_name.lower()
    if "dataset" in lower:
        if "generate" in lower:
            return "gen_dataset"
        elif "validate" in lower:
            return "val_dataset"
        elif "check" in lower:
            return "check_dataset"
        elif "fix" in lower:
            return "fix_dataset"
    
    if "sql" in lower:
        if "generate" in lower or "run" in lower:
            return "gen_sql"
        elif "validate" in lower:
            return "val_sql"
        elif "check" in lower:
            return "check_sql"
        elif "fix" in lower:
            return "fix_sql"
    
    if "python" in lower:
        if "generate" in lower or "run" in lower:
            return "gen_py"
        elif "validate" in lower:
            return "val_py"
        elif "check" in lower:
            return "check_py"
        elif "fix" in lower:
            return "fix_py"
    
    if "spark" in lower:
        if "generate" in lower or "run" in lower:
            return "gen_spark"
        elif "validate" in lower:
            return "val_spark"
        elif "check" in lower:
            return "check_spark"
        elif "fix" in lower:
            return "fix_spark"
    
    # All export events go to single export_notebooks node
    if "export" in lower or "notebook" in lower:
        return "export_notebooks"
    
    return None


def compute_node_data_from_events(events: list[dict]) -> tuple[dict[str, str], dict[str, list[dict]]]:
    """Compute node statuses and per-node logs from a list of events.
    
    Returns:
        Tuple of (node_statuses, node_logs)
        - node_statuses: dict mapping node_id to status string
        - node_logs: dict mapping node_id to list of events
    """
    node_statuses: dict[str, str] = {}
    node_logs: dict[str, list[dict]] = {}
    
    for event in events:
        event_type = event.get("event_type", "")
        node_name = event.get("node_name")
        metadata = event.get("metadata", {})
        
        # Map node_name to graph node ID
        node_id = map_event_node_to_graph_id(node_name)
        
        # Handle workflow-level events
        if event_type == "workflow_start":
            node_statuses["start"] = "success"
            node_logs.setdefault("start", []).append(event)
            continue
        
        if event_type == "workflow_end":
            node_statuses["consolidate"] = "success"
            node_statuses["end"] = "success" if metadata.get("success") else "error"
            node_logs.setdefault("end", []).append(event)
            node_logs.setdefault("consolidate", []).append(event)
            continue
        
        if event_type == "workflow_error":
            node_statuses["end"] = "error"
            node_logs.setdefault("end", []).append(event)
            continue
        
        # Accumulate logs to the node
        if node_id:
            node_logs.setdefault(node_id, []).append(event)
        
        # Update node status based on event type
        if event_type == "node_start" and node_id:
            node_statuses[node_id] = "running"
            
            # Also update related branch nodes
            if node_id == "val_dataset":
                node_statuses["check_dataset"] = "running"
            elif node_id == "gen_sql":
                node_statuses["fork"] = "success"
            elif node_id == "gen_py":
                node_statuses["fork"] = "success"
            elif node_id == "gen_spark":
                node_statuses["fork"] = "success"
        
        elif event_type == "node_end" and node_id:
            # Only mark as success if not already errored
            if node_statuses.get(node_id) != "error":
                node_statuses[node_id] = "success"
        
        elif event_type == "node_error" and node_id:
            node_statuses[node_id] = "error"
        
        elif event_type == "section_complete":
            # Section complete events indicate a branch finished
            # Mark consolidate as running (all sections flow into it)
            node_statuses["consolidate"] = "running"
            # Add logs to consolidate node
            node_logs.setdefault("consolidate", []).append(event)
        
        elif event_type == "notebook_generated":
            # All notebook_generated events go to export_notebooks node
            node_statuses["export_notebooks"] = "running"
            node_logs.setdefault("export_notebooks", []).append(event)
        
        elif event_type == "validation_result":
            passed = metadata.get("passed", True)
            if node_id:
                if passed:
                    node_statuses[node_id] = "success"
                    # Update check node
                    if "val_" in node_id:
                        check_node = node_id.replace("val_", "check_")
                        node_statuses[check_node] = "success"
                else:
                    # Validation failed - retrying
                    if "val_" in node_id:
                        check_node = node_id.replace("val_", "check_")
                        fix_node = node_id.replace("val_", "fix_")
                        node_statuses[check_node] = "retrying"
                        node_statuses[fix_node] = "running"
        
        elif event_type == "fix_start":
            # Fix starting - show fix node as running
            if node_id:
                node_statuses[node_id] = "running"
                # Mark corresponding check node as retrying
                if "fix_" in node_id:
                    check_node = node_id.replace("fix_", "check_")
                    node_statuses[check_node] = "retrying"
                node_logs.setdefault(node_id, []).append(event)
        
        elif event_type == "fix_applied":
            # Fix completed successfully
            if node_id:
                node_statuses[node_id] = "success"
                # Corresponding val node goes to running for re-validation
                if "fix_" in node_id:
                    val_node = node_id.replace("fix_", "val_")
                    node_statuses[val_node] = "running"
                node_logs.setdefault(node_id, []).append(event)
        
        elif event_type == "fix_failed":
            # Fix failed
            if node_id:
                node_statuses[node_id] = "error"
                node_logs.setdefault(node_id, []).append(event)
        
        elif event_type == "question_generated":
            # Track individual question generation
            section = str(metadata.get("section", "")).lower()
            question_num = metadata.get("question_num")
            if section and question_num:
                section_key = "py" if section == "python" else section
                q_node_id = f"{section_key}_q{question_num}"
                node_statuses[q_node_id] = "success"
                node_logs.setdefault(q_node_id, []).append(event)
        
        # Tool events go to the current validation node
        if event_type in ("tool_call", "tool_running", "tool_result", "tool_error"):
            if node_id:
                node_logs.setdefault(node_id, []).append(event)
        
        # LLM events - try to associate with generation nodes
        if event_type in ("llm_start", "llm_thinking", "llm_response", "llm_end"):
            if node_id:
                node_logs.setdefault(node_id, []).append(event)
    
    return node_statuses, node_logs


# =============================================================================
# Event Queue for WebSocket Streaming
# =============================================================================


class EventQueue:
    """Wrapper for multiprocessing queue for streaming events."""

    def __init__(self, mp_queue: MPQueue):
        self._queue = mp_queue
        self._closed = False

    def put(self, event: dict) -> None:
        """Add an event to the queue."""
        if not self._closed:
            self._queue.put(event)

    def close(self) -> None:
        """Signal that no more events will be added."""
        self._closed = True
        self._queue.put(None)

    async def get_async(self, timeout: float = 0.1) -> Optional[dict]:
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
# Agent Runner (runs in separate process to avoid dspy thread-local issues)
# =============================================================================


def run_agent_process(
    config: dict,
    output_dir: str,
    output_dir_databricks: str,
    mp_queue: MPQueue,
    execution_id: str,
) -> None:
    """Run the agent in a separate process, pushing events to the multiprocessing queue.
    
    Using multiprocessing (instead of threading) avoids dspy's thread-local settings issues
    since each process has its own Python interpreter.
    """
    try:
        from livecoding_agent.config import configure_dspy, get_configured_llm_endpoint, get_workspace_client
        from livecoding_agent.graph.workflow import run_agent
        from livecoding_agent.models import AgentConfig
        from livecoding_agent.streaming import reset_emitter

        # IMPORTANT: Set up emitter FIRST so all events are captured
        emitter = reset_emitter()

        def emit_to_queue(event):
            # Convert to dict and truncate large fields to avoid protocol issues
            event_dict = event.to_dict()
            
            # Truncate content if too large (>50KB can cause issues with proxies)
            MAX_CONTENT_SIZE = 50000
            if event_dict.get("content") and len(str(event_dict["content"])) > MAX_CONTENT_SIZE:
                event_dict["content"] = str(event_dict["content"])[:MAX_CONTENT_SIZE] + "... [truncated]"
            
            # Truncate large metadata fields
            if event_dict.get("metadata"):
                for key, value in list(event_dict["metadata"].items()):
                    if isinstance(value, str) and len(value) > MAX_CONTENT_SIZE:
                        event_dict["metadata"][key] = value[:MAX_CONTENT_SIZE] + "... [truncated]"
            
            mp_queue.put(event_dict)

        emitter.add_callback(emit_to_queue)
        
        # Configure DSPy (after emitter is ready)
        configure_dspy()
        llm_endpoint = get_configured_llm_endpoint()

        agent_config = AgentConfig(**config) if config else AgentConfig()

        config_summary = {
            "execution_id": execution_id,
            "domain": config.get("dataset", {}).get("domain", "unknown"),
            "sql_questions": len(config.get("sql_questions", {}).get("difficulties", [])),
            "python_questions": len(config.get("python_questions", {}).get("difficulties", [])),
            "spark_questions": len(config.get("spark_questions", {}).get("difficulties", [])),
        }
        emitter.emit_workflow_start(config_summary)
        
        # Emit LLM endpoint as first status event (now that emitter is connected)
        emitter.emit_status(f"LLM: {llm_endpoint}", level="info")

        result = run_agent(
            agent_config,
            output_dir=output_dir,
            output_dir_databricks=output_dir_databricks,
        )

        # Note: section_complete events are already emitted by the consolidate node
        # during workflow execution. notebook_generated events are emitted by
        # upload_to_databricks with workspace_path and workspace_url.
        # We only need to emit workflow_end here.

        # Build workspace folder URL and rubric URL for the workflow_end event
        workspace_folder_url = None
        rubric_url = None
        rubric_filename = None
        if output_dir_databricks:
            try:
                ws_client = get_workspace_client()
                host = ws_client.config.host.rstrip("/") if ws_client.config.host else ""
                domain = result.dataset_schema.domain if result.dataset_schema else "default"
                workspace_path = f"{output_dir_databricks.rstrip('/')}/{domain}"
                workspace_folder_url = f"{host}/#workspace{workspace_path}" if host else None
                rubric_filename = f"{domain}_rubric.json"
                rubric_ws_path = f"{workspace_path}/{rubric_filename}"
                rubric_url = f"{host}/#workspace{rubric_ws_path}" if host else None
            except Exception:
                pass

        # Track which sections were fixed after retry
        sections_fixed = []
        for section_name, section_output in [
            ("SQL", result.sql_output),
            ("Python", result.python_output),
            ("Spark", result.spark_output),
        ]:
            if section_output.validation_passed and section_output.retry_count > 0:
                sections_fixed.append(section_name)

        emitter.emit_workflow_end(
            result.success,
            [nb.filename for nb in result.notebooks],
            workspace_folder_url=workspace_folder_url,
            sections_fixed=sections_fixed if sections_fixed else None,
            interviewer_email=config.get("interviewer_email", ""),
            rubric_url=rubric_url,
            rubric_filename=rubric_filename,
        )

    except ImportError as e:
        import traceback
        error_tb = traceback.format_exc()
        print(f"[Agent Process] ImportError: {e}\n{error_tb}")
        mp_queue.put({
            "event_type": "workflow_error",
            "event_id": str(uuid.uuid4()),
            "timestamp": datetime.utcnow().isoformat(),
            "node_name": None,
            "content": f"livecoding-agent not installed: {e}",
            "metadata": {"error": str(e), "traceback": error_tb, "execution_id": execution_id},
        })
    except Exception as e:
        import traceback
        error_tb = traceback.format_exc()
        print(f"[Agent Process] Exception: {e}\n{error_tb}")
        mp_queue.put({
            "event_type": "workflow_error",
            "event_id": str(uuid.uuid4()),
            "timestamp": datetime.utcnow().isoformat(),
            "node_name": None,
            "content": f"Workflow error: {e}",
            "metadata": {"error": str(e), "traceback": error_tb, "execution_id": execution_id},
        })
    finally:
        # Signal end of stream
        print(f"[Agent Process] Finishing execution {execution_id}")
        mp_queue.put(None)


async def generate_with_websocket(
    websocket: WebSocket,
    config: AgentConfigIn,
    interviewer_email: str = "",
) -> None:
    """Generate notebooks with WebSocket streaming (JSON-based history).

    Sends events via WebSocket in format: {"type": "event", "data": {...}}
    Also sends heartbeats: {"type": "heartbeat", "timestamp": "...", "count": N}
    
    Uses multiprocessing to run the agent in a separate process, avoiding
    dspy's thread-local settings issues.
    """
    config_dict = config.model_dump()
    config_dict["interviewer_email"] = interviewer_email
    
    # Override paths from app_config to ensure consistency
    from .app_config import get_app_config
    app_config = get_app_config()
    
    # Override dataset.output_path from app_config (derived from volume_base_path)
    if "dataset" in config_dict:
        config_dict["dataset"]["output_path"] = app_config.dataset_path
        
        # Transform UI field names to agent field names
        # Map description -> dataset_description (UI uses 'description', agent uses 'dataset_description')
        dataset = config_dict["dataset"]
        if "description" in dataset and "dataset_description" not in dataset:
            dataset["dataset_description"] = dataset.pop("description")
    
    execution = create_execution(config_dict)
    execution_id = execution["id"]

    update_execution(execution_id, status="RUNNING")

    # Use the computed output_dir from app_config (derived from workspace_base_path)
    output_dir_databricks = app_config.output_dir

    # Use multiprocessing queue for inter-process communication
    mp_queue: MPQueue = MPQueue()
    event_queue = EventQueue(mp_queue)
    all_events: list[dict] = []
    notebooks: list[dict] = []
    start_time = datetime.utcnow()
    
    # Create cancel event for this execution
    cancel_event = threading.Event()

    # Run agent in a separate process to avoid dspy thread-local issues
    agent_process = Process(
        target=run_agent_process,
        args=(
            config_dict,
            config.output_dir_local,
            output_dir_databricks,
            mp_queue,
            execution_id,
        ),
        daemon=True,
    )
    agent_process.start()
    
    # Register process for cancellation and resume
    register_process(execution_id, agent_process, cancel_event, mp_queue, config_dict)

    success = False
    error_message = None
    process_alive = True
    was_cancelled = False
    received_workflow_end = False
    workspace_folder_url_from_event: str | None = None
    rubric_url_from_event: str | None = None
    rubric_filename_from_event: str | None = None
    
    # Keep-alive heartbeat settings to prevent connection timeouts
    # Databricks Apps / Azure load balancers may close idle connections
    # Using 5 seconds to be more aggressive against QUIC protocol timeouts
    HEARTBEAT_INTERVAL_SECONDS = 5
    last_heartbeat = datetime.utcnow()
    heartbeat_count = 0

    try:
        while process_alive or not mp_queue.empty():
            # Check for incoming cancel message from WebSocket (non-blocking)
            try:
                message = await asyncio.wait_for(
                    websocket.receive_json(),
                    timeout=0.01
                )
                if message.get("type") == "cancel":
                    cancel_event.set()
                    was_cancelled = True
                    error_message = "Execution cancelled by user"
                    # Send cancellation confirmation to client
                    await websocket.send_json({
                        "type": "cancelled",
                        "execution_id": execution_id,
                    })
                    break
            except asyncio.TimeoutError:
                pass  # No message received - continue
            except Exception:
                # WebSocket might be closed
                break
            
            # Send heartbeat to keep connection alive
            now = datetime.utcnow()
            if (now - last_heartbeat).total_seconds() >= HEARTBEAT_INTERVAL_SECONDS:
                heartbeat_count += 1
                try:
                    await websocket.send_json({
                        "type": "heartbeat",
                        "timestamp": now.isoformat(),
                        "count": heartbeat_count,
                    })
                except Exception:
                    # WebSocket closed
                    break
                last_heartbeat = now
            
            event = await event_queue.get_async(timeout=0.05)

            if event is None:
                # Check if process is still running
                process_alive = agent_process.is_alive()
                if not process_alive:
                    # Process ended - drain any remaining events from queue
                    while True:
                        try:
                            remaining = mp_queue.get_nowait()
                            if remaining is None:
                                break
                            all_events.append(remaining)
                            if remaining.get("event_type") == "workflow_end":
                                success = remaining.get("metadata", {}).get("success", False)
                                received_workflow_end = True
                            elif remaining.get("event_type") == "workflow_error":
                                error_message = remaining.get("content", "Unknown error")
                                received_workflow_end = True
                            try:
                                await websocket.send_json({"type": "event", "data": remaining})
                            except Exception:
                                pass
                        except Empty:
                            break
                    
                    # Check exit code if we didn't receive a proper end event
                    exit_code = agent_process.exitcode
                    if exit_code != 0 and not received_workflow_end:
                        # Process crashed without sending workflow_end
                        error_message = f"Agent process exited unexpectedly (exit code: {exit_code})"
                        print(f"[Agent Service] {error_message}")
                        # Send error event to client
                        error_event = {
                            "event_type": "workflow_error",
                            "event_id": str(uuid.uuid4()),
                            "timestamp": datetime.utcnow().isoformat(),
                            "node_name": None,
                            "content": error_message,
                            "metadata": {"execution_id": execution_id, "exit_code": exit_code},
                        }
                        all_events.append(error_event)
                        try:
                            await websocket.send_json({"type": "event", "data": error_event})
                        except Exception:
                            pass
                    break
                continue

            all_events.append(event)

            if event.get("event_type") == "notebook_generated":
                metadata = event.get("metadata", {})
                notebooks.append({
                    "filename": metadata.get("filename", ""),
                    "path": metadata.get("workspace_path", ""),
                    "is_solution": metadata.get("is_solution", False),
                    "workspace_url": metadata.get("workspace_url", ""),
                })

            if event.get("event_type") == "workflow_end":
                end_meta = event.get("metadata", {})
                success = end_meta.get("success", False)
                received_workflow_end = True
                if end_meta.get("workspace_folder_url"):
                    workspace_folder_url_from_event = end_meta["workspace_folder_url"]
                if end_meta.get("rubric_url"):
                    rubric_url_from_event = end_meta["rubric_url"]
                if end_meta.get("rubric_filename"):
                    rubric_filename_from_event = end_meta["rubric_filename"]
            elif event.get("event_type") == "workflow_error":
                error_message = event.get("content", "Unknown error")
                received_workflow_end = True

            try:
                await websocket.send_json({"type": "event", "data": event})
            except Exception:
                # WebSocket closed
                break

        # Send completion message
        try:
            await websocket.send_json({"type": "complete"})
        except Exception:
            pass

    finally:
        end_time = datetime.utcnow()
        duration = int((end_time - start_time).total_seconds())
        
        # Unregister from process registry
        unregister_process(execution_id)

        # Ensure process is terminated
        if agent_process.is_alive():
            agent_process.terminate()
            agent_process.join(timeout=5)
            
            # Force kill if still alive
            if agent_process.is_alive():
                agent_process.kill()
                agent_process.join(timeout=2)

        # Compute node statuses and per-node logs from events
        node_statuses, node_logs = compute_node_data_from_events(all_events)
        
        # Determine final status
        if was_cancelled:
            final_status = "CANCELLED"
        elif success:
            final_status = "COMPLETED"
        else:
            final_status = "FAILED"

        # Save debug logs if debug_mode is enabled
        # Uses LOCAL output directory for development debugging
        if app_config.agent.get("debug_mode", False):
            save_debug_streaming_logs(
                execution_id=execution_id,
                events=all_events,
                local_output_dir=config.output_dir_local,
                config=config_dict,
                start_time=start_time.isoformat(),
                end_time=end_time.isoformat(),
                duration_seconds=duration,
                success=success,
            )

        workspace_folder_url = (
            workspace_folder_url_from_event
            or _build_workspace_folder_url(output_dir_databricks)
        )

        update_execution(
            execution_id,
            status=final_status,
            duration_seconds=duration,
            logs=all_events,
            notebooks=notebooks if notebooks else [],
            workspace_folder=workspace_folder_url,
            rubric_url=rubric_url_from_event or None,
            rubric_filename=rubric_filename_from_event or None,
            error_message=error_message,
            node_statuses=node_statuses,
            node_logs=node_logs,
        )


async def resume_websocket_stream(
    websocket: WebSocket,
    execution_id: str,
) -> None:
    """Resume streaming events to a WebSocket for an existing execution.
    
    This allows clients to reconnect and continue receiving events from
    an ongoing agent execution.
    """
    process_info = get_running_process_info(execution_id)
    if not process_info:
        await websocket.send_json({
            "type": "error",
            "message": f"Execution {execution_id} not found or completed"
        })
        return
    
    agent_process, cancel_event, mp_queue, config_dict = process_info
    
    if not agent_process.is_alive():
        await websocket.send_json({
            "type": "error",
            "message": f"Execution {execution_id} has already completed"
        })
        return
    
    # Send a confirmation that we've resumed
    await websocket.send_json({
        "type": "resumed",
        "execution_id": execution_id,
    })
    
    # Get previously saved events from history for context
    execution = get_execution(execution_id)
    if execution and execution.get("logs"):
        # Send previously captured events so client can rebuild state
        for event in execution.get("logs", []):
            try:
                await websocket.send_json({"type": "event", "data": event})
            except Exception:
                return  # WebSocket closed
    
    # Heartbeat settings
    HEARTBEAT_INTERVAL_SECONDS = 5
    last_heartbeat = datetime.utcnow()
    heartbeat_count = 0
    
    # Continue streaming new events
    try:
        while agent_process.is_alive() or not mp_queue.empty():
            # Check for cancel message
            try:
                message = await asyncio.wait_for(
                    websocket.receive_json(),
                    timeout=0.01
                )
                if message.get("type") == "cancel":
                    cancel_event.set()
                    await websocket.send_json({
                        "type": "cancelled",
                        "execution_id": execution_id,
                    })
                    break
            except asyncio.TimeoutError:
                pass
            except Exception:
                break  # WebSocket closed
            
            # Send heartbeat
            now = datetime.utcnow()
            if (now - last_heartbeat).total_seconds() >= HEARTBEAT_INTERVAL_SECONDS:
                heartbeat_count += 1
                try:
                    await websocket.send_json({
                        "type": "heartbeat",
                        "timestamp": now.isoformat(),
                        "count": heartbeat_count,
                    })
                except Exception:
                    break
                last_heartbeat = now
            
            # Get event from queue
            try:
                event = mp_queue.get_nowait()
                if event is None:
                    break  # Sentinel received
                
                try:
                    await websocket.send_json({"type": "event", "data": event})
                except Exception:
                    # Put event back in queue for next connection
                    mp_queue.put(event)
                    break
            except Empty:
                await asyncio.sleep(0.05)
        
        # Send completion message
        try:
            await websocket.send_json({"type": "complete"})
        except Exception:
            pass
            
    except Exception as e:
        try:
            await websocket.send_json({
                "type": "error",
                "message": str(e)
            })
        except Exception:
            pass


# =============================================================================
# Mock Agent for UI Development/Testing
# =============================================================================


async def generate_mock_websocket(
    websocket: WebSocket,
    config: AgentConfigIn,
) -> None:
    """Mock streaming via WebSocket for UI development/testing.
    
    Sends events via WebSocket in format: {"type": "event", "data": {...}}
    """
    execution_id = str(uuid.uuid4())

    def make_event(event_type: str, node_name: str = None, content: str = None, **metadata):
        return {
            "event_type": event_type,
            "event_id": str(uuid.uuid4()),
            "timestamp": datetime.utcnow().isoformat(),
            "node_name": node_name,
            "content": content,
            "metadata": {"execution_id": execution_id, **metadata},
        }

    async def emit(event: dict):
        try:
            await websocket.send_json({"type": "event", "data": event})
        except Exception:
            raise StopIteration()

    async def check_cancel():
        """Non-blocking check for cancel message."""
        try:
            message = await asyncio.wait_for(websocket.receive_json(), timeout=0.01)
            if message.get("type") == "cancel":
                await websocket.send_json({"type": "cancelled", "execution_id": execution_id})
                return True
        except asyncio.TimeoutError:
            pass
        except Exception:
            return True  # Connection closed
        return False

    try:
        # Start workflow
        await emit(make_event(
            "workflow_start",
            content="Starting notebook generation workflow",
            config={
                "domain": config.dataset.domain,
                "sql_questions": len(config.sql_questions.difficulties),
                "python_questions": len(config.python_questions.difficulties),
                "spark_questions": len(config.spark_questions.difficulties),
            },
        ))
        await asyncio.sleep(0.3)
        if await check_cancel(): return

        # Dataset generation
        await emit(make_event("node_start", "generate_dataset", "Starting dataset generation"))
        await asyncio.sleep(0.8)
        if await check_cancel(): return
        await emit(make_event("node_end", "generate_dataset", "Dataset generated"))

        # Dataset validation
        await emit(make_event("node_start", "validate_dataset", "Validating dataset"))
        await asyncio.sleep(0.4)
        if await check_cancel(): return
        await emit(make_event("node_end", "validate_dataset", "Dataset validated"))

        # Parallel split
        await emit(make_event("node_start", "parallel_split", "Starting parallel branches"))
        await asyncio.sleep(0.2)

        domain = config.dataset.domain
        notebooks = []

        # SQL branch
        if len(config.sql_questions.difficulties) > 0:
            await emit(make_event("node_start", "run_sql_branch", "Starting SQL branch"))
            await asyncio.sleep(0.2)
            if await check_cancel(): return
            
            for i, q in enumerate(config.sql_questions.difficulties):
                await emit(make_event(
                    "node_start",
                    f"sql_q{i+1}",
                    f"Generating SQL question {i+1} ({q.level.value})",
                ))
                await asyncio.sleep(0.4)
                if await check_cancel(): return
                await emit(make_event(
                    "question_generated",
                    f"sql_q{i+1}",
                    f"Generated SQL Q{i+1}",
                    section="SQL",
                    question_num=i+1,
                    difficulty=q.level.value,
                ))
                await emit(make_event("node_end", f"sql_q{i+1}", f"SQL question {i+1} complete"))
            
            await emit(make_event("node_start", "validate_sql", "Validating SQL questions"))
            await asyncio.sleep(0.3)
            if await check_cancel(): return
            await emit(make_event("validation_result", "validate_sql", "SQL validation passed", passed=True))
            await emit(make_event("node_end", "validate_sql", "SQL validated"))
            
            await emit(make_event("node_start", "condition_sql", "Checking SQL validation"))
            await asyncio.sleep(0.1)
            await emit(make_event("node_end", "condition_sql", "SQL validation passed"))
            
            await emit(make_event("node_start", "export_sql", "Exporting SQL notebooks"))
            await asyncio.sleep(0.2)
            if await check_cancel(): return
            notebooks.append({"filename": f"{domain}/01_SQL.py", "is_solution": False})
            notebooks.append({"filename": f"{domain}/Solutions/01_SQL_Solution.py", "is_solution": True})
            await emit(make_event("notebook_generated", "export_sql", f"Generated SQL notebook", filename=f"{domain}/01_SQL.py", is_solution=False))
            await emit(make_event("notebook_generated", "export_sql", f"Generated SQL solution", filename=f"{domain}/Solutions/01_SQL_Solution.py", is_solution=True))
            await emit(make_event("node_end", "export_sql", "SQL notebooks exported"))

        # Python branch
        if len(config.python_questions.difficulties) > 0:
            await emit(make_event("node_start", "run_python_branch", "Starting Python branch"))
            await asyncio.sleep(0.2)
            if await check_cancel(): return
            
            for i, q in enumerate(config.python_questions.difficulties):
                await emit(make_event(
                    "node_start",
                    f"python_q{i+1}",
                    f"Generating Python question {i+1} ({q.level.value})",
                ))
                await asyncio.sleep(0.4)
                if await check_cancel(): return
                await emit(make_event(
                    "question_generated",
                    f"python_q{i+1}",
                    f"Generated Python Q{i+1}",
                    section="Python",
                    question_num=i+1,
                    difficulty=q.level.value,
                ))
                await emit(make_event("node_end", f"python_q{i+1}", f"Python question {i+1} complete"))
            
            await emit(make_event("node_start", "validate_python", "Validating Python questions"))
            await asyncio.sleep(0.3)
            if await check_cancel(): return
            await emit(make_event("validation_result", "validate_python", "Python validation passed", passed=True))
            await emit(make_event("node_end", "validate_python", "Python validated"))
            
            await emit(make_event("node_start", "condition_python", "Checking Python validation"))
            await asyncio.sleep(0.1)
            await emit(make_event("node_end", "condition_python", "Python validation passed"))
            
            await emit(make_event("node_start", "export_python", "Exporting Python notebooks"))
            await asyncio.sleep(0.2)
            if await check_cancel(): return
            notebooks.append({"filename": f"{domain}/02_Python.py", "is_solution": False})
            notebooks.append({"filename": f"{domain}/Solutions/02_Python_Solution.py", "is_solution": True})
            await emit(make_event("notebook_generated", "export_python", f"Generated Python notebook", filename=f"{domain}/02_Python.py", is_solution=False))
            await emit(make_event("notebook_generated", "export_python", f"Generated Python solution", filename=f"{domain}/Solutions/02_Python_Solution.py", is_solution=True))
            await emit(make_event("node_end", "export_python", "Python notebooks exported"))

        # Spark branch
        if len(config.spark_questions.difficulties) > 0:
            await emit(make_event("node_start", "run_spark_branch", "Starting Spark branch"))
            await asyncio.sleep(0.2)
            if await check_cancel(): return
            
            for i, q in enumerate(config.spark_questions.difficulties):
                await emit(make_event(
                    "node_start",
                    f"spark_q{i+1}",
                    f"Generating Spark question {i+1} ({q.level.value})",
                ))
                await asyncio.sleep(0.4)
                if await check_cancel(): return
                await emit(make_event(
                    "question_generated",
                    f"spark_q{i+1}",
                    f"Generated Spark Q{i+1}",
                    section="Spark",
                    question_num=i+1,
                    difficulty=q.level.value,
                ))
                await emit(make_event("node_end", f"spark_q{i+1}", f"Spark question {i+1} complete"))
            
            await emit(make_event("node_start", "validate_spark", "Validating Spark questions"))
            await asyncio.sleep(0.3)
            if await check_cancel(): return
            await emit(make_event("validation_result", "validate_spark", "Spark validation passed", passed=True))
            await emit(make_event("node_end", "validate_spark", "Spark validated"))
            
            await emit(make_event("node_start", "condition_spark", "Checking Spark validation"))
            await asyncio.sleep(0.1)
            await emit(make_event("node_end", "condition_spark", "Spark validation passed"))
            
            await emit(make_event("node_start", "export_spark", "Exporting Spark notebooks"))
            await asyncio.sleep(0.2)
            if await check_cancel(): return
            notebooks.append({"filename": f"{domain}/03_Spark.py", "is_solution": False})
            notebooks.append({"filename": f"{domain}/Solutions/03_Spark_Solution.py", "is_solution": True})
            await emit(make_event("notebook_generated", "export_spark", f"Generated Spark notebook", filename=f"{domain}/03_Spark.py", is_solution=False))
            await emit(make_event("notebook_generated", "export_spark", f"Generated Spark solution", filename=f"{domain}/Solutions/03_Spark_Solution.py", is_solution=True))
            await emit(make_event("node_end", "export_spark", "Spark notebooks exported"))

        # Parallel split end
        await emit(make_event("node_end", "parallel_split", "All branches complete"))

        # Consolidate
        await emit(make_event("node_start", "consolidate", "Consolidating artifacts"))
        await asyncio.sleep(0.3)
        if await check_cancel(): return
        await emit(make_event("node_end", "consolidate", "Artifacts consolidated"))

        # Generate Rubric
        await emit(make_event("node_start", "export_notebooks", "Generating final notebooks"))
        await asyncio.sleep(0.3)
        if await check_cancel(): return
        notebooks.insert(0, {"filename": f"{domain}/00_Dataset_Setup.py", "is_solution": False})
        await emit(make_event("notebook_generated", "export_notebooks", f"Generated dataset notebook", filename=f"{domain}/00_Dataset_Setup.py", is_solution=False))
        await emit(make_event("node_end", "export_notebooks", "Notebooks exported"))

        # Workflow end
        await emit(make_event(
            "workflow_end",
            content="Workflow completed successfully",
            success=True,
            notebooks=[nb["filename"] for nb in notebooks],
        ))

        # Send completion message
        await websocket.send_json({"type": "complete"})

    except StopIteration:
        pass  # Client disconnected
    except Exception as e:
        try:
            await websocket.send_json({"type": "error", "message": str(e)})
        except Exception:
            pass


# =============================================================================
# Non-streaming Event Collection (for POST /agent/generate)
# =============================================================================


async def generate_collect_events(
    config: AgentConfigIn,
    mock: bool = False,
) -> tuple[list[dict], list[dict]]:
    """Run agent and collect all events without streaming.
    
    Returns:
        Tuple of (events, notebooks) where:
        - events: List of all streaming events
        - notebooks: List of notebook info dicts
    """
    from .app_config import get_app_config
    
    config_dict = config.model_dump()
    app_config = get_app_config()
    
    # Override dataset.output_path from app_config
    if "dataset" in config_dict:
        config_dict["dataset"]["output_path"] = app_config.dataset_path
    
    if mock:
        # Mock mode - generate events without real agent
        events = []
        notebooks = []
        execution_id = str(uuid.uuid4())
        
        def make_event(event_type: str, node_name: str = None, content: str = None, **metadata):
            return {
                "event_type": event_type,
                "event_id": str(uuid.uuid4()),
                "timestamp": datetime.utcnow().isoformat(),
                "node_name": node_name,
                "content": content,
                "metadata": {"execution_id": execution_id, **metadata},
            }
        
        # Create mock events
        events.append(make_event("workflow_start", content="Starting mock workflow"))
        events.append(make_event("workflow_end", content="Mock workflow complete", success=True, notebooks=[]))
        
        return events, notebooks
    
    # Real mode - run agent in process and collect events
    execution = create_execution(config_dict)
    execution_id = execution["id"]
    update_execution(execution_id, status="RUNNING")
    
    output_dir_databricks = app_config.output_dir
    mp_queue: MPQueue = MPQueue()
    
    all_events: list[dict] = []
    notebooks: list[dict] = []
    
    # Run agent in a separate process
    agent_process = Process(
        target=run_agent_process,
        args=(
            config_dict,
            config.output_dir_local,
            output_dir_databricks,
            mp_queue,
            execution_id,
        ),
        daemon=True,
    )
    agent_process.start()
    
    success = False
    error_message = None
    workspace_folder_url_from_event: str | None = None
    rubric_url_from_event: str | None = None
    rubric_filename_from_event: str | None = None
    
    try:
        # Collect all events
        while True:
            try:
                event = mp_queue.get(timeout=1.0)
                if event is None:
                    break
                all_events.append(event)
                
                if event.get("event_type") == "notebook_generated":
                    metadata = event.get("metadata", {})
                    notebooks.append({
                        "filename": metadata.get("filename", ""),
                        "path": metadata.get("workspace_path", ""),
                        "is_solution": metadata.get("is_solution", False),
                        "workspace_url": metadata.get("workspace_url", ""),
                    })
                
                if event.get("event_type") == "workflow_end":
                    end_meta = event.get("metadata", {})
                    success = end_meta.get("success", False)
                    if end_meta.get("workspace_folder_url"):
                        workspace_folder_url_from_event = end_meta["workspace_folder_url"]
                    if end_meta.get("rubric_url"):
                        rubric_url_from_event = end_meta["rubric_url"]
                    if end_meta.get("rubric_filename"):
                        rubric_filename_from_event = end_meta["rubric_filename"]
                elif event.get("event_type") == "workflow_error":
                    error_message = event.get("content", "Unknown error")
                    
            except Empty:
                if not agent_process.is_alive():
                    break
    finally:
        if agent_process.is_alive():
            agent_process.terminate()
            agent_process.join(timeout=5)
        
        # Compute final status
        node_statuses, node_logs = compute_node_data_from_events(all_events)
        final_status = "COMPLETED" if success else "FAILED"
        
        workspace_folder_url = (
            workspace_folder_url_from_event
            or _build_workspace_folder_url(output_dir_databricks)
        )

        update_execution(
            execution_id,
            status=final_status,
            logs=all_events,
            notebooks=notebooks,
            workspace_folder=workspace_folder_url,
            rubric_url=rubric_url_from_event or None,
            rubric_filename=rubric_filename_from_event or None,
            error_message=error_message,
            node_statuses=node_statuses,
            node_logs=node_logs,
        )
    
    return all_events, notebooks
