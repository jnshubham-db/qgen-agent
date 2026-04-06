"""Agent service for running the evaluation agent with WebSocket streaming.

This module provides:
- WebSocket streaming for real-time evaluation events
- Execution history management (JSON-based)
- Cancel support for running evaluations
- Debug mode: saves raw streaming logs to JSON file

Mirrors agent_service.py but for the evaluation-agent package.
"""

import asyncio
import uuid
from datetime import datetime
from multiprocessing import Process, Queue as MPQueue
from queue import Empty
from typing import Optional
import threading

from fastapi import WebSocket

from .eval_history_service import create_execution, get_execution, update_execution, upload_result_to_workspace
from .eval_models import EvalConfigIn


# =============================================================================
# Global Process Registry (separate from coding agent)
# =============================================================================

_eval_running_processes: dict[str, tuple[Process, threading.Event, MPQueue, dict]] = {}
_eval_process_lock = threading.Lock()


def register_process(
    execution_id: str,
    process: Process,
    cancel_event: threading.Event,
    mp_queue: Optional[MPQueue] = None,
    config_dict: Optional[dict] = None,
) -> None:
    with _eval_process_lock:
        _eval_running_processes[execution_id] = (process, cancel_event, mp_queue, config_dict or {})


def unregister_process(execution_id: str) -> None:
    with _eval_process_lock:
        _eval_running_processes.pop(execution_id, None)


def get_running_process_info(execution_id: str):
    with _eval_process_lock:
        return _eval_running_processes.get(execution_id)


def cancel_execution(execution_id: str) -> bool:
    with _eval_process_lock:
        if execution_id not in _eval_running_processes:
            return False

        process, cancel_event, mp_queue, _ = _eval_running_processes[execution_id]
        cancel_event.set()

        if process.is_alive():
            process.terminate()
            process.join(timeout=5)
            if process.is_alive():
                process.kill()
                process.join(timeout=2)

        del _eval_running_processes[execution_id]
        return True


def get_running_execution_id() -> Optional[str]:
    with _eval_process_lock:
        for exec_id, (process, _, _, _) in _eval_running_processes.items():
            if process.is_alive():
                return exec_id
        return None


# =============================================================================
# Node Name Mapping for Evaluation Workflow
# =============================================================================

EVAL_NODE_NAME_TO_ID = {
    "upload_dbc": "upload_dbc",
    "map_notebooks": "map_notebooks",
    "read_notebooks_and_rubric": "read_notebooks",
    "fork": "fork",
    "run_sql_evaluation": "eval_sql",
    "run_python_evaluation": "eval_python",
    "run_scala_evaluation": "eval_scala",
    "run_spark_evaluation": "eval_spark",
    "summarize": "summarize",
    "calculate_score": "calculate_score",
    "fail": "fail",
    "evaluate_sql": "eval_sql",
    "evaluate_python": "eval_python",
    "evaluate_scala": "eval_scala",
    "evaluate_spark": "eval_spark",
    "judge_sql": "judge_sql",
    "judge_python": "judge_python",
    "judge_scala": "judge_scala",
    "judge_spark": "judge_spark",
}


def map_eval_node_to_graph_id(node_name: str | None) -> str | None:
    if not node_name:
        return None

    if node_name in EVAL_NODE_NAME_TO_ID:
        return EVAL_NODE_NAME_TO_ID[node_name]

    lower = node_name.lower()
    if "sql" in lower:
        return "eval_sql"
    if "python" in lower:
        return "eval_python"
    if "scala" in lower:
        return "eval_scala"
    if "spark" in lower:
        return "eval_spark"
    if "upload" in lower or "dbc" in lower:
        return "upload_dbc"
    if "map" in lower and "notebook" in lower:
        return "map_notebooks"
    if "read" in lower and "notebook" in lower:
        return "read_notebooks"
    if "summar" in lower:
        return "summarize"
    if "score" in lower:
        return "calculate_score"

    return None


