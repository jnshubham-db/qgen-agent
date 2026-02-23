"""Streaming events module for live agent output.

Defines event types for streaming node execution status, LLM reasoning,
tool calls, and results to a UI client.
"""

import json
import threading
import uuid
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Generator, Optional


class EventType(str, Enum):
    """Types of streaming events the agent can emit."""
    
    # Workflow lifecycle events
    WORKFLOW_START = "workflow_start"
    WORKFLOW_END = "workflow_end"
    WORKFLOW_ERROR = "workflow_error"
    
    # Node lifecycle events
    NODE_START = "node_start"
    NODE_END = "node_end"
    NODE_ERROR = "node_error"
    
    # LLM/DSPy events
    LLM_START = "llm_start"
    LLM_THINKING = "llm_thinking"
    LLM_RESPONSE = "llm_response"
    LLM_END = "llm_end"
    
    # Tool/Job execution events
    TOOL_CALL = "tool_call"
    TOOL_RUNNING = "tool_running"
    TOOL_RESULT = "tool_result"
    TOOL_ERROR = "tool_error"
    
    # Generation events
    QUESTION_GENERATED = "question_generated"
    VALIDATION_START = "validation_start"
    VALIDATION_RESULT = "validation_result"
    FIX_START = "fix_start"
    FIX_APPLIED = "fix_applied"
    FIX_FAILED = "fix_failed"
    
    # Output events
    NOTEBOOK_GENERATED = "notebook_generated"
    SECTION_COMPLETE = "section_complete"
    
    # Progress events
    PROGRESS = "progress"
    STATUS = "status"


@dataclass
class AgentEvent:
    """Structured event for streaming to UI.
    
    Each event contains:
    - event_type: The type of event (from EventType enum)
    - node_name: Which workflow node generated this event
    - content: Human-readable description
    - metadata: Additional structured data
    - timestamp: When the event occurred
    - event_id: Unique identifier for this event
    """
    
    event_type: EventType
    node_name: Optional[str] = None
    content: Optional[str] = None
    metadata: dict[str, Any] = field(default_factory=dict)
    timestamp: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    event_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    
    def to_dict(self) -> dict[str, Any]:
        """Convert event to dictionary for JSON serialization."""
        return {
            "event_type": self.event_type.value,
            "event_id": self.event_id,
            "timestamp": self.timestamp,
            "node_name": self.node_name,
            "content": self.content,
            "metadata": self.metadata,
        }
    
    def to_json(self) -> str:
        """Convert event to JSON string."""
        return json.dumps(self.to_dict())
    
    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "AgentEvent":
        """Create event from dictionary."""
        return cls(
            event_type=EventType(data["event_type"]),
            node_name=data.get("node_name"),
            content=data.get("content"),
            metadata=data.get("metadata", {}),
            timestamp=data.get("timestamp", datetime.utcnow().isoformat()),
            event_id=data.get("event_id", str(uuid.uuid4())),
        )


