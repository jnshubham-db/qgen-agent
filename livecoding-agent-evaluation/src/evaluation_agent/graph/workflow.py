"""LangGraph workflow definition for the evaluation agent.

Implements parallel evaluation for SQL, Python/Scala, and Spark sections
followed by a judge validation loop, summary, and score calculation.

## Execution Flow

Preparation Phase (sequential):
    upload_dbc → map_notebooks → read_notebooks_and_rubric → FAN-OUT

Evaluation Phase (parallel):
    run_sql_evaluation    ─► (evaluate → judge → retry loop) ──┐
    run_python_evaluation ─► (evaluate → judge → retry loop) ──┼─► check_eval_results
    run_scala_evaluation  ─► (evaluate → judge → retry loop) ──┤     │
    run_spark_evaluation  ─► (evaluate → judge → retry loop) ──┘     ├─► summarize ─► calculate_score ─► END
                                                                     └─► fail ─► END  (if any section errored)

Note: Only 3 evaluation branches run — either Python OR Scala, not both.
Which branches to fan out to is determined by the active_sections in state.
If any evaluation branch fails, the workflow routes to ``fail`` instead of
``summarize``.
"""

from langgraph.graph import END, StateGraph

from ..config import configure_dspy
from ..models import (
    EvaluationConfig,
    EvaluationOutput,
    EvaluationSummary,
    RubricResultItem,
    SectionEvaluation,
    EvaluationQuestionResult,
)
from .nodes import (
    calculate_score,
    map_notebooks,
    read_notebooks_and_rubric,
    run_python_evaluation,
    run_scala_evaluation,
    run_spark_evaluation,
    run_sql_evaluation,
    summarize,
    upload_dbc,
)
from .state import EvaluationState, create_initial_state


def _check_after_upload(state: EvaluationState) -> str:
    """Route after upload_dbc: stop on error, continue otherwise."""
    if state.get("error"):
        return "fail"
    return "map_notebooks"


def _check_after_map(state: EvaluationState) -> str:
    """Route after map_notebooks: stop on error, continue otherwise."""
    if state.get("error"):
        return "fail"
    return "read_notebooks_and_rubric"


def _check_after_read(state: EvaluationState) -> list[str] | str:
    """Route after read_notebooks_and_rubric: stop on error, fan-out otherwise."""
    if state.get("error"):
        return "fail"

    active = state.get("active_sections", [])
    targets = []

    if "SQL" in active:
        targets.append("run_sql_evaluation")
    if "Python" in active:
        targets.append("run_python_evaluation")
    if "Scala" in active:
        targets.append("run_scala_evaluation")
    if "Spark" in active:
        targets.append("run_spark_evaluation")

    return targets if targets else ["fail"]


def _fail_workflow(state: EvaluationState) -> dict:
    """Terminal node that marks the workflow as failed."""
    from ..streaming import get_emitter
    from ..logger import log_error

    emitter = get_emitter()
    error_message = state.get("error", "Unknown error")

    log_error(f"[Workflow] Failed: {error_message}")
    emitter.emit_workflow_error(error_message)

    return {"success": False}


def _check_eval_results(state: EvaluationState) -> dict:
    """Check if any evaluation branch failed and propagate the error."""
    from ..logger import log_info, log_error

    active = state.get("active_sections", [])
    failures: list[str] = []

    for section in active:
        section_key = section.lower()
        section_state = state.get(section_key, {})
        if section_state.get("error"):
            failures.append(f"{section}: {section_state['error']}")

    if failures:
        error_msg = "Evaluation failed for: " + "; ".join(failures)
        log_error(f"[Workflow] {error_msg}")
        return {"error": error_msg, "success": False}

    log_info("[Workflow] All evaluation branches completed successfully")
    return {}


def _route_after_eval_check(state: EvaluationState) -> str:
    """Route after evaluation check: fail if any section errored, summarize otherwise."""
    if state.get("error"):
        return "fail"
    return "summarize"