def compute_eval_node_data_from_events(events: list[dict]) -> tuple[dict[str, str], dict[str, list[dict]]]:
    """Compute node statuses and per-node logs from evaluation events."""
    node_statuses: dict[str, str] = {}
    node_logs: dict[str, list[dict]] = {}

    for event in events:
        event_type = event.get("event_type", "")
        node_name = event.get("node_name")
        metadata = event.get("metadata", {})

        node_id = map_eval_node_to_graph_id(node_name)

        if event_type == "workflow_start":
            node_statuses["start"] = "success"
            node_logs.setdefault("start", []).append(event)
            continue

        if event_type == "workflow_end":
            node_statuses["end"] = "success" if metadata.get("success") else "error"
            node_logs.setdefault("end", []).append(event)
            continue

        if event_type == "workflow_error":
            node_statuses["end"] = "error"
            node_logs.setdefault("end", []).append(event)
            continue

        if node_id:
            node_logs.setdefault(node_id, []).append(event)

        if event_type == "node_start" and node_id:
            node_statuses[node_id] = "running"
            if node_id in ("eval_sql", "eval_python", "eval_scala", "eval_spark"):
                node_statuses["fork"] = "success"

        elif event_type == "node_end" and node_id:
            if node_statuses.get(node_id) != "error":
                node_statuses[node_id] = "success"
            if node_id in ("eval_sql", "eval_python", "eval_scala", "eval_spark"):
                section = node_id.replace("eval_", "")
                judge_node = f"judge_{section}"
                if node_statuses.get(judge_node) != "error":
                    node_statuses[judge_node] = "success"
                retry_node = f"retry_{section}"
                if node_statuses.get(retry_node) == "running":
                    node_statuses[retry_node] = "success"

        elif event_type == "node_error" and node_id:
            node_statuses[node_id] = "error"
            if node_id in ("eval_sql", "eval_python", "eval_scala", "eval_spark"):
                section = node_id.replace("eval_", "")
                retry_node = f"retry_{section}"
                if node_statuses.get(retry_node) == "running":
                    node_statuses[retry_node] = "error"

        elif event_type == "evaluation_start":
            section = str(metadata.get("section", "")).lower()
            eval_node = f"eval_{section}" if section else node_id
            if eval_node:
                node_statuses[eval_node] = "running"

        elif event_type == "evaluation_result":
            section = str(metadata.get("section", "")).lower()
            eval_node = f"eval_{section}" if section else node_id
            if eval_node:
                node_statuses[eval_node] = "success"

        elif event_type == "judge_start":
            section = str(metadata.get("section", "")).lower()
            judge_node = f"judge_{section}" if section else node_id
            if judge_node:
                node_statuses[judge_node] = "running"
                node_logs.setdefault(judge_node, []).append(event)

        elif event_type == "judge_result":
            section = str(metadata.get("section", "")).lower()
            valid = metadata.get("valid", False)
            judge_node = f"judge_{section}" if section else node_id
            if judge_node:
                node_statuses[judge_node] = "success" if valid else "retrying"
                node_logs.setdefault(judge_node, []).append(event)
            if section:
                if valid:
                    retry_node = f"retry_{section}"
                    if node_statuses.get(retry_node) == "running":
                        node_statuses[retry_node] = "success"
                else:
                    retry_node = f"retry_{section}"
                    node_statuses[retry_node] = "running"
                    node_logs.setdefault(retry_node, []).append(event)
                    eval_node = f"eval_{section}"
                    node_statuses[eval_node] = "running"

        elif event_type == "summary_generated":
            node_statuses["summarize"] = "success"

    return node_statuses, node_logs


# =============================================================================
# Event Queue
# =============================================================================


class EventQueue:
    def __init__(self, mp_queue: MPQueue):
        self._queue = mp_queue
        self._closed = False

    def close(self) -> None:
        self._closed = True
        self._queue.put(None)

    async def get_async(self, timeout: float = 0.1) -> Optional[dict]:
        try:
            return self._queue.get_nowait()
        except Empty:
            await asyncio.sleep(timeout)
            try:
                return self._queue.get_nowait()
            except Empty:
                return None


# =============================================================================
# Agent Process Runner
# =============================================================================


