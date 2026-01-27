"""Output-related Pydantic models."""

from typing import Optional

from pydantic import BaseModel, Field

from .dataset import DatasetSchema
from .questions import SectionOutput


class NotebookOutput(BaseModel):
    """Generated notebook output."""

    filename: str = Field(description="Name of the notebook file")
    content: str = Field(description="Notebook content in Python source format")
    section: str = Field(description="Section this notebook belongs to")
    is_answer: bool = Field(description="Whether this is an answer notebook")


class ValidationResult(BaseModel):
    """Result of validating a question-answer pair."""

    passed: bool = Field(description="Whether validation passed")
    error_message: Optional[str] = Field(
        default=None,
        description="Error message if validation failed",
    )
    execution_output: Optional[str] = Field(
        default=None,
        description="Output from execution",
    )
    suggestions: Optional[str] = Field(
        default=None,
        description="Suggestions for fixing the issue",
    )


class AgentOutput(BaseModel):
    """Complete output from the agent."""

    dataset_schema: DatasetSchema = Field(description="The dataset schema used")
    dataset_notebook: NotebookOutput = Field(description="Dataset setup notebook")
    sql_output: SectionOutput = Field(description="SQL section output")
    python_output: SectionOutput = Field(description="Python section output")
    spark_output: SectionOutput = Field(description="Spark section output")
    notebooks: list[NotebookOutput] = Field(
        default_factory=list,
        description="All generated notebook files",
    )
    success: bool = Field(description="Whether all sections passed validation")
