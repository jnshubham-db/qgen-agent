"""Pydantic models for input/output validation.

This module provides all models in a flat namespace for backward compatibility.
Models are organized into submodules:
- enums: Difficulty, Domain enums
- constants: Difficulty matrices
- dataset: Dataset-related models (ColumnSchema, TableSchema, DatasetSchema, etc.)
- questions: Question-related models (QuestionAnswer, QuestionConfig, etc.)
- config: AgentConfig
- output: Output models (NotebookOutput, ValidationResult, AgentOutput)
"""

# Enums
from .enums import Difficulty, Domain

# Constants
from .constants import (
    SQL_DIFFICULTY_MATRIX,
    PYTHON_DIFFICULTY_MATRIX,
    SPARK_DIFFICULTY_MATRIX,
)

# Dataset models
from .dataset import (
    ColumnSchema,
    SkewedKeysConfig,
    DataIssues,
    JoinKeyMapping,
    TableRelationship,
    TableSchema,
    DatasetSchema,
    DatasetConfig,
)

# Question models
from .questions import (
    QuestionDifficulty,
    QuestionConfig,
    QuestionAnswer,
    SectionOutput,
)

# Config models
from .config import AgentConfig

# Output models
from .output import (
    NotebookOutput,
    ValidationResult,
    AgentOutput,
)

__all__ = [
    # Enums
    "Difficulty",
    "Domain",
    # Constants
    "SQL_DIFFICULTY_MATRIX",
    "PYTHON_DIFFICULTY_MATRIX",
    "SPARK_DIFFICULTY_MATRIX",
    # Dataset models
    "ColumnSchema",
    "SkewedKeysConfig",
    "DataIssues",
    "JoinKeyMapping",
    "TableRelationship",
    "TableSchema",
    "DatasetSchema",
    "DatasetConfig",
    # Question models
    "QuestionDifficulty",
    "QuestionConfig",
    "QuestionAnswer",
    "SectionOutput",
    # Config models
    "AgentConfig",
    # Output models
    "NotebookOutput",
    "ValidationResult",
    "AgentOutput",
]
