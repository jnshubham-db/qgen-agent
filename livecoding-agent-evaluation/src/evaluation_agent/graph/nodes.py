"""LangGraph workflow nodes for the evaluation agent.

Node execution flow:
    upload_dbc → map_notebooks → read_notebooks_and_rubric
        → [parallel] run_sql_evaluation, run_python_evaluation/run_scala_evaluation, run_spark_evaluation
        → summarize → calculate_score → END
"""

import io
import json
import math
import re
from typing import Any

from ..config import get_workspace_client
from ..dspy_streaming import wrap_dspy_module
from ..logger import log_debug, log_error, log_info, log_section_header, log_step
from ..models import EvaluationConfig, Rubric, RubricSection
from ..modules.evaluator import (
    SECTION_EVALUATORS,
    EvaluationJudge,
    EvaluationSummarizer,
)
from ..streaming import EventType, NodeContext, get_emitter
from .state import EvaluationState

EVALUATION_QUESTIONS = json.dumps(["Overall feedback", "Pros/Strengths", "Cons/Weaknesses"])

SECTION_WEIGHTS = {
    "SQL": 0.30,
    "Python": 0.30,
    "Scala": 0.30,
    "Spark": 0.40,
}

# Mapping of notebook filename patterns to section names
NOTEBOOK_SECTION_PATTERNS = {
    r"(?i)01.*sql": "SQL",
    r"(?i)02.*python": "Python",
    r"(?i)03.*(?:spark|optimization)": "Spark",
    r"(?i)0[23].*scala": "Scala",
}


def upload_dbc(state: EvaluationState) -> dict:
    """Upload the .dbc archive to Databricks workspace and expand it.

    DBC format does not support ``overwrite=True`` on either ``upload()``
    or ``import_()``, so we delete the target directory first if it exists,
    then upload fresh.
    """
    emitter = get_emitter()
    config: EvaluationConfig = state["config"]

    with NodeContext("upload_dbc"):
        emitter.emit_node_start("upload_dbc", "Uploading DBC archive to Databricks workspace")
        log_step("Uploading DBC archive", status="started")

        try:
            w = get_workspace_client()
            dest_dir = f"{config.dest_dir.rstrip('/')}/{config.candidate_name}"

            from databricks.sdk.service.workspace import ImportFormat

            try:
                w.workspace.delete(dest_dir, recursive=True)
                log_info(f"Deleted existing directory: {dest_dir}")
            except Exception:
                pass

            with open(config.dbc_file_path, "rb") as f:
                w.workspace.upload(
                    path=dest_dir,
                    content=io.BytesIO(f.read()),
                    format=ImportFormat.DBC,
                )

            log_info(f"Uploaded DBC to: {dest_dir}")
            log_step("DBC uploaded", status="completed")
            emitter.emit_node_end("upload_dbc", dest_dir=dest_dir)

            return {"current_phase": "map_notebooks"}

        except Exception as e:
            log_error(f"Failed to upload DBC: {e}")
            emitter.emit_node_error("upload_dbc", str(e))
            return {"success": False, "error": f"DBC upload failed: {e}"}


