"""Configuration and DSPy LM setup for the Live Coding Agent."""

from pathlib import Path

import dspy
from databricks.sdk import WorkspaceClient
from dotenv import load_dotenv
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

# Load environment variables from .env file
# Searches current directory and parent directories
load_dotenv()


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(extra="ignore")

    # LLM endpoint configuration
    databricks_llm_endpoint: str = Field(
        default="databricks-meta-llama-3-3-70b-instruct",
        description="Databricks Model Serving endpoint name",
    )

    # Cluster for validation
    databricks_cluster_id: str = Field(
        default="",
        description="Databricks cluster ID for code execution",
    )

    # Output configuration
    output_dir: Path = Field(
        default=Path("./output"),
        description="Directory for generated notebooks",
    )

    # Generation configuration
    max_retries: int = Field(
        default=3,
        description="Maximum retries for validation failures",
    )


settings = Settings()

_configured_llm_endpoint: str | None = None


def _normalize_endpoint(endpoint: str) -> str:
    """Ensure endpoint has the 'databricks/' prefix."""
    return endpoint if endpoint.startswith("databricks/") else f"databricks/{endpoint}"


def get_workspace_client() -> WorkspaceClient:
    """Get a configured Databricks WorkspaceClient."""
    return WorkspaceClient()


def get_configured_llm_endpoint() -> str:
    """Get the LLM endpoint that was configured via configure_dspy().

    Returns:
        The full endpoint name (e.g., 'databricks/databricks-claude-opus-4-5')
        or the settings default if not yet configured.
    """
    return _configured_llm_endpoint or _normalize_endpoint(settings.databricks_llm_endpoint)


def configure_dspy() -> dspy.LM:
    """Configure DSPy with Databricks Model Serving endpoint.

    Uses environment variables for authentication:
    - DATABRICKS_API_KEY: API token for authentication
    - DATABRICKS_API_BASE: Base URL for the serving endpoint
    - DATABRICKS_LLM_ENDPOINT: Model endpoint name (e.g., databricks/databricks-claude-opus-4-5)

    Returns:
        The configured DSPy LM instance.

    Note:
        The endpoint name is stored and can be retrieved via get_configured_llm_endpoint().
    """
    global _configured_llm_endpoint
    from .logger import log_info

    endpoint = _normalize_endpoint(settings.databricks_llm_endpoint)
    _configured_llm_endpoint = endpoint

    lm = dspy.LM(model=endpoint)
    dspy.configure(lm=lm)
    log_info(f"[blue]DSPy LLM:[/blue] {endpoint}")

    return lm
