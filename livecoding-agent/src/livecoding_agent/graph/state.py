"""LangGraph state definition for the agent workflow."""

from typing import Annotated, Optional

from langgraph.graph.message import add_messages
from typing_extensions import TypedDict

from ..models import (
    AgentConfig,
    DatasetSchema,
    NotebookOutput,
    QuestionAnswer,
    SectionOutput,
)


class SectionState(TypedDict):
    """State for a single section (SQL, Python, or Spark)."""

    questions: list[QuestionAnswer]
    validation_passed: bool
    retry_count: int
    current_index: int
    error_messages: list[str]
    completed: bool
    section_metadata: str  # CSV metadata for this section (legacy)
    section_rubric: dict  # Rubric JSON dict for this section


def merge_section_state(left: SectionState, right: SectionState) -> SectionState:
    """Merge two section states (for parallel execution)."""
    return {
        "questions": right.get("questions", left.get("questions", [])),
        "validation_passed": right.get("validation_passed", left.get("validation_passed", False)),
        "retry_count": right.get("retry_count", left.get("retry_count", 0)),
        "current_index": right.get("current_index", left.get("current_index", 0)),
        "error_messages": right.get("error_messages", left.get("error_messages", [])),
        "completed": right.get("completed", left.get("completed", False)),
        "section_metadata": right.get("section_metadata", left.get("section_metadata", "")),
        "section_rubric": right.get("section_rubric", left.get("section_rubric", {})),
    }


def take_last_value(left: str, right: str) -> str:
    """For parallel updates, take the last value (right wins)."""
    return right if right else left


def merge_notebooks(left: list[NotebookOutput], right: list[NotebookOutput]) -> list[NotebookOutput]:
    """Merge notebook lists, avoiding duplicates by filename."""
    if not right:
        return left
    if not left:
        return right
    # Deduplicate by filename, preferring newer (right) versions
    by_name = {nb.filename: nb for nb in left}
    for nb in right:
        by_name[nb.filename] = nb
    return list(by_name.values())


def merge_sections_list(left: list[str], right: list[str]) -> list[str]:
    """Merge completed sections lists."""
    return list(set(left or []) | set(right or []))


def merge_success(left: bool, right: bool) -> bool:
    """Merge success flags - only true if both are true."""
    return left and right


class AgentState(TypedDict):
    """Main state for the agent workflow.

    This state is passed through all nodes in the LangGraph workflow.
    Parallel branches (SQL, Python, Spark) each update their own section.
    
    Fields with Annotated types support concurrent updates from parallel branches.
    """

    # Input configuration
    config: AgentConfig

    # Dataset schema (generated or provided)
    dataset_schema: Optional[DatasetSchema]
    dataset_notebook: Optional[NotebookOutput]
    
    # Dataset validation state (for retry logic)
    dataset_retry_count: int
    dataset_validation_passed: bool
    dataset_error: Optional[str]

    # Section states - each branch updates its own
    sql: Annotated[SectionState, merge_section_state]
    python: Annotated[SectionState, merge_section_state]
    spark: Annotated[SectionState, merge_section_state]

    # Generated notebooks - merge lists
    notebooks: Annotated[list[NotebookOutput], merge_notebooks]
    
    # Metadata CSV content for all questions (legacy)
    metadata_csv: Optional[str]
    
    # Rubric JSON content for all questions
    rubric_json: Optional[str]

    # Overall status - support concurrent updates
    current_section: Annotated[str, take_last_value]
    completed_sections: Annotated[list[str], merge_sections_list]
    success: Annotated[bool, merge_success]
    error: Optional[str]

    # Messages for debugging/logging
    messages: Annotated[list, add_messages]


def create_initial_state(config: AgentConfig) -> AgentState:
    """Create the initial state for the agent.

    Args:
        config: The agent configuration

    Returns:
        Initial AgentState
    """
    return AgentState(
        config=config,
        dataset_schema=None,
        dataset_notebook=None,
        dataset_retry_count=0,
        dataset_validation_passed=False,
        dataset_error=None,
        sql=SectionState(
            questions=[],
            validation_passed=False,
            retry_count=0,
            current_index=0,
            error_messages=[],
            completed=False,
            section_metadata="",
            section_rubric={},
        ),
        python=SectionState(
            questions=[],
            validation_passed=False,
            retry_count=0,
            current_index=0,
            error_messages=[],
            completed=False,
            section_metadata="",
            section_rubric={},
        ),
        spark=SectionState(
            questions=[],
            validation_passed=False,
            retry_count=0,
            current_index=0,
            error_messages=[],
            completed=False,
            section_metadata="",
            section_rubric={},
        ),
        notebooks=[],
        metadata_csv=None,
        rubric_json=None,
        current_section="dataset",
        completed_sections=[],
        success=True,  # Start as True, any failure sets to False
        error=None,
        messages=[],
    )