def map_notebooks(state: EvaluationState) -> dict:
    """List notebooks in workspace and map them to sections.

    Also parses the rubric file to determine which sections are active.
    """
    emitter = get_emitter()
    config: EvaluationConfig = state["config"]

    with NodeContext("map_notebooks"):
        emitter.emit_node_start("map_notebooks", "Mapping notebooks to evaluation sections")
        log_step("Mapping notebooks to sections", status="started")

        try:
            w = get_workspace_client()
            dest_dir = f"{config.dest_dir.rstrip('/')}/{config.candidate_name}"

            objects = list(w.workspace.list(dest_dir))
            log_info(f"Found {len(objects)} objects in {dest_dir}")

            notebook_map: dict[str, str] = {}
            for obj in objects:
                name = obj.path.split("/")[-1] if obj.path else ""
                for pattern, section in NOTEBOOK_SECTION_PATTERNS.items():
                    if re.search(pattern, name):
                        notebook_map[section] = obj.path
                        log_info(f"  Mapped: {name} → {section}")
                        break

            # Parse rubric to determine active sections
            with open(config.rubric_file_path) as f:
                rubric_data = json.load(f)

            rubric = Rubric.from_dict(rubric_data)
            rubric_sections = list(rubric.sections.keys())

            # Active sections = intersection of rubric sections and found notebooks
            active_sections = [s for s in rubric_sections if s in notebook_map]
            log_info(f"Active sections: {active_sections}")

            if not active_sections:
                raise ValueError(
                    f"No matching notebooks found for rubric sections. "
                    f"Rubric has: {rubric_sections}, found notebooks for: {list(notebook_map.keys())}"
                )

            emitter.emit_node_end("map_notebooks", sections=active_sections)

            return {
                "notebook_map": notebook_map,
                "active_sections": active_sections,
                "current_phase": "read_notebooks",
            }

        except Exception as e:
            log_error(f"Failed to map notebooks: {e}")
            emitter.emit_node_error("map_notebooks", str(e))
            return {"success": False, "error": f"Notebook mapping failed: {e}"}


def read_notebooks_and_rubric(state: EvaluationState) -> dict:
    """Read all notebook contents from Databricks and parse the rubric per section."""
    emitter = get_emitter()
    config: EvaluationConfig = state["config"]

    with NodeContext("read_notebooks"):
        emitter.emit_node_start("read_notebooks", "Reading notebook contents and rubric")
        log_step("Reading notebooks and rubric", status="started")

        try:
            w = get_workspace_client()
            notebook_map = state["notebook_map"]
            active_sections = state["active_sections"]

            with open(config.rubric_file_path) as f:
                rubric_data = json.load(f)

            updates: dict[str, Any] = {}
            for section in active_sections:
                path = notebook_map[section]
                log_info(f"  Reading {section} notebook from {path}")

                with w.workspace.download(path) as f:
                    content = f.read()
                    if isinstance(content, bytes):
                        content = content.decode("utf-8")

                section_rubric = rubric_data.get(section, {})
                section_key = section.lower()
                updates[section_key] = {
                    "notebook_content": content,
                    "rubric_json": json.dumps(section_rubric),
                }

            from ..config import get_configured_llm_endpoint
            llm_endpoint = get_configured_llm_endpoint()

            emitter.emit_node_end("read_notebooks", sections_read=active_sections)
            emitter.emit(
                EventType.STATUS,
                node_name="fork",
                content=f"Forking evaluation to {len(active_sections)} parallel branches using LLM: {llm_endpoint}",
                sections=active_sections,
                llm_endpoint=llm_endpoint,
            )
            updates["current_phase"] = "evaluate"
            return updates

        except Exception as e:
            log_error(f"Failed to read notebooks: {e}")
            emitter.emit_node_error("read_notebooks", str(e))
            return {"success": False, "error": f"Reading notebooks failed: {e}"}