def run_eval_agent_process(
    config: dict,
    rubric_json_path: str,
    mp_queue: MPQueue,
    execution_id: str,
) -> None:
    """Run the evaluation agent in a separate process."""
    try:
        from evaluation_agent.config import configure_dspy, get_configured_llm_endpoint
        from evaluation_agent.graph.workflow import WorkflowError, run_agent
        from evaluation_agent.models import EvaluationConfig
        from evaluation_agent.streaming import reset_emitter

        emitter = reset_emitter()

        def emit_to_queue(event):
            event_dict = event.to_dict()
            MAX_CONTENT_SIZE = 50000
            if event_dict.get("content") and len(str(event_dict["content"])) > MAX_CONTENT_SIZE:
                event_dict["content"] = str(event_dict["content"])[:MAX_CONTENT_SIZE] + "... [truncated]"
            if event_dict.get("metadata"):
                for key, value in list(event_dict["metadata"].items()):
                    if isinstance(value, str) and len(value) > MAX_CONTENT_SIZE:
                        event_dict["metadata"][key] = value[:MAX_CONTENT_SIZE] + "... [truncated]"
            mp_queue.put(event_dict)

        emitter.add_callback(emit_to_queue)

        from livecoding_agent_app.backend.app_config import get_app_config

        configure_dspy()
        llm_endpoint = get_configured_llm_endpoint()

        app_config = get_app_config()
        eval_settings = app_config.eval

        eval_config = EvaluationConfig(
            dbc_file_path=config["dbc_file_path"],
            rubric_file_path=rubric_json_path,
            candidate_name=config["candidate_name"],
            dest_dir=eval_settings.dest_dir,
            max_judge_retries=eval_settings.max_judge_retries,
            interviewer_email=config.get("interviewer_email", ""),
        )

        emitter.emit_status(f"LLM: {llm_endpoint}", level="info")

        run_agent(eval_config)

    except ImportError as e:
        import traceback
        error_tb = traceback.format_exc()
        print(f"[Eval Agent Process] ImportError: {e}\n{error_tb}")
        mp_queue.put({
            "event_type": "workflow_error",
            "event_id": str(uuid.uuid4()),
            "timestamp": datetime.utcnow().isoformat(),
            "node_name": None,
            "content": f"evaluation-agent not installed: {e}",
            "metadata": {"error": str(e), "traceback": error_tb, "execution_id": execution_id},
        })
    except WorkflowError as e:
        mp_queue.put({
            "event_type": "workflow_error",
            "event_id": str(uuid.uuid4()),
            "timestamp": datetime.utcnow().isoformat(),
            "node_name": None,
            "content": f"Workflow cancelled: {e}",
            "metadata": {"error": str(e), "execution_id": execution_id},
        })
    except Exception as e:
        import traceback
        error_tb = traceback.format_exc()
        print(f"[Eval Agent Process] Exception: {e}\n{error_tb}")
        mp_queue.put({
            "event_type": "workflow_error",
            "event_id": str(uuid.uuid4()),
            "timestamp": datetime.utcnow().isoformat(),
            "node_name": None,
            "content": f"Workflow error: {e}",
            "metadata": {"error": str(e), "traceback": error_tb, "execution_id": execution_id},
        })
    finally:
        print(f"[Eval Agent Process] Finishing execution {execution_id}")
        mp_queue.put(None)


# =============================================================================
# WebSocket Streaming
# =============================================================================


async def generate_eval_with_websocket(
    websocket: WebSocket,
    config: EvalConfigIn,
    rubric_json_path: str,
    interviewer_email: str = "",
) -> None:
    """Run evaluation with WebSocket streaming."""
    config_dict = config.model_dump()
    config_dict["interviewer_email"] = interviewer_email

    execution = create_execution(config_dict)
    execution_id = execution["id"]
    update_execution(execution_id, status="RUNNING")

    mp_queue: MPQueue = MPQueue()
    event_queue = EventQueue(mp_queue)
    all_events: list[dict] = []
    start_time = datetime.utcnow()

    cancel_event = threading.Event()

    agent_process = Process(
        target=run_eval_agent_process,
        args=(config_dict, rubric_json_path, mp_queue, execution_id),
        daemon=True,
    )
    agent_process.start()
    register_process(execution_id, agent_process, cancel_event, mp_queue, config_dict)

    success = False
    error_message = None
    process_alive = True
    was_cancelled = False
    received_workflow_end = False

    HEARTBEAT_INTERVAL_SECONDS = 5
    last_heartbeat = datetime.utcnow()
    heartbeat_count = 0

    try:
        while process_alive or not mp_queue.empty():
            try:
                message = await asyncio.wait_for(websocket.receive_json(), timeout=0.01)
                if message.get("type") == "cancel":
                    cancel_event.set()
                    was_cancelled = True
                    error_message = "Execution cancelled by user"
                    await websocket.send_json({"type": "cancelled", "execution_id": execution_id})
                    break
            except asyncio.TimeoutError:
                pass
            except Exception:
                break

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

            event = await event_queue.get_async(timeout=0.05)

            if event is None:
                process_alive = agent_process.is_alive()
                if not process_alive:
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

                    exit_code = agent_process.exitcode
                    if exit_code != 0 and not received_workflow_end:
                        error_message = f"Agent process exited unexpectedly (exit code: {exit_code})"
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

            if event.get("event_type") == "workflow_end":
                success = event.get("metadata", {}).get("success", False)
                received_workflow_end = True
            elif event.get("event_type") == "workflow_error":
                error_message = event.get("content", "Unknown error")
                received_workflow_end = True

            try:
                await websocket.send_json({"type": "event", "data": event})
            except Exception:
                break

        try:
            await websocket.send_json({"type": "complete"})
        except Exception:
            pass

    finally:
        end_time = datetime.utcnow()
        duration = int((end_time - start_time).total_seconds())

        unregister_process(execution_id)

        if agent_process.is_alive():
            agent_process.terminate()
            agent_process.join(timeout=5)
            if agent_process.is_alive():
                agent_process.kill()
                agent_process.join(timeout=2)

        node_statuses, node_logs = compute_eval_node_data_from_events(all_events)

        if was_cancelled:
            final_status = "CANCELLED"
        elif success:
            final_status = "COMPLETED"
        else:
            final_status = "FAILED"

        # Extract result from workflow_end event
        result_data = None
        for evt in reversed(all_events):
            if evt.get("event_type") == "workflow_end" and evt.get("metadata", {}).get("success"):
                result_data = evt.get("metadata", {})
                break

        update_execution(
            execution_id,
            status=final_status,
            duration_seconds=duration,
            logs=all_events,
            error_message=error_message,
            node_statuses=node_statuses,
            node_logs=node_logs,
            result=result_data,
        )

        if final_status == "COMPLETED" and result_data:
            upload_result_to_workspace(execution_id, result_data)


