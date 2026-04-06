"""Pydantic models for Q-gen Agent API.

This module defines request/response models for:
- Agent configuration
- Execution history
- Settings management
"""

from datetime import datetime
from enum import Enum
from typing import Any, Optional

from pydantic import BaseModel, Field

from .. import __version__


# =============================================================================
# Version Model
# =============================================================================


class VersionOut(BaseModel):
    version: str

    @classmethod
    def from_metadata(cls):
        return cls(version=__version__)


# =============================================================================
# Enums
# =============================================================================


class ExecutionStatus(str, Enum):
    """Status of an execution."""

    PENDING = "PENDING"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"


class DifficultyLevel(str, Enum):
    """Difficulty level for questions."""

    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


# =============================================================================
# Agent Configuration Models
# =============================================================================


class DifficultyConfig(BaseModel):
    """Configuration for a single question difficulty."""

    level: DifficultyLevel = DifficultyLevel.MEDIUM
    points: int = Field(default=25, ge=0, le=100)


class QuestionCategoryConfig(BaseModel):
    """Configuration for a category of questions (SQL, Python, Spark)."""

    difficulties: list[DifficultyConfig] = Field(default_factory=list)


class DatasetConfig(BaseModel):
    """Configuration for dataset generation.
    
    The output_path default is set to match the volume_base_path/datasets
    structure from app_config. The actual path is overridden at runtime
    from app_config.dataset_path.
    """

    domain: str = Field(default="ecommerce", description="Business domain")
    description: str = Field(
        default="E-commerce platform with customer orders and products",
        description="Dataset description",
    )
    output_path: str = Field(
        default="/Volumes/livecoding_agent/livecoding_agent/qgen_data/datasets",
        description="Databricks volume path for dataset (derived from volume_base_path)",
    )
    large_table_rows: int = Field(default=1000000, ge=1000)
    small_table_rows: int = Field(default=10000, ge=100)
    complex_dataset: bool = Field(default=True)
    generate_third_table: bool = Field(default=False)


class AgentConfigIn(BaseModel):
    """Input model for agent configuration.
    
    Paths are derived from app_config base paths:
    - output_dir_databricks: from workspace_base_path/code
    - dataset.output_path: from volume_base_path/datasets
    """

    dataset: DatasetConfig = Field(default_factory=DatasetConfig)
    sql_questions: QuestionCategoryConfig = Field(default_factory=QuestionCategoryConfig)
    python_questions: QuestionCategoryConfig = Field(default_factory=QuestionCategoryConfig)
    spark_questions: QuestionCategoryConfig = Field(default_factory=QuestionCategoryConfig)
    output_dir_local: str = Field(default="./output")
    output_dir_databricks: str = Field(
        default="/Workspace/app/QgenAgent/code",
        description="Workspace path for notebooks (derived from workspace_base_path)",
    )


# =============================================================================
# Generation Request/Response Models
# =============================================================================


class GenerateRequest(BaseModel):
    """Request to start notebook generation."""

    config: AgentConfigIn = Field(default_factory=AgentConfigIn)


class NotebookInfo(BaseModel):
    """Information about a generated notebook."""

    filename: str
    path: Optional[str] = None
    is_solution: bool = False
    download_url: Optional[str] = None
    workspace_url: Optional[str] = None


class GenerateResponse(BaseModel):
    """Response from non-streaming generation."""

    success: bool
    execution_id: str
    notebooks: list[NotebookInfo] = Field(default_factory=list)
    workspace_folder: Optional[str] = None
    error: Optional[str] = None


# =============================================================================
# Execution History Models
# =============================================================================


class ExecutionHistoryOut(BaseModel):
    """Output model for execution history."""

    id: str
    timestamp: datetime
    config: dict[str, Any]
    status: ExecutionStatus
    duration_seconds: Optional[int] = None
    artifacts: list[str] = Field(default_factory=list)
    logs: list[dict[str, Any]] = Field(default_factory=list)
    workspace_folder: Optional[str] = None
    notebooks: list[NotebookInfo] = Field(default_factory=list)
    error_message: Optional[str] = None
    # Node-level data for graph visualization
    node_statuses: dict[str, str] = Field(default_factory=dict)  # nodeId -> status (idle, running, success, error, retrying)
    node_logs: dict[str, list[dict[str, Any]]] = Field(default_factory=dict)  # nodeId -> list of events


class ExecutionListOut(BaseModel):
    """Paginated list of executions."""

    items: list[ExecutionHistoryOut]
    total: int
    limit: int
    offset: int


# =============================================================================
# Settings Models (read-only from config.json)
# =============================================================================


class AllSettingsOut(BaseModel):
    """Output model for all settings (read from config.json).
    
    New structure with base paths:
    - workspace_base_path: Base path for Workspace artifacts
    - volume_base_path: Base path for Volume data
    - agent: Agent settings (only debug_mode)
    - derived_paths: Computed paths from base paths (read-only)
    """

    workspace_base_path: str = Field(default="/Workspace/app/QgenAgent")
    volume_base_path: str = Field(default="/Volumes/livecoding_agent/livecoding_agent/qgen_data")
    agent: dict[str, Any] = Field(default_factory=dict)
    derived_paths: dict[str, str] = Field(default_factory=dict)


# =============================================================================
# Streaming Event Models
# =============================================================================


class StreamingEvent(BaseModel):
    """Model for SSE streaming events."""

    event_type: str
    event_id: str
    timestamp: str
    node_name: Optional[str] = None
    content: Optional[str] = None
    metadata: dict[str, Any] = Field(default_factory=dict)


# =============================================================================
# Health Check Models
# =============================================================================


class HealthOut(BaseModel):
    """Health check response."""

    status: str = "healthy"
    version: str
    database_connected: bool = True  # Always true with JSON storage
    databricks_connected: bool = False