def _run_section_evaluation(state: EvaluationState, section_name: str) -> dict:
    """Run evaluation + judge loop for a single section.

    This is the core evaluation logic shared by all parallel branches.
    Each branch: evaluate → judge → (re-evaluate if invalid, up to max_retries) → done.

    If the section fails (exception or all retries exhausted), both the
    section-level ``error`` and the top-level ``success`` flag are set.
    The ``check_eval_results`` gate node inspects section errors after all
    branches complete and routes to ``fail`` if any section errored.
    """
    emitter = get_emitter()
    config: EvaluationConfig = state["config"]
    section_key = section_name.lower()
    section_state = state[section_key]

    with NodeContext(f"evaluate_{section_key}"):
        log_section_header(section_name, "Evaluation")
        emitter.emit_evaluation_start(section_name)

        notebook_content = section_state.get("notebook_content", "")
        rubric_json = section_state.get("rubric_json", "")

        if not notebook_content or not rubric_json:
            error_msg = f"{section_name}: Missing notebook or rubric content"
            log_info(f"  {error_msg}")
            emitter.emit_node_error(f"evaluate_{section_key}", error_msg)
            return {
                section_key: {
                    "completed": True,
                    "error": error_msg,
                },
                "completed_sections": [section_name],
                "error": error_msg,
                "success": False,
            }

        evaluator_cls = SECTION_EVALUATORS.get(section_name)
        if evaluator_cls is None:
            error_msg = f"No evaluator for section {section_name}"
            log_error(f"  {error_msg}")
            emitter.emit_node_error(f"evaluate_{section_key}", error_msg)
            return {
                section_key: {
                    "completed": True,
                    "error": error_msg,
                },
                "completed_sections": [section_name],
                "error": error_msg,
                "success": False,
            }

        evaluator = wrap_dspy_module(evaluator_cls())
        judge = wrap_dspy_module(EvaluationJudge())
        max_retries = config.max_judge_retries
        comments = ""

        rubric_result_str = ""
        eval_result_str = ""
        reasoning = ""
        judge_valid = False
        attempt = 0
        rubric_result_parsed: list[dict] = []
        eval_result_parsed: dict = {}

        for attempt in range(1, max_retries + 1):
            # --- Evaluate ---
            log_step(f"Evaluating (attempt {attempt}/{max_retries})", section=section_name, status="started")
            try:
                eval_pred = evaluator(
                    notebook=notebook_content,
                    rubric=rubric_json,
                    evaluation_questions=EVALUATION_QUESTIONS,
                    comments=comments,
                )
                rubric_result_str = eval_pred.rubric_result
                eval_result_str = eval_pred.evaluation_result
                reasoning = eval_pred.reasoning
            except Exception as e:
                error_msg = f"{section_name} evaluation failed: {e}"
                log_error(f"  {error_msg}")
                emitter.emit_node_error(f"evaluate_{section_key}", str(e))
                return {
                    section_key: {
                        "completed": True,
                        "error": error_msg,
                    },
                    "completed_sections": [section_name],
                    "error": error_msg,
                    "success": False,
                }

            # --- Parse and validate rubric_result ---
            try:
                rubric_result_parsed = json.loads(rubric_result_str)
                eval_result_parsed = json.loads(eval_result_str)
            except json.JSONDecodeError as e:
                log_error(f"  {section_name} JSON parse error: {e}")
                log_error(
                    f"  {section_name} raw rubric_result "
                    f"({len(rubric_result_str)} chars): "
                    f"{repr(rubric_result_str[:500])}"
                )
                log_error(
                    f"  {section_name} raw eval_result "
                    f"({len(eval_result_str)} chars): "
                    f"{repr(eval_result_str[:500])}"
                )
                comments = (
                    f"Your previous response had invalid JSON outputs. "
                    f"rubric_result was: {repr(rubric_result_str[:200])}. "
                    f"evaluation_result was: {repr(eval_result_str[:200])}. "
                    f"BOTH fields MUST contain valid JSON. "
                    f"rubric_result must be a JSON array like [{{'questionNumber':1,...}}]. "
                    f"evaluation_result must be a JSON object like {{'Overall feedback':'...'}}. "
                    f"Do NOT leave these fields empty."
                )
                continue

            total_obtained = sum(
                min(max(item.get("ObtainedPoints", 0), 0), item.get("MaxPoints", 0))
                for item in rubric_result_parsed
            )
            total_max = sum(item.get("MaxPoints", 0) for item in rubric_result_parsed)
            emitter.emit_evaluation_result(section_name, total_obtained, total_max)

            # --- Judge ---
            log_step(f"Judging evaluation (attempt {attempt})", section=section_name, status="started")
            emitter.emit_judge_start(section_name, attempt)

            try:
                judge_pred = judge(
                    rubric_result=rubric_result_str,
                    evaluation_result=eval_result_str,
                    notebook=notebook_content,
                    rubric=rubric_json,
                    reasoning=reasoning,
                )
                judge_valid = bool(judge_pred.valid)
                judge_comments = judge_pred.comments or ""
            except Exception as e:
                log_error(f"  {section_name} judge failed: {e}")
                judge_valid = True
                judge_comments = f"Judge failed, accepting evaluation: {e}"

            emitter.emit_judge_result(section_name, judge_valid, attempt, judge_comments)

            if judge_valid:
                log_step(f"Evaluation accepted (attempt {attempt})", section=section_name, status="completed")
                break
            else:
                log_step(
                    f"Evaluation rejected: {judge_comments[:80]}",
                    section=section_name,
                    status="retrying",
                )
                comments = judge_comments

        if not rubric_result_parsed:
            error_msg = f"{section_name}: All {max_retries} attempts failed to produce valid JSON"
            log_error(f"  {error_msg}")
            emitter.emit_node_error(f"evaluate_{section_key}", error_msg)
            return {
                section_key: {
                    "completed": True,
                    "error": error_msg,
                },
                "completed_sections": [section_name],
                "error": error_msg,
                "success": False,
            }

        for item in rubric_result_parsed:
            item["ObtainedPoints"] = min(
                max(item.get("ObtainedPoints", 0), 0),
                item.get("MaxPoints", 0),
            )

        log_step("Evaluation complete", section=section_name, status="completed")

        return {
            section_key: {
                "rubric_result": rubric_result_parsed,
                "evaluation_result": eval_result_parsed,
                "reasoning": reasoning,
                "judge_valid": judge_valid,
                "judge_comments": comments if not judge_valid else "",
                "judge_attempts": attempt,
                "completed": True,
            },
            "completed_sections": [section_name],
        }


