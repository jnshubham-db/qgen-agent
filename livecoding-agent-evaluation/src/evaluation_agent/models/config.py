"""Configuration models for the Evaluation Agent."""

from pathlib import Path
from typing import Optional

from pydantic import BaseModel, Field


class EvaluationConfig(BaseModel):
    """Input configuration for running an evaluation."""

    dbc_file_path: str = Field(
        description="Path to the .dbc archive file containing the candidate's answer notebooks",
    )
    rubric_file_path: str = Field(
        description="Path to the rubric JSON file containing grading criteria",
    )
    candidate_name: str = Field(
        description="Name of the candidate being evaluated",
    )
    dest_dir: str = Field(
        default="/Shared/ImportedFromDBC",
        description="Destination directory in the Databricks workspace where the DBC will be expanded",
    )
    max_judge_retries: int = Field(
        default=3,
        description="Maximum number of judge re-evaluation attempts before accepting the result",
    )
    interviewer_email: str = Field(
        default="",
        description="Email address of the interviewer running the evaluation",
    )