class EventEmitter:
    """Helper class to emit structured events during workflow execution.
    
    Usage:
        emitter = EventEmitter()
        
        # Emit events
        emitter.emit_node_start("generate_sql")
        emitter.emit_llm_thinking("Analyzing the schema...")
        emitter.emit_node_end("generate_sql", questions=5)
        
        # Get all events
        for event in emitter.events:
            yield event
    """
    
    def __init__(self):
        self._events: list[AgentEvent] = []
        self._callbacks: list[callable] = []
    
    @property
    def events(self) -> list[AgentEvent]:
        """Get all emitted events."""
        return self._events.copy()
    
    def add_callback(self, callback: callable) -> None:
        """Add a callback to be invoked when events are emitted."""
        self._callbacks.append(callback)
    
    def _emit(self, event: AgentEvent) -> AgentEvent:
        """Internal emit method."""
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
        """Emit a generic event."""
        event = AgentEvent(
            event_type=event_type,
            node_name=node_name,
            content=content,
            metadata=metadata,
        )
        return self._emit(event)
    
    # Workflow lifecycle
    def emit_workflow_start(self, config_summary: dict) -> AgentEvent:
        """Emit workflow start event."""
        return self.emit(
            EventType.WORKFLOW_START,
            content="Starting notebook generation workflow",
            config=config_summary,
        )
    
    def emit_workflow_end(
        self,
        success: bool,
        notebooks: list[str],
        workspace_folder_url: Optional[str] = None,
        sections_fixed: Optional[list[str]] = None,
        **extra,
    ) -> AgentEvent:
        """Emit workflow end event.
        
        Args:
            success: Whether the workflow completed successfully
            notebooks: List of generated notebook filenames
            workspace_folder_url: URL to the workspace folder containing notebooks
            sections_fixed: List of section names that were fixed after initial failure
            **extra: Additional metadata to include in the event
        """
        if success and sections_fixed:
            content = f"Workflow completed successfully (fixed: {', '.join(sections_fixed)})"
        elif success:
            content = "Workflow completed successfully"
        else:
            content = "Workflow completed with errors"
            
        return self.emit(
            EventType.WORKFLOW_END,
            content=content,
            success=success,
            notebooks=notebooks,
            workspace_folder_url=workspace_folder_url,
            sections_fixed=sections_fixed or [],
            **extra,
        )
    
    def emit_workflow_error(self, error: str) -> AgentEvent:
        """Emit workflow error event."""
        return self.emit(
            EventType.WORKFLOW_ERROR,
            content=f"Workflow error: {error}",
            error=error,
        )
    
    # Node lifecycle
    def emit_node_start(self, node_name: str, description: Optional[str] = None) -> AgentEvent:
        """Emit node start event."""
        return self.emit(
            EventType.NODE_START,
            node_name=node_name,
            content=description or f"Starting {node_name}",
        )
    
    def emit_node_end(self, node_name: str, **metadata) -> AgentEvent:
        """Emit node end event."""
        return self.emit(
            EventType.NODE_END,
            node_name=node_name,
            content=f"Completed {node_name}",
            **metadata,
        )
    
    def emit_node_error(self, node_name: str, error: str) -> AgentEvent:
        """Emit node error event."""
        return self.emit(
            EventType.NODE_ERROR,
            node_name=node_name,
            content=f"Error in {node_name}: {error}",
            error=error,
        )
    
    # LLM/DSPy events
    def emit_llm_start(
        self,
        signature: str,
        inputs: dict,
        node_name: Optional[str] = None,
        call_id: Optional[str] = None,
    ) -> AgentEvent:
        """Emit LLM call start event.
        
        Args:
            signature: The DSPy signature name
            inputs: Input values for the LLM call
            node_name: Optional node name override. If not provided, uses current node context.
            call_id: Unique identifier for this LLM call, shared across all related events
                     (llm_start, llm_thinking, llm_response, llm_end for the same call).
                     If not provided, a new UUID will be generated.
        
        Returns:
            The emitted AgentEvent (check event.metadata["call_id"] to get the call_id)
        """
        # Use provided node_name or fall back to current node context
        effective_node = node_name if node_name is not None else get_current_node()
        # Generate call_id if not provided
        effective_call_id = call_id if call_id is not None else str(uuid.uuid4())
        return self.emit(
            EventType.LLM_START,
            node_name=effective_node,
            content=f"Calling LLM with {signature}",
            signature=signature,
            inputs={k: str(v)[:200] for k, v in inputs.items()},  # Truncate for display
            call_id=effective_call_id,
        )
    
    def emit_llm_thinking(
        self,
        reasoning: str,
        signature: Optional[str] = None,
        node_name: Optional[str] = None,
        call_id: Optional[str] = None,
    ) -> AgentEvent:
        """Emit LLM reasoning/thinking event.
        
        Args:
            reasoning: The LLM's chain-of-thought reasoning
            signature: Optional signature name
            node_name: Optional node name override. If not provided, uses current node context.
            call_id: Unique identifier linking this to the corresponding llm_start event.
        """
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
        """Emit LLM response event.
        
        Args:
            response: The LLM's response content
            signature: Optional signature name
            node_name: Optional node name override. If not provided, uses current node context.
            call_id: Unique identifier linking this to the corresponding llm_start event.
        """
        effective_node = node_name if node_name is not None else get_current_node()
        metadata = {"signature": signature}
        if call_id:
            metadata["call_id"] = call_id
        return self.emit(
            EventType.LLM_RESPONSE,
            node_name=effective_node,
            content=response[:500] if response else "",  # Truncate for display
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
        """Emit LLM call end event.
        
        Args:
            signature: The DSPy signature name
            duration_ms: Optional duration of the LLM call in milliseconds
            node_name: Optional node name override. If not provided, uses current node context.
            call_id: Unique identifier linking this to the corresponding llm_start event.
            error: Optional error message if the LLM call failed.
        """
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
    
    # Tool/Job events
    def emit_tool_call(
        self,
        tool_name: str,
        job_id: Optional[int] = None,
        parameters: Optional[dict] = None,
        run_url: Optional[str] = None,
    ) -> AgentEvent:
        """Emit tool/job call event.
        
        Args:
            tool_name: Name of the tool being called
            job_id: Optional Databricks job ID
            parameters: Optional parameters passed to the job
            run_url: Optional full URL to the job run in Databricks workspace
        """
        metadata = {
            "job_id": job_id,
            "parameters": parameters or {},
        }
        if run_url:
            metadata["run_url"] = run_url
        return self.emit(
            EventType.TOOL_CALL,
            node_name=tool_name,
            content=f"Calling tool: {tool_name}",
            **metadata,
        )
    
    def emit_tool_running(
        self,
        tool_name: str,
        run_id: int,
        status: str,
        run_url: Optional[str] = None,
    ) -> AgentEvent:
        """Emit tool running status event.
        
        Args:
            tool_name: Name of the tool
            run_id: Databricks job run ID
            status: Current run status
            run_url: Optional full URL to the job run in Databricks workspace
        """
        metadata = {
            "run_id": run_id,
            "status": status,
        }
        if run_url:
            metadata["run_url"] = run_url
        return self.emit(
            EventType.TOOL_RUNNING,
            node_name=tool_name,
            content=f"Job running: {status}",
            **metadata,
        )
    
    def emit_tool_result(
        self,
        tool_name: str,
        success: bool,
        output: Optional[str] = None,
        run_id: Optional[int] = None,
        run_url: Optional[str] = None,
    ) -> AgentEvent:
        """Emit tool result event.
        
        Args:
            tool_name: Name of the tool
            success: Whether the tool execution succeeded
            output: Optional output message
            run_id: Optional Databricks job run ID
            run_url: Optional full URL to the job run in Databricks workspace
        """
        metadata = {
            "success": success,
            "output": output,
            "run_id": run_id,
        }
        if run_url:
            metadata["run_url"] = run_url
        return self.emit(
            EventType.TOOL_RESULT,
            node_name=tool_name,
            content=f"Tool {'succeeded' if success else 'failed'}: {tool_name}",
            **metadata,
        )
    
    def emit_tool_error(
        self,
        tool_name: str,
        error: str,
        run_url: Optional[str] = None,
    ) -> AgentEvent:
        """Emit tool error event.
        
        Args:
            tool_name: Name of the tool
            error: Error message
            run_url: Optional full URL to the job run in Databricks workspace
        """
        metadata = {"error": error}
        if run_url:
            metadata["run_url"] = run_url
        return self.emit(
            EventType.TOOL_ERROR,
            node_name=tool_name,
            content=f"Tool error: {error}",
            **metadata,
        )
    
    # Generation events
    def emit_question_generated(
        self,
        section: str,
        question_num: int,
        question_text: str,
        difficulty: str,
    ) -> AgentEvent:
        """Emit question generated event."""
        return self.emit(
            EventType.QUESTION_GENERATED,
            node_name=f"generate_{section.lower()}",
            content=f"Generated {section} Q{question_num}: {question_text[:100]}...",
            section=section,
            question_num=question_num,
            question_text=question_text,
            difficulty=difficulty,
        )
    
    def emit_validation_start(self, section: str, validator_type: str) -> AgentEvent:
        """Emit validation start event."""
        return self.emit(
            EventType.VALIDATION_START,
            node_name=f"validate_{section.lower()}",
            content=f"Validating {section} with {validator_type}",
            section=section,
            validator_type=validator_type,
        )
    
    def emit_validation_result(
        self,
        section: str,
        question_num: int,
        passed: bool,
        error: Optional[str] = None,
        retry_attempt: int = 0,
        is_final: bool = False,
    ) -> AgentEvent:
        """Emit validation result event.
        
        Args:
            section: Section name (SQL, Python, Spark)
            question_num: Question number (0 for all questions combined)
            passed: Whether validation passed
            error: Error message if validation failed
            retry_attempt: Current retry attempt number (0 for first attempt)
            is_final: Whether this is the final validation result (after all retries or success)
        """
        status = "passed" if passed else "failed"
        if retry_attempt > 0:
            content = f"{section} Q{question_num} validation {status} (attempt {retry_attempt + 1})"
        else:
            content = f"{section} Q{question_num} validation {status}"
        return self.emit(
            EventType.VALIDATION_RESULT,
            node_name=f"validate_{section.lower()}",
            content=content,
            section=section,
            question_num=question_num,
            passed=passed,
            error=error,
            retry_attempt=retry_attempt,
            is_final=is_final,
        )
    
    def emit_fix_start(
        self,
        section: str,
        retry_attempt: int,
        max_retries: int,
        error_message: str,
    ) -> AgentEvent:
        """Emit fix start event when beginning code fix attempt.
        
        Args:
            section: The section being fixed (SQL, Python, Spark)
            retry_attempt: Current retry attempt number (1-based)
            max_retries: Maximum number of retries allowed
            error_message: The error message being fixed (truncated for display)
        """
        return self.emit(
            EventType.FIX_START,
            node_name=f"fix_{section.lower()}",
            content=f"Fixing {section} code (attempt {retry_attempt}/{max_retries})",
            section=section,
            retry_attempt=retry_attempt,
            max_retries=max_retries,
            error_preview=error_message[:500] if error_message else "",
        )
    
    def emit_fix_applied(
        self,
        section: str,
        question_num: int,
        explanation: str,
    ) -> AgentEvent:
        """Emit fix applied event."""
        return self.emit(
            EventType.FIX_APPLIED,
            node_name=f"fix_{section.lower()}",
            content=f"Fixed {section} Q{question_num}: {explanation[:100]}",
            section=section,
            question_num=question_num,
            explanation=explanation,
        )
    
    def emit_fix_failed(
        self,
        section: str,
        question_num: int,
        error: str,
    ) -> AgentEvent:
        """Emit fix failed event when code fix attempt fails.
        
        Args:
            section: The section being fixed (SQL, Python, Spark)
            question_num: The question number that failed to fix
            error: The error message from the fix attempt
        """
        return self.emit(
            EventType.FIX_FAILED,
            node_name=f"fix_{section.lower()}",
            content=f"Failed to fix {section} Q{question_num}: {error[:100]}",
            section=section,
            question_num=question_num,
            error=error,
        )
    
    # Output events
    def emit_notebook_generated(
        self,
        filename: str,
        is_solution: bool,
        workspace_path: Optional[str] = None,
        workspace_url: Optional[str] = None,
    ) -> AgentEvent:
        """Emit notebook generated event.
        
        Args:
            filename: Name of the notebook file
            is_solution: Whether this is an answer/solution notebook
            workspace_path: Full Databricks workspace path to the notebook
            workspace_url: Full URL to the notebook in Databricks workspace
        """
        return self.emit(
            EventType.NOTEBOOK_GENERATED,
            node_name="export_notebooks",
            content=f"Generated {'solution' if is_solution else 'notebook'}: {filename}",
            filename=filename,
            is_solution=is_solution,
            workspace_path=workspace_path,
            workspace_url=workspace_url,
        )
    
    def emit_section_complete(
        self,
        section: str,
        passed: bool,
        questions: int,
        retries: int,
        fixed_after_retry: bool = False,
    ) -> AgentEvent:
        """Emit section complete event.
        
        Args:
            section: Section name (SQL, Python, Spark)
            passed: Whether validation ultimately passed
            questions: Number of questions in section
            retries: Number of retry attempts made
            fixed_after_retry: Whether the section passed after a fix was applied
        """
        if passed and retries > 0:
            status = "passed (after fix)"
        elif passed:
            status = "passed"
        else:
            status = "failed"
            
        return self.emit(
            EventType.SECTION_COMPLETE,
            node_name=section.lower(),
            content=f"{section} section complete: {status}",
            section=section,
            passed=passed,
            questions=questions,
            retries=retries,
            fixed_after_retry=fixed_after_retry,
        )
    
    # Progress events
    def emit_progress(
        self,
        current: int,
        total: int,
        message: Optional[str] = None,
    ) -> AgentEvent:
        """Emit progress event."""
        percent = int((current / total) * 100) if total > 0 else 0
        return self.emit(
            EventType.PROGRESS,
            content=message or f"Progress: {current}/{total} ({percent}%)",
            current=current,
            total=total,
            percent=percent,
        )
    
    def emit_status(self, message: str, level: str = "info") -> AgentEvent:
        """Emit status message event."""
        return self.emit(
            EventType.STATUS,
            content=message,
            level=level,
        )


# Global emitter instance for workflow-wide event collection
_global_emitter: Optional[EventEmitter] = None

# Thread-local context for tracking current node name
# Using threading.local() to ensure parallel branches don't interfere with each other
_node_context_local = threading.local()


def get_emitter() -> EventEmitter:
    """Get the global event emitter."""
    global _global_emitter
    if _global_emitter is None:
        _global_emitter = EventEmitter()
    return _global_emitter


def set_emitter(emitter: EventEmitter) -> None:
    """Set the global event emitter."""
    global _global_emitter
    _global_emitter = emitter


def reset_emitter() -> EventEmitter:
    """Reset and return a new global event emitter."""
    global _global_emitter
    _global_emitter = EventEmitter()
    return _global_emitter


def set_current_node(node_name: Optional[str]) -> None:
    """Set the current node context for LLM event tracking (thread-local).
    
    This allows LLM events to know which workflow node they're being called from.
    Should be called at the start of each node and cleared at the end.
    
    Uses thread-local storage to support parallel branch execution where
    each branch runs in its own thread and should have independent context.
    
    Args:
        node_name: The name of the current node, or None to clear
    """
    _node_context_local.current_node = node_name


def get_current_node() -> Optional[str]:
    """Get the current node context for LLM events (thread-local).
    
    Returns:
        The name of the current workflow node, or None if not set
    """
    return getattr(_node_context_local, 'current_node', None)


class NodeContext:
    """Context manager for tracking current node during execution.
    
    Usage:
        with NodeContext("generate_sql"):
            # All LLM events emitted here will include node_name="generate_sql"
            result = generator(schema, difficulty)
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
