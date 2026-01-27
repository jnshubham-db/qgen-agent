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


def get_workspace_client() -> WorkspaceClient:
    """Get a configured Databricks WorkspaceClient.
    Uses env variable DATABRICKS_CONFIG_PROFILE to get the profile name.
    And workspaceClient() default uses profile name."""
    return WorkspaceClient()


def configure_dspy() -> dspy.LM:
    """Configure DSPy with Databricks Model Serving endpoint.

    Uses environment variables for authentication:
    - DATABRICKS_API_KEY: API token for authentication
    - DATABRICKS_API_BASE: Base URL for the serving endpoint
    - DATABRICKS_LLM_ENDPOINT: Model endpoint name (e.g., databricks/databricks-claude-opus-4-5)

    Returns:
        The configured DSPy LM instance.
    """
    endpoint = settings.databricks_llm_endpoint
    if not endpoint.startswith("databricks/"):
        endpoint = f"databricks/{endpoint}"

    lm = dspy.LM(model=endpoint)
    dspy.configure(lm=lm)
    return lm