def run_sql_evaluation(state: EvaluationState) -> dict:
    """Parallel branch: evaluate SQL section."""
    if "SQL" not in state.get("active_sections", []):
        return {"sql": {"completed": True}, "completed_sections": ["SQL"]}
    return _run_section_evaluation(state, "SQL")


def run_python_evaluation(state: EvaluationState) -> dict:
    """Parallel branch: evaluate Python section."""
    if "Python" not in state.get("active_sections", []):
        return {"python": {"completed": True}, "completed_sections": ["Python"]}
    return _run_section_evaluation(state, "Python")


def run_scala_evaluation(state: EvaluationState) -> dict:
    """Parallel branch: evaluate Scala section."""
    if "Scala" not in state.get("active_sections", []):
        return {"scala": {"completed": True}, "completed_sections": ["Scala"]}
    return _run_section_evaluation(state, "Scala")


def run_spark_evaluation(state: EvaluationState) -> dict:
    """Parallel branch: evaluate Spark section."""
    if "Spark" not in state.get("active_sections", []):
        return {"spark": {"completed": True}, "completed_sections": ["Spark"]}
    return _run_section_evaluation(state, "Spark")


def summarize(state: EvaluationState) -> dict:
    """Consolidate all section evaluations and generate a summary."""
    emitter = get_emitter()

    with NodeContext("summarize"):
        emitter.emit_node_start("summarize", "Generating evaluation summary")
        log_step("Generating summary", status="started")

        active_sections = state.get("active_sections", [])
        eval_data: dict[str, Any] = {}

        for section in active_sections:
            section_key = section.lower()
            section_state = state[section_key]

            rubric_result = section_state.get("rubric_result", [])
            eval_result = section_state.get("evaluation_result", {})

            total_obtained = sum(
                min(max(item.get("ObtainedPoints", 0), 0), item.get("MaxPoints", 0))
                for item in rubric_result
            )
            total_max = sum(item.get("MaxPoints", 0) for item in rubric_result)

            eval_data[section] = {
                "rubric_result": rubric_result,
                "evaluation_result": eval_result,
                "score": f"{total_obtained}/{total_max}",
            }

        # Call the summary LLM
        try:
            summarizer = wrap_dspy_module(EvaluationSummarizer())
            summary_pred = summarizer(evaluation_results=json.dumps(eval_data, indent=2))
            summary_parsed = json.loads(summary_pred.summary)
        except Exception as e:
            log_error(f"Summary generation failed: {e}")
            summary_parsed = {
                "Overall feedback": "Summary generation failed. See individual section results.",
                "Pros/Strengths": "N/A",
                "Cons/Weaknesses": "N/A",
            }

        emitter.emit_summary_generated()
        emitter.emit_node_end("summarize")

        return {
            "summary": summary_parsed,
            "current_phase": "calculate_score",
        }


