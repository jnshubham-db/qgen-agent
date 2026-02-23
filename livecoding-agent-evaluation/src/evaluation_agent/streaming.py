"""Streaming events module for live evaluation agent output.

Defines event types for streaming node execution status, LLM reasoning,
and evaluation results to a UI client.
"""

import json
import threading
import uuid
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Optional


class EventType(str, Enum):
    """Types of streaming events the evaluation agent can emit."""

    WORKFLOW_START = "workflow_start"
    WORKFLOW_END = "workflow_end"
    WORKFLOW_ERROR = "workflow_error"

    NODE_START = "node_start"
    NODE_END = "node_end"
    NODE_ERROR = "node_error"

    LLM_START = "llm_start"
    LLM_THINKING = "llm_thinking"
    LLM_RESPONSE = "llm_response"
    LLM_END = "llm_end"

    EVALUATION_START = "evaluation_start"
    EVALUATION_RESULT = "evaluation_result"
    JUDGE_START = "judge_start"
    JUDGE_RESULT = "judge_result"
    SUMMARY_GENERATED = "summary_generated"

    PROGRESS = "progress"
    STATUS = "status"


@dataclass
class AgentEvent:
    """Structured event for streaming to UI."""

    event_type: EventType
    node_name: Optional[str] = None
    content: Optional[str] = None
    metadata: dict[str, Any] = field(default_factory=dict)
    timestamp: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    event_id: str = field(default_factory=lambda: str(uuid.uuid4()))

    def to_dict(self) -> dict[str, Any]:
        return {
            "event_type": self.event_type.value,
            "event_id": self.event_id,
            "timestamp": self.timestamp,
            "node_name": self.node_name,
            "content": self.content,
            "metadata": self.metadata,
        }

    def to_json(self) -> str:
        return json.dumps(self.to_dict())

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "AgentEvent":
        return cls(
            event_type=EventType(data["event_type"]),
            node_name=data.get("node_name"),
            content=data.get("content"),
            metadata=data.get("metadata", {}),
            timestamp=data.get("timestamp", datetime.utcnow().isoformat()),
            event_id=data.get("event_id", str(uuid.uuid4())),
        )


