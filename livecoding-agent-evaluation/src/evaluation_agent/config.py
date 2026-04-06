"""Configuration and DSPy LM setup for the Evaluation Agent."""

from pathlib import Path

import dspy
from databricks.sdk import WorkspaceClient
from dotenv import load_dotenv, find_dotenv
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

# Try to load .env from current directory / parent directories first.
# Fall back to the .env bundled inside the package directory.
_pkg_env = Path(__file__).resolve().parent / ".env"
_found_env = find_dotenv(usecwd=True)
if _found_env:
    load_dotenv(_found_env)
elif _pkg_env.exists():
    load_dotenv(_pkg_env)


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(extra="ignore")

    databricks_llm_endpoint: str = Field(
        default="databricks-meta-llama-3-3-70b-instruct",
        description="Databricks Model Serving endpoint name",
    )

    max_judge_retries: int = Field(
        default=3,
        description="Maximum judge re-evaluation attempts",
    )

    output_dir: Path = Field(
        default=Path("./output"),
        description="Directory for evaluation output files",
    )


settings = Settings()

_configured_llm_endpoint: str | None = None


def get_workspace_client() -> WorkspaceClient:
    """Get a configured Databricks WorkspaceClient."""
    return WorkspaceClient()


def get_configured_llm_endpoint() -> str:
    """Get the LLM endpoint that was configured via configure_dspy()."""
    global _configured_llm_endpoint
    if _configured_llm_endpoint:
        return _configured_llm_endpoint

    endpoint = settings.databricks_llm_endpoint
    if not endpoint.startswith("databricks/"):
        endpoint = f"databricks/{endpoint}"
    return endpoint


def configure_dspy() -> dspy.LM:
    """Configure DSPy with Databricks Model Serving endpoint.

    Uses environment variables for authentication:
    - DATABRICKS_API_KEY: API token for authentication
    - DATABRICKS_API_BASE: Base URL for the serving endpoint
    - DATABRICKS_LLM_ENDPOINT: Model endpoint name

    Returns:
        The configured DSPy LM instance.
    """
    global _configured_llm_endpoint
    from .logger import log_info

    endpoint = settings.databricks_llm_endpoint
    if not endpoint.startswith("databricks/"):
        endpoint = f"databricks/{endpoint}"

    _configured_llm_endpoint = endpoint

    lm = dspy.LM(model=endpoint)
    dspy.configure(lm=lm)

    log_info(f"[blue]DSPy LLM:[/blue] {endpoint}")

    return lm
