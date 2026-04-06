"""LangGraph state definition for the evaluation workflow."""

from typing import Annotated, Any, Optional

from langgraph.graph.message import add_messages
from typing_extensions import TypedDict

from ..models import EvaluationConfig, RubricResultItem, EvaluationSummary


class SectionEvalState(TypedDict):
    """State for a single section's evaluation."""

    notebook_content: str
    rubric_json: str
    rubric_result: list[dict]
    evaluation_result: dict
    reasoning: str
    judge_valid: bool
    judge_comments: str
    judge_attempts: int
    completed: bool
    error: Optional[str]


def merge_section_eval(left: SectionEvalState, right: SectionEvalState) -> SectionEvalState:
    """Merge two section evaluation states (for parallel execution)."""
    return {
        "notebook_content": right.get("notebook_content", left.get("notebook_content", "")),
        "rubric_json": right.get("rubric_json", left.get("rubric_json", "")),
        "rubric_result": right.get("rubric_result", left.get("rubric_result", [])),
        "evaluation_result": right.get("evaluation_result", left.get("evaluation_result", {})),
        "reasoning": right.get("reasoning", left.get("reasoning", "")),
        "judge_valid": right.get("judge_valid", left.get("judge_valid", False)),
        "judge_comments": right.get("judge_comments", left.get("judge_comments", "")),
        "judge_attempts": right.get("judge_attempts", left.get("judge_attempts", 0)),
        "completed": right.get("completed", left.get("completed", False)),
        "error": right.get("error", left.get("error", None)),
    }


def take_last_value(left: str, right: str) -> str:
    return right if right else left


def merge_error(left: Optional[str], right: Optional[str]) -> Optional[str]:
    """Keep the first error seen, or combine multiple concurrent errors."""
    if left and right:
        return f"{left}; {right}" if right not in left else left
    return left or right


def merge_success(left: bool, right: bool) -> bool:
    return left and right


def merge_sections_list(left: list[str], right: list[str]) -> list[str]:
    return list(set(left or []) | set(right or []))


class EvaluationState(TypedDict):
    """Main state for the evaluation workflow.

    Parallel branches (SQL, Python/Scala, Spark) each update their own section.
    Fields with Annotated types support concurrent updates from parallel branches.
    """

    config: EvaluationConfig

    # Notebook mapping: section_name -> workspace path
    notebook_map: dict[str, str]
    # Which sections are present (determined from rubric)
    active_sections: list[str]

    # Per-section evaluation states
    sql: Annotated[SectionEvalState, merge_section_eval]
    python: Annotated[SectionEvalState, merge_section_eval]
    spark: Annotated[SectionEvalState, merge_section_eval]
    scala: Annotated[SectionEvalState, merge_section_eval]

    # Final output
    final_score: Optional[float]
    summary: Optional[dict]
    rubric_result_all: Optional[dict]
    section_results: Optional[dict]

    # Control flow
    current_phase: Annotated[str, take_last_value]
    completed_sections: Annotated[list[str], merge_sections_list]
    success: Annotated[bool, merge_success]
    error: Annotated[Optional[str], merge_error]

    messages: Annotated[list, add_messages]


def _empty_section() -> SectionEvalState:
    return SectionEvalState(
        notebook_content="",
        rubric_json="",
        rubric_result=[],
        evaluation_result={},
        reasoning="",
        judge_valid=False,
        judge_comments="",
        judge_attempts=0,
        completed=False,
        error=None,
    )


def create_initial_state(config: EvaluationConfig) -> EvaluationState:
    """Create the initial state for the evaluation workflow."""
    return EvaluationState(
        config=config,
        notebook_map={},
        active_sections=[],
        sql=_empty_section(),
        python=_empty_section(),
        spark=_empty_section(),
        scala=_empty_section(),
        final_score=None,
        summary=None,
        rubric_result_all=None,
        section_results=None,
        current_phase="init",
        completed_sections=[],
        success=True,
        error=None,
        messages=[],
    )
