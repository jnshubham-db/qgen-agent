"""Pydantic models for Evaluation Agent API.

This module defines request/response models for:
- Evaluation configuration
- Rubric set management
- Evaluation execution history
"""

from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, Field

from .models import ExecutionStatus


class EvalConfigIn(BaseModel):
    """Input model for evaluation agent configuration.
    
    Only contains per-run fields (candidate, rubric, DBC file).
    Paths (dest_dir) and agent settings (max_judge_retries) come from
    the eval settings in app config.
    """

    candidate_name: str = Field(description="Name of the candidate being evaluated")
    rubric_set_name: str = Field(description="Name of the rubric set to use")
    dbc_file_path: str = Field(description="Server-side path to the uploaded .dbc file")


class RubricSetOut(BaseModel):
    """Output model for a rubric set."""

    name: str
    filename: str
    sections: list[str] = Field(default_factory=list)
    total_points: dict[str, float] = Field(default_factory=dict)
    created_at: Optional[str] = None
    updated_at: Optional[str] = None


class RubricSetListOut(BaseModel):
    """List of rubric sets."""

    items: list[RubricSetOut]
    total: int


class RubricSetCreateIn(BaseModel):
    """Input model for creating a rubric set."""

    name: str = Field(description="Display name for the rubric set")
    data: dict[str, Any] = Field(description="Rubric JSON data")


class RubricSetUpdateIn(BaseModel):
    """Input model for updating a rubric set."""

    name: Optional[str] = Field(default=None, description="New display name")
    data: Optional[dict[str, Any]] = Field(default=None, description="Updated rubric JSON data")


class EvalExecutionHistoryOut(BaseModel):
    """Output model for evaluation execution history."""

    id: str
    timestamp: datetime
    config: dict[str, Any]
    status: ExecutionStatus
    duration_seconds: Optional[int] = None
    logs: list[dict[str, Any]] = Field(default_factory=list)
    error_message: Optional[str] = None
    node_statuses: dict[str, str] = Field(default_factory=dict)
    node_logs: dict[str, list[dict[str, Any]]] = Field(default_factory=dict)
    result: Optional[dict[str, Any]] = None


class EvalExecutionListOut(BaseModel):
    """Paginated list of evaluation executions."""

    items: list[EvalExecutionHistoryOut]
    total: int
    limit: int
    offset: int