class EventEmitter:
    """Helper class to emit structured events during workflow execution."""

    def __init__(self):
        self._events: list[AgentEvent] = []
        self._callbacks: list[callable] = []

    @property
    def events(self) -> list[AgentEvent]:
        return self._events.copy()

    def add_callback(self, callback: callable) -> None:
        self._callbacks.append(callback)

    def _emit(self, event: AgentEvent) -> AgentEvent:
        self._events.append(event)
        for callback in self._callbacks:
            callback(event)
        return event

    def emit(
        self,
        event_type: EventType,
        node_name: Optional[str] = None,
        content: Optional[str] = None,
        **metadata,
    ) -> AgentEvent:
        event = AgentEvent(
            event_type=event_type,
            node_name=node_name,
            content=content,
            metadata=metadata,
        )
        return self._emit(event)

    def emit_workflow_start(self, config_summary: dict) -> AgentEvent:
        return self.emit(
            EventType.WORKFLOW_START,
            content="Starting evaluation workflow",
            config=config_summary,
        )

    def emit_workflow_end(self, success: bool, final_score: float, **extra) -> AgentEvent:
        content = "Evaluation completed successfully" if success else "Evaluation completed with errors"
        return self.emit(
            EventType.WORKFLOW_END,
            content=content,
            success=success,
            final_score=final_score,
            **extra,
        )

    def emit_workflow_error(self, error: str) -> AgentEvent:
        return self.emit(
            EventType.WORKFLOW_ERROR,
            content=f"Workflow error: {error}",
            error=error,
        )

    def emit_node_start(self, node_name: str, description: Optional[str] = None) -> AgentEvent:
        return self.emit(
            EventType.NODE_START,
            node_name=node_name,
            content=description or f"Starting {node_name}",
        )

    def emit_node_end(self, node_name: str, **metadata) -> AgentEvent:
        return self.emit(
            EventType.NODE_END,
            node_name=node_name,
            content=f"Completed {node_name}",
            **metadata,
        )

    def emit_node_error(self, node_name: str, error: str) -> AgentEvent:
        return self.emit(
            EventType.NODE_ERROR,
            node_name=node_name,
            content=f"Error in {node_name}: {error}",
            error=error,
        )

    def emit_llm_start(
        self,
        signature: str,
        inputs: dict,
        node_name: Optional[str] = None,
        call_id: Optional[str] = None,
    ) -> AgentEvent:
        effective_node = node_name if node_name is not None else get_current_node()
        effective_call_id = call_id if call_id is not None else str(uuid.uuid4())
        return self.emit(
            EventType.LLM_START,
            node_name=effective_node,
            content=f"Calling LLM with {signature}",
            signature=signature,
            inputs={k: str(v)[:200] for k, v in inputs.items()},
            call_id=effective_call_id,
        )

    def emit_llm_thinking(
        self,
        reasoning: str,
        signature: Optional[str] = None,
        node_name: Optional[str] = None,
        call_id: Optional[str] = None,
    ) -> AgentEvent:
        effective_node = node_name if node_name is not None else get_current_node()
        metadata = {"signature": signature}
        if call_id:
            metadata["call_id"] = call_id
        return self.emit(
            EventType.LLM_THINKING,
            node_name=effective_node,
            content=reasoning,
            **metadata,
        )

    def emit_llm_response(
        self,
        response: str,
        signature: Optional[str] = None,
        node_name: Optional[str] = None,
        call_id: Optional[str] = None,
    ) -> AgentEvent:
        effective_node = node_name if node_name is not None else get_current_node()
        metadata = {"signature": signature}
        if call_id:
            metadata["call_id"] = call_id
        return self.emit(
            EventType.LLM_RESPONSE,
            node_name=effective_node,
            content=response[:500] if response else "",
            **metadata,
        )

    def emit_llm_end(
        self,
        signature: str,
        duration_ms: Optional[int] = None,
        node_name: Optional[str] = None,
        call_id: Optional[str] = None,
        error: Optional[str] = None,
    ) -> AgentEvent:
        effective_node = node_name if node_name is not None else get_current_node()
        metadata = {"signature": signature}
        if duration_ms is not None:
            metadata["duration_ms"] = duration_ms
        if call_id:
            metadata["call_id"] = call_id
        if error:
            metadata["error"] = error
        content = "LLM call completed" if not error else f"LLM call failed: {error}"
        return self.emit(
            EventType.LLM_END,
            node_name=effective_node,
            content=content,
            **metadata,
        )

    def emit_evaluation_start(self, section: str) -> AgentEvent:
        return self.emit(
            EventType.EVALUATION_START,
            node_name=f"evaluate_{section.lower()}",
            content=f"Starting evaluation for {section}",
            section=section,
        )

    def emit_evaluation_result(
        self,
        section: str,
        total_obtained: float,
        total_max: float,
    ) -> AgentEvent:
        return self.emit(
            EventType.EVALUATION_RESULT,
            node_name=f"evaluate_{section.lower()}",
            content=f"{section} evaluation: {total_obtained}/{total_max}",
            section=section,
            total_obtained=total_obtained,
            total_max=total_max,
        )

    def emit_judge_start(self, section: str, attempt: int) -> AgentEvent:
        return self.emit(
            EventType.JUDGE_START,
            node_name=f"judge_{section.lower()}",
            content=f"Judge reviewing {section} (attempt {attempt})",
            section=section,
            attempt=attempt,
        )

    def emit_judge_result(
        self,
        section: str,
        valid: bool,
        attempt: int,
        comments: str = "",
    ) -> AgentEvent:
        status = "accepted" if valid else "rejected"
        return self.emit(
            EventType.JUDGE_RESULT,
            node_name=f"judge_{section.lower()}",
            content=f"Judge {status} {section} evaluation (attempt {attempt})",
            section=section,
            valid=valid,
            attempt=attempt,
            comments=comments,
        )

    def emit_summary_generated(self) -> AgentEvent:
        return self.emit(
            EventType.SUMMARY_GENERATED,
            node_name="summarize",
            content="Evaluation summary generated",
        )

    def emit_progress(self, current: int, total: int, message: Optional[str] = None) -> AgentEvent:
        percent = int((current / total) * 100) if total > 0 else 0
        return self.emit(
            EventType.PROGRESS,
            content=message or f"Progress: {current}/{total} ({percent}%)",
            current=current,
            total=total,
            percent=percent,
        )

    def emit_status(self, message: str, level: str = "info") -> AgentEvent:
        return self.emit(EventType.STATUS, content=message, level=level)


_global_emitter: Optional[EventEmitter] = None
_node_context_local = threading.local()


def get_emitter() -> EventEmitter:
    global _global_emitter
    if _global_emitter is None:
        _global_emitter = EventEmitter()
    return _global_emitter


def set_emitter(emitter: EventEmitter) -> None:
    global _global_emitter
    _global_emitter = emitter


def reset_emitter() -> EventEmitter:
    global _global_emitter
    _global_emitter = EventEmitter()
    return _global_emitter


def set_current_node(node_name: Optional[str]) -> None:
    """Set the current node context for LLM event tracking (thread-local)."""
    _node_context_local.current_node = node_name


def get_current_node() -> Optional[str]:
    """Get the current node context for LLM events (thread-local)."""
    return getattr(_node_context_local, "current_node", None)


class NodeContext:
    """Context manager for tracking current node during execution.

    Usage:
        with NodeContext("evaluate_sql"):
            result = evaluator(notebook, rubric)
    """

    def __init__(self, node_name: str):
        self.node_name = node_name
        self._previous_node: Optional[str] = None

    def __enter__(self):
        self._previous_node = get_current_node()
        set_current_node(self.node_name)
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        set_current_node(self._previous_node)
        return False