def calculate_score(state: EvaluationState) -> dict:
    """Calculate the final weighted score across all sections.

    Formula:
        section_score = min(total_obtained, 100)
        final = ceil( sum(section_score * weight) )

    Raw obtained points are used directly (capped at 100 per section).
    Weights: SQL 0.3, Python/Scala 0.3, Spark 0.4  (always sum to 1.0).
    """
    emitter = get_emitter()

    with NodeContext("calculate_score"):
        emitter.emit_node_start("calculate_score", "Calculating final score")
        log_step("Calculating final score", status="started")

        active_sections = state.get("active_sections", [])
        rubric_result_all: dict[str, list[dict]] = {}
        section_results: dict[str, float] = {}
        weighted_sum = 0.0

        for section in active_sections:
            section_key = section.lower()
            section_state = state[section_key]
            rubric_result = section_state.get("rubric_result", [])
            rubric_result_all[section] = rubric_result

            total_obtained = sum(
                min(max(item.get("ObtainedPoints", 0), 0), item.get("MaxPoints", 0))
                for item in rubric_result
            )
            total_max = sum(item.get("MaxPoints", 0) for item in rubric_result)
            section_score = round(min(total_obtained, 100.0), 2)

            section_results[section] = section_score

            weight = SECTION_WEIGHTS.get(section, 0.30)
            weighted_sum += section_score * weight

            log_info(
                f"  {section}: {total_obtained}/{total_max} "
                f"→ score {section_score} × {weight:.0%} weight"
            )

        final_score = math.ceil(min(weighted_sum, 100.0))

        log_info(f"  Final weighted score: {final_score}%")
        log_step("Score calculation complete", status="completed")

        summary_data = state.get("summary", {})

        section_evaluations: dict[str, Any] = {}
        for section in active_sections:
            section_key = section.lower()
            section_state = state[section_key]
            rubric_result = section_state.get("rubric_result", [])
            eval_result = section_state.get("evaluation_result", {})

            s_obtained = sum(
                min(max(item.get("ObtainedPoints", 0), 0), item.get("MaxPoints", 0))
                for item in rubric_result
            )
            s_max = sum(item.get("MaxPoints", 0) for item in rubric_result)

            section_evaluations[section] = {
                "rubric_result": rubric_result,
                "evaluation_result": eval_result,
                "total_obtained": s_obtained,
                "total_max": s_max,
                "score": section_results.get(section, 0),
                "judge_valid": section_state.get("judge_valid", False),
                "judge_attempts": section_state.get("judge_attempts", 0),
            }

        config: EvaluationConfig = state["config"]

        emitter.emit_workflow_end(
            success=True,
            final_score=final_score,
            section_results=section_results,
            section_evaluations=section_evaluations,
            summary=summary_data,
            interviewer_email=config.interviewer_email,
        )
        emitter.emit_node_end("calculate_score", final_score=final_score)

        return {
            "final_score": final_score,
            "rubric_result_all": rubric_result_all,
            "section_results": section_results,
            "current_phase": "done",
        }
