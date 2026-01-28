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

# Module-level storage for the configured LLM endpoint
_configured_llm_endpoint: str | None = None


def get_workspace_client() -> WorkspaceClient:
    """Get a configured Databricks WorkspaceClient.
    Uses env variable DATABRICKS_CONFIG_PROFILE to get the profile name.
    And workspaceClient() default uses profile name."""
    return WorkspaceClient()


def get_configured_llm_endpoint() -> str:
    """Get the LLM endpoint that was configured via configure_dspy().
    
    Returns:
        The full endpoint name (e.g., 'databricks/databricks-claude-opus-4-5')
        or the settings default if not yet configured.
    """
    global _configured_llm_endpoint
    if _configured_llm_endpoint:
        return _configured_llm_endpoint
    
    # Fall back to settings
    endpoint = settings.databricks_llm_endpoint
    if not endpoint.startswith("databricks/"):
        endpoint = f"databricks/{endpoint}"
    return endpoint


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
    
    endpoint = settings.databricks_llm_endpoint
    if not endpoint.startswith("databricks/"):
        endpoint = f"databricks/{endpoint}"
    
    # Store for later access
    _configured_llm_endpoint = endpoint

    lm = dspy.LM(model=endpoint)
    dspy.configure(lm=lm)
    
    # Log the configured LLM to console
    log_info(f"[blue]DSPy LLM:[/blue] {endpoint}")
    
    return lm
