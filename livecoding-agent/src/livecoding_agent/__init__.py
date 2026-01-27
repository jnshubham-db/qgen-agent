"""Live Coding Notebook Generator Agent.

An AI-powered agent that generates Databricks live-coding notebooks
for SQL, Python, and Spark interview rounds.

Usage:
    CLI:
        # Configure workspace (one-time setup for Databricks validation)
        livecoding configure
        
        # Generate notebooks locally
        livecoding generate --config config.json
        
        # Start FastAPI server with SSE streaming
        livecoding serve --port 8000
        
    Python:
        from livecoding_agent import LiveCodingAgent
        agent = LiveCodingAgent(config)
        result = agent.run({"output_dir": "./output"})
        
    FastAPI Server (with SSE streaming):
        # Start server
        livecoding serve --port 8000
        
        # Or programmatically
        from livecoding_agent.server import app, run_server
        run_server(port=8000)
        
        # Client usage:
        # POST /generate/stream with config to get SSE events
        # GET /health to check server status
"""

__version__ = "0.1.0"

from .agent import LiveCodingAgent
from .models import AgentConfig, AgentOutput

# Lazy imports for optional modules
def __getattr__(name):
    """Lazy import optional modules."""
    if name == "EventEmitter":
        from .streaming import EventEmitter
        return EventEmitter
    elif name == "AgentEvent":
        from .streaming import AgentEvent
        return AgentEvent
    elif name == "StreamingChainOfThought":
        from .dspy_streaming import StreamingChainOfThought
        return StreamingChainOfThought
    elif name == "wrap_dspy_module":
        from .dspy_streaming import wrap_dspy_module
        return wrap_dspy_module
    elif name == "app":
        from .server import app
        return app
    elif name == "run_server":
        from .server import run_server
        return run_server
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")

__all__ = [
    "LiveCodingAgent",
    "AgentConfig",
    "AgentOutput",
    "EventEmitter",
    "AgentEvent",
    "StreamingChainOfThought",
    "wrap_dspy_module",
    "app",
    "run_server",
    "__version__",
]