def create_workflow() -> StateGraph:
    """Create the LangGraph workflow with parallel evaluation branches.

    Every preparation node has conditional routing that checks for errors.
    If any prep step fails, the workflow routes to the ``fail`` node and
    terminates immediately instead of cascading through subsequent nodes.

    Returns:
        StateGraph ready for compilation
    """
    workflow = StateGraph(EvaluationState)

    # ======================================================================
    # ADD NODES
    # ======================================================================

    # Preparation nodes (sequential, with error-checking between them)
    workflow.add_node("upload_dbc", upload_dbc)
    workflow.add_node("map_notebooks", map_notebooks)
    workflow.add_node("read_notebooks_and_rubric", read_notebooks_and_rubric)
    workflow.add_node("fail", _fail_workflow)

    # Parallel evaluation branches
    workflow.add_node("run_sql_evaluation", run_sql_evaluation)
    workflow.add_node("run_python_evaluation", run_python_evaluation)
    workflow.add_node("run_scala_evaluation", run_scala_evaluation)
    workflow.add_node("run_spark_evaluation", run_spark_evaluation)

    # Post-evaluation gate: checks all branches before proceeding
    workflow.add_node("check_eval_results", _check_eval_results)

    # Post-evaluation nodes (sequential)
    workflow.add_node("summarize", summarize)
    workflow.add_node("calculate_score", calculate_score)

    # ======================================================================
    # SET ENTRY POINT
    # ======================================================================

    workflow.set_entry_point("upload_dbc")

    # ======================================================================
    # PREPARATION: each step checks for errors before proceeding
    # ======================================================================

    workflow.add_conditional_edges(
        "upload_dbc",
        _check_after_upload,
        {"map_notebooks": "map_notebooks", "fail": "fail"},
    )

    workflow.add_conditional_edges(
        "map_notebooks",
        _check_after_map,
        {"read_notebooks_and_rubric": "read_notebooks_and_rubric", "fail": "fail"},
    )

    # Fan-out to parallel evaluation branches (or fail)
    workflow.add_conditional_edges(
        "read_notebooks_and_rubric",
        _check_after_read,
        {
            "run_sql_evaluation": "run_sql_evaluation",
            "run_python_evaluation": "run_python_evaluation",
            "run_scala_evaluation": "run_scala_evaluation",
            "run_spark_evaluation": "run_spark_evaluation",
            "fail": "fail",
        },
    )

    # Fail node → END
    workflow.add_edge("fail", END)

    # ======================================================================
    # PARALLEL EVALUATION → FAN-IN to check_eval_results
    # ======================================================================

    workflow.add_edge("run_sql_evaluation", "check_eval_results")
    workflow.add_edge("run_python_evaluation", "check_eval_results")
    workflow.add_edge("run_scala_evaluation", "check_eval_results")
    workflow.add_edge("run_spark_evaluation", "check_eval_results")

    # ======================================================================
    # POST-EVALUATION: check → summarize → calculate_score → END
    # ======================================================================

    workflow.add_conditional_edges(
        "check_eval_results",
        _route_after_eval_check,
        {"summarize": "summarize", "fail": "fail"},
    )

    workflow.add_edge("summarize", "calculate_score")
    workflow.add_edge("calculate_score", END)

    return workflow


def compile_workflow():
    """Compile the workflow for execution."""
    workflow = create_workflow()
    return workflow.compile()


def _build_output(final_state: dict) -> EvaluationOutput:
    """Build EvaluationOutput from final workflow state."""
    active_sections = final_state.get("active_sections", [])
    summary_data = final_state.get("summary", {})
    rubric_result_all = final_state.get("rubric_result_all", {})
    final_score = final_state.get("final_score", 0.0)

    # Build summary
    summary = EvaluationSummary(
        **{
            "Overall feedback": summary_data.get("Overall feedback", ""),
            "Pros/Strengths": summary_data.get("Pros/Strengths", ""),
            "Cons/Weaknesses": summary_data.get("Cons/Weaknesses", ""),
        }
    )

    # Build rubric result with proper Pydantic models
    rubric_result: dict[str, list[RubricResultItem]] = {}
    section_evaluations: dict[str, SectionEvaluation] = {}

    for section in active_sections:
        section_key = section.lower()
        section_state = final_state.get(section_key, {})
        raw_results = rubric_result_all.get(section, [])

        items = [
            RubricResultItem(
                questionNumber=item.get("questionNumber", 0),
                MaxPoints=item.get("MaxPoints", 0),
                ObtainedPoints=min(
                    max(item.get("ObtainedPoints", 0), 0),
                    item.get("MaxPoints", 0),
                ),
                gradingCriteria=item.get("gradingCriteria", ""),
                Comments=item.get("Comments", ""),
            )
            for item in raw_results
        ]
        rubric_result[section] = items

        eval_result_raw = section_state.get("evaluation_result", {})
        try:
            eval_q = EvaluationQuestionResult(
                **{
                    "Overall feedback": eval_result_raw.get("Overall feedback", ""),
                    "Pros/Strengths": eval_result_raw.get("Pros/Strengths", ""),
                    "Cons/Weaknesses": eval_result_raw.get("Cons/Weaknesses", ""),
                }
            )
        except Exception:
            eval_q = EvaluationQuestionResult(
                **{
                    "Overall feedback": str(eval_result_raw),
                    "Pros/Strengths": "",
                    "Cons/Weaknesses": "",
                }
            )

        section_evaluations[section] = SectionEvaluation(
            section_name=section,
            rubric_result=items,
            evaluation_result=eval_q,
            reasoning=section_state.get("reasoning", ""),
            judge_valid=section_state.get("judge_valid", False),
            judge_attempts=section_state.get("judge_attempts", 0),
        )

    section_results = final_state.get("section_results", {})

    return EvaluationOutput(
        summary=summary,
        finalScore=final_score or 0.0,
        sectionResults=section_results,
        rubricResult=rubric_result,
        section_evaluations=section_evaluations,
    )


class WorkflowError(Exception):
    """Raised when the evaluation workflow fails during a preparation step."""


def run_agent(config: EvaluationConfig) -> EvaluationOutput:
    """Run the evaluation agent with the given configuration.

    This is the main entry point for executing the evaluation workflow.
    SQL, Python/Scala, and Spark sections run in PARALLEL for faster execution.

    Args:
        config: Configuration for the evaluation

    Returns:
        EvaluationOutput with scores, rubric results, and summary

    Raises:
        WorkflowError: If a preparation step (upload / map / read) fails.
    """
    from ..streaming import get_emitter

    configure_dspy()
    emitter = get_emitter()

    emitter.emit_workflow_start({
        "candidate": config.candidate_name,
        "dbc_file": config.dbc_file_path,
        "rubric_file": config.rubric_file_path,
        "dest_dir": config.dest_dir,
        "interviewer_email": config.interviewer_email,
    })

    initial_state = create_initial_state(config)
    app = compile_workflow()
    final_state = app.invoke(initial_state)

    error = final_state.get("error")
    if error:
        raise WorkflowError(error)

    return _build_output(final_state)