async def resume_eval_websocket_stream(
    websocket: WebSocket,
    execution_id: str,
) -> None:
    """Resume streaming events for an existing evaluation execution."""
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

    await websocket.send_json({"type": "resumed", "execution_id": execution_id})

    execution = get_execution(execution_id)
    if execution and execution.get("logs"):
        for event in execution.get("logs", []):
            try:
                await websocket.send_json({"type": "event", "data": event})
            except Exception:
                return

    HEARTBEAT_INTERVAL_SECONDS = 5
    last_heartbeat = datetime.utcnow()
    heartbeat_count = 0

    try:
        while agent_process.is_alive() or not mp_queue.empty():
            try:
                message = await asyncio.wait_for(websocket.receive_json(), timeout=0.01)
                if message.get("type") == "cancel":
                    cancel_event.set()
                    await websocket.send_json({"type": "cancelled", "execution_id": execution_id})
                    break
            except asyncio.TimeoutError:
                pass
            except Exception:
                break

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

            try:
                event = mp_queue.get_nowait()
                if event is None:
                    break
                try:
                    await websocket.send_json({"type": "event", "data": event})
                except Exception:
                    mp_queue.put(event)
                    break
            except Empty:
                await asyncio.sleep(0.05)

        try:
            await websocket.send_json({"type": "complete"})
        except Exception:
            pass

    except Exception as e:
        try:
            await websocket.send_json({"type": "error", "message": str(e)})
        except Exception:
            pass


# =============================================================================
# Mock Streaming for UI Development
# =============================================================================


async def generate_eval_mock_websocket(
    websocket: WebSocket,
    config: EvalConfigIn,
) -> None:
    """Mock streaming for evaluation UI development."""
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

    try:
        await emit(make_event("workflow_start", content="Starting evaluation workflow",
                              config={"candidate": config.candidate_name, "rubric_set": config.rubric_set_name}))
        await asyncio.sleep(0.3)

        # Preparation phase
        for node in ["upload_dbc", "map_notebooks", "read_notebooks_and_rubric"]:
            await emit(make_event("node_start", node, f"Starting {node}"))
            await asyncio.sleep(0.5)
            await emit(make_event("node_end", node, f"Completed {node}"))

        # Parallel evaluation phase
        for section in ["sql", "python", "spark"]:
            node_name = f"run_{section}_evaluation"
            await emit(make_event("node_start", node_name, f"Starting {section} evaluation"))
            await asyncio.sleep(0.3)

            await emit(make_event("evaluation_start", f"evaluate_{section}",
                                  f"Evaluating {section}", section=section.upper()))
            await asyncio.sleep(0.8)
            await emit(make_event("evaluation_result", f"evaluate_{section}",
                                  f"{section} evaluated", section=section.upper(),
                                  total_obtained=75, total_max=100))

            await emit(make_event("judge_start", f"judge_{section}",
                                  f"Judge reviewing {section}", section=section.upper(), attempt=1))
            await asyncio.sleep(0.5)
            await emit(make_event("judge_result", f"judge_{section}",
                                  f"Judge accepted {section}", section=section.upper(),
                                  valid=True, attempt=1))

            await emit(make_event("node_end", node_name, f"Completed {section} evaluation"))

        # Post-evaluation
        await emit(make_event("node_start", "summarize", "Generating summary"))
        await asyncio.sleep(0.5)
        await emit(make_event("summary_generated", "summarize", "Summary generated"))
        await emit(make_event("node_end", "summarize", "Summary complete"))

        await emit(make_event("node_start", "calculate_score", "Calculating final score"))
        await asyncio.sleep(0.3)
        await emit(make_event("node_end", "calculate_score", "Score calculated"))

        await emit(make_event("workflow_end", content="Evaluation completed",
                              success=True, final_score=75))

        await websocket.send_json({"type": "complete"})

    except StopIteration:
        pass
    except Exception as e:
        try:
            await websocket.send_json({"type": "error", "message": str(e)})
        except Exception:
            pass
