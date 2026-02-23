"""DSPy streaming integration for capturing Chain-of-Thought reasoning.

Wraps DSPy modules to capture and emit reasoning/thinking events
for streaming to the UI during evaluation.
"""

import functools
import time
import uuid
from contextlib import contextmanager
from typing import Any, Callable, Generator, Optional, TypeVar

import dspy

from .streaming import AgentEvent, EventEmitter, EventType, get_emitter

T = TypeVar("T")


class StreamingChainOfThought(dspy.ChainOfThought):
    """ChainOfThought wrapper that emits reasoning events."""

    def __init__(self, signature, **kwargs):
        super().__init__(signature, **kwargs)
        self._signature_name = getattr(signature, "__name__", str(signature))

    def forward(self, **kwargs) -> dspy.Prediction:
        """Execute with reasoning event emission.

        Generates a unique call_id shared across all LLM events for this call,
        allowing correlation of related events in parallel execution.
        """
        from .streaming import get_current_node

        emitter = get_emitter()
        call_id = str(uuid.uuid4())
        captured_node = get_current_node()

        emitter.emit_llm_start(
            self._signature_name,
            {k: str(v)[:100] for k, v in kwargs.items()},
            node_name=captured_node,
            call_id=call_id,
        )

        start_time = time.time()

        try:
            result = super().forward(**kwargs)

            duration_ms = int((time.time() - start_time) * 1000)

            if hasattr(result, "reasoning") and result.reasoning:
                emitter.emit_llm_thinking(
                    result.reasoning,
                    signature=self._signature_name,
                    node_name=captured_node,
                    call_id=call_id,
                )

            output_summary = ""
            if hasattr(result, "_store"):
                for key, value in result._store.items():
                    if key != "reasoning" and value:
                        output_summary = str(value)[:200]
                        break

            if output_summary:
                emitter.emit_llm_response(
                    output_summary,
                    signature=self._signature_name,
                    node_name=captured_node,
                    call_id=call_id,
                )

            emitter.emit_llm_end(
                self._signature_name,
                duration_ms=duration_ms,
                node_name=captured_node,
                call_id=call_id,
            )

            return result

        except Exception as e:
            emitter.emit_llm_end(
                self._signature_name,
                node_name=captured_node,
                call_id=call_id,
                error=str(e),
            )
            raise


def wrap_dspy_module(module: dspy.Module) -> dspy.Module:
    """Wrap a DSPy module to emit streaming events for all ChainOfThought calls."""
    for name, value in vars(module).items():
        if isinstance(value, dspy.ChainOfThought):
            signature = None
            try:
                signature = getattr(value, "signature", None)
            except AttributeError:
                pass

            if signature is None:
                try:
                    if hasattr(value, "predict") and hasattr(value.predict, "signature"):
                        signature = value.predict.signature
                except AttributeError:
                    pass

            if signature is None:
                try:
                    signature = getattr(value, "extended_signature", None)
                except AttributeError:
                    pass

            if signature is not None:
                setattr(module, name, StreamingChainOfThought(signature))
        elif isinstance(value, dspy.Module):
            wrap_dspy_module(value)

    return module


class DSPyEventCapture:
    """Context manager to capture DSPy events during execution."""

    def __init__(self):
        self.events: list[AgentEvent] = []
        self._emitter = None
        self._original_callback_count = 0

    def __enter__(self):
        self._emitter = get_emitter()
        self._original_callback_count = len(self._emitter._callbacks)
        self._emitter.add_callback(self._capture_event)
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self._emitter and len(self._emitter._callbacks) > self._original_callback_count:
            self._emitter._callbacks = self._emitter._callbacks[: self._original_callback_count]
        return False

    def _capture_event(self, event: AgentEvent):
        if event.event_type in [
            EventType.LLM_START,
            EventType.LLM_THINKING,
            EventType.LLM_RESPONSE,
            EventType.LLM_END,
        ]:
            self.events.append(event)


@contextmanager
def streaming_dspy_context() -> Generator[list[AgentEvent], None, None]:
    """Context manager for capturing DSPy events during execution."""
    capture = DSPyEventCapture()
    with capture:
        yield capture.events
