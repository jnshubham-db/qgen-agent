"""Question and answer related Pydantic models."""

from typing import Optional

from pydantic import BaseModel, Field

from .enums import Difficulty


class QuestionDifficulty(BaseModel):
    """Difficulty configuration for a single question."""

    level: Difficulty = Field(description="Difficulty level")
    points: int = Field(default=10, description="Points for this question")
    concepts: list[str] = Field(
        default_factory=list,
        description="Concepts being tested",
    )


class QuestionConfig(BaseModel):
    """Configuration for questions in a section."""

    difficulties: list[QuestionDifficulty] = Field(
        description="Difficulty level for each question"
    )


class QuestionAnswer(BaseModel):
    """A single question-answer pair.
    
    Structure aligned with CUJ:
    - problem_markdown: Full problem statement (used in notebooks)
    - starter_code: Code template for candidate
    - answer_code: Solution code
    - explanation: Solution explanation (shown after answer)
    - solution_hints: Raw hints markdown (shown before answer in answer notebook)
    - problem_metadata: Raw metadata dict for CSV export
    """

    question_number: int = Field(description="Question number in sequence")
    
    # Primary content from signatures
    problem_markdown: str = Field(
        default="",
        description="Full problem statement markdown from signature"
    )
    starter_code: Optional[str] = Field(
        default=None,
        description="Starter code for the candidate",
    )
    answer_code: str = Field(description="The solution code")
    explanation: str = Field(
        default="",
        description="Explanation of the solution (solution_explanation from signature)",
    )
    solution_hints: str = Field(
        default="",
        description="Raw solution hints markdown from signature",
    )
    
    # Parsed metadata
    problem_metadata: dict = Field(
        default_factory=dict,
        description="Raw problem metadata dict from signature for CSV export",
    )
    
    # Legacy fields (kept for backward compatibility)
    question_text: str = Field(
        default="",
        description="Extracted question text (legacy, use problem_markdown instead)"
    )
    question_explanation: str = Field(
        default="",
        description="Additional explanation of the question",
    )
    expected_output: Optional[str] = Field(
        default=None,
        description="Expected output table/result",
    )
    hint1: str = Field(
        default="",
        description="First hint for the interviewer (parsed from solution_hints)",
    )
    hint2: str = Field(
        default="",
        description="Second hint for the interviewer (parsed from solution_hints)",
    )
    
    # Difficulty and scoring
    difficulty: Difficulty = Field(description="Difficulty level")
    points: int = Field(default=10, description="Points for this question")
    concepts_tested: list[str] = Field(
        default_factory=list,
        description="Concepts being tested",
    )
    
    # Section identifier for metadata CSV
    section: str = Field(
        default="",
        description="Section name (SQL, Python, Spark) for metadata CSV",
    )


class SectionOutput(BaseModel):
    """Output for a single section (SQL, Python, or Spark)."""

    section_name: str = Field(description="Name of the section")
    questions: list[QuestionAnswer] = Field(
        default_factory=list,
        description="List of question-answer pairs",
    )
    validation_passed: bool = Field(
        default=False,
        description="Whether all answers passed validation",
    )
    retry_count: int = Field(
        default=0,
        description="Number of regeneration attempts",
    )
    error_messages: list[str] = Field(
        default_factory=list,
        description="Error messages from failed validations",
    )
