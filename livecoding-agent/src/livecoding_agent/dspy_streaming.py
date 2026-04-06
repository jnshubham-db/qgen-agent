"""DSPy streaming integration for capturing Chain-of-Thought reasoning.

This module provides wrappers around DSPy modules to capture and emit
reasoning/thinking events for streaming to the UI.

Usage:
    from livecoding_agent.dspy_streaming import StreamingChainOfThought
    
    cot = StreamingChainOfThought(MySignature)
    result = cot(input_field="value")
"""

import time
import uuid

import dspy

from .streaming import get_emitter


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
