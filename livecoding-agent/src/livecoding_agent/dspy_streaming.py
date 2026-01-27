"""DSPy streaming integration for capturing Chain-of-Thought reasoning.

This module provides wrappers around DSPy modules to capture and emit
reasoning/thinking events for streaming to the UI.

DSPy's ChainOfThought produces a 'reasoning' field that contains the
model's step-by-step thinking. This module captures that and emits it
as streaming events.

Usage:
    from livecoding_agent.dspy_streaming import StreamingChainOfThought
    
    # Wrap a signature with streaming support
    cot = StreamingChainOfThought(MySignature)
    result = cot(input_field="value")
    # Reasoning is automatically emitted to the global emitter
    
    # Or use the context manager for explicit control
    with streaming_dspy_context() as events:
        result = my_dspy_module(input="value")
        for event in events:
            yield event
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
    """ChainOfThought wrapper that emits reasoning events.
    
    This wrapper captures the reasoning from DSPy's ChainOfThought
    and emits it as a streaming event.
    
    Example:
        from livecoding_agent.dspy_streaming import StreamingChainOfThought
        
        class MySignature(dspy.Signature):
            question: str = dspy.InputField()
            answer: str = dspy.OutputField()
        
        cot = StreamingChainOfThought(MySignature)
        result = cot(question="What is 2+2?")
        # result.reasoning is automatically emitted as an event
    """
    
    def __init__(self, signature, **kwargs):
        super().__init__(signature, **kwargs)
        self._signature_name = getattr(signature, "__name__", str(signature))
    
    def forward(self, **kwargs) -> dspy.Prediction:
        """Execute with reasoning event emission.
        
        Generates a unique call_id that is shared across all LLM events
        (llm_start, llm_thinking, llm_response, llm_end) for this call,
        allowing correlation of related events even when multiple LLM
        calls happen in parallel.
        
        Captures the node context at call start and uses it for all events,
        ensuring consistent attribution even if the context changes during
        the LLM call (e.g., in parallel execution scenarios).
        """
        from .streaming import get_current_node
        
        emitter = get_emitter()
        
        # Generate a unique call_id to correlate all events from this LLM call
        call_id = str(uuid.uuid4())
        
        # Capture the node context at the start of the call
        # This ensures all events for this LLM call are attributed to the same node,
        # even if the global/thread-local context changes during execution
        captured_node = get_current_node()
        
        # Emit LLM start event with call_id and explicit node_name
        emitter.emit_llm_start(
            self._signature_name,
            {k: str(v)[:100] for k, v in kwargs.items()},
            node_name=captured_node,
            call_id=call_id,
        )
        
        start_time = time.time()
        
        # Call parent forward
        try:
            result = super().forward(**kwargs)
            
            duration_ms = int((time.time() - start_time) * 1000)
            
            # Emit reasoning if present (with same call_id and captured node)
            if hasattr(result, "reasoning") and result.reasoning:
                emitter.emit_llm_thinking(
                    result.reasoning,
                    signature=self._signature_name,
                    node_name=captured_node,
                    call_id=call_id,
                )
            
            # Emit response summary
            # Get the first output field value as summary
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
            
            # Emit LLM end (with same call_id and captured node)
            emitter.emit_llm_end(
                self._signature_name,
                duration_ms=duration_ms,
                node_name=captured_node,
                call_id=call_id,
            )
            
            return result
            
        except Exception as e:
            # Even on error, include call_id and captured node for correlation
            emitter.emit_llm_end(
                self._signature_name,
                node_name=captured_node,
                call_id=call_id,
                error=str(e),
            )
            raise


def wrap_dspy_module(module: dspy.Module) -> dspy.Module:
    """Wrap a DSPy module to emit streaming events for all ChainOfThought calls.
    
    This recursively wraps all ChainOfThought instances within the module.
    
    Args:
        module: DSPy module to wrap
        
    Returns:
        Wrapped module with streaming support
    """
    for name, value in vars(module).items():
        if isinstance(value, dspy.ChainOfThought):
            # Get the signature from the ChainOfThought
            # DSPy 2.5+ uses 'signature' attribute, but older versions may not have it
            # Try multiple ways to get the signature
            signature = None
            try:
                # Try direct attribute access (DSPy 2.4 and earlier)
                signature = getattr(value, 'signature', None)
            except AttributeError:
                pass
            
            if signature is None:
                try:
                    # Try getting from the predict attribute (DSPy 2.5+)
                    if hasattr(value, 'predict') and hasattr(value.predict, 'signature'):
                        signature = value.predict.signature
                except AttributeError:
                    pass
            
            if signature is None:
                try:
                    # Try getting from extended_signature (some DSPy versions)
                    signature = getattr(value, 'extended_signature', None)
                except AttributeError:
                    pass
            
            if signature is not None:
                # Replace with streaming version
                setattr(module, name, StreamingChainOfThought(signature))
            # If we can't get the signature, leave the original ChainOfThought in place
            # This is safer than crashing
        elif isinstance(value, dspy.Module):
            # Recursively wrap nested modules
            wrap_dspy_module(value)
    
    return module


class DSPyEventCapture:
    """Context manager to capture DSPy events during execution.
    
    Example:
        capture = DSPyEventCapture()
        
        with capture:
            result = my_dspy_module(input="value")
        
        for event in capture.events:
            print(event)
    """
    
    def __init__(self):
        self.events: list[AgentEvent] = []
        self._emitter = None
        self._original_callback_count = 0
    
    def __enter__(self):
        self._emitter = get_emitter()
        self._original_callback_count = len(self._emitter._callbacks)
        
        # Add our callback to capture events
        self._emitter.add_callback(self._capture_event)
        
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        # Remove our callback
        if self._emitter and len(self._emitter._callbacks) > self._original_callback_count:
            self._emitter._callbacks = self._emitter._callbacks[:self._original_callback_count]
        return False
    
    def _capture_event(self, event: AgentEvent):
        """Capture LLM-related events."""
        if event.event_type in [
            EventType.LLM_START,
            EventType.LLM_THINKING,
            EventType.LLM_RESPONSE,
            EventType.LLM_END,
        ]:
            self.events.append(event)


@contextmanager
def streaming_dspy_context() -> Generator[list[AgentEvent], None, None]:
    """Context manager for capturing DSPy events during execution.
    
    Yields:
        List that will be populated with events during execution
        
    Example:
        with streaming_dspy_context() as events:
            result = generator(schema, difficulty)
        
        for event in events:
            yield event  # Send to UI
    """
    capture = DSPyEventCapture()
    with capture:
        yield capture.events


def with_streaming(func: Callable[..., T]) -> Callable[..., tuple[T, list[AgentEvent]]]:
    """Decorator to capture DSPy events from a function.
    
    Args:
        func: Function that uses DSPy modules
        
    Returns:
        Wrapped function that returns (result, events)
        
    Example:
        @with_streaming
        def generate_sql(schema, difficulty):
            generator = SQLGenerator()
            return generator(schema, difficulty)
        
        result, events = generate_sql(schema, difficulty)
        for event in events:
            print(event.content)
    """
    @functools.wraps(func)
    def wrapper(*args, **kwargs) -> tuple[T, list[AgentEvent]]:
        with streaming_dspy_context() as events:
            result = func(*args, **kwargs)
        return result, events
    
    return wrapper


def create_streaming_sql_generator():
    """Create a SQL generator with streaming support.
    
    Returns:
        SQLGenerator with ChainOfThought calls wrapped for streaming
    """
    from .modules.sql_generator import SQLGenerator
    generator = SQLGenerator()
    return wrap_dspy_module(generator)


def create_streaming_python_generator():
    """Create a Python generator with streaming support.
    
    Returns:
        PythonGenerator with ChainOfThought calls wrapped for streaming
    """
    from .modules.python_generator import PythonGenerator
    generator = PythonGenerator()
    return wrap_dspy_module(generator)


def create_streaming_spark_generator():
    """Create a Spark generator with streaming support.
    
    Returns:
        SparkGenerator with ChainOfThought calls wrapped for streaming
    """
    from .modules.spark_generator import SparkGenerator
    generator = SparkGenerator()
    return wrap_dspy_module(generator)


def create_streaming_validators():
    """Create all validators with streaming support.
    
    Returns:
        Dict of validator name to wrapped validator
    """
    from .modules.code_validator import (
        SQLCodeValidator,
        PythonCodeValidator,
        SparkCodeValidator,
    )
    
    return {
        "sql": wrap_dspy_module(SQLCodeValidator()),
        "python": wrap_dspy_module(PythonCodeValidator()),
        "spark": wrap_dspy_module(SparkCodeValidator()),
    }


def create_streaming_fixers():
    """Create all code fixers with streaming support.
    
    Returns:
        Dict of fixer name to wrapped fixer
    """
    from .modules.code_fixer import (
        SQLCodeFixer,
        PythonCodeFixer,
        SparkCodeFixer,
    )
    
    return {
        "sql": wrap_dspy_module(SQLCodeFixer()),
        "python": wrap_dspy_module(PythonCodeFixer()),
        "spark": wrap_dspy_module(SparkCodeFixer()),
    }
