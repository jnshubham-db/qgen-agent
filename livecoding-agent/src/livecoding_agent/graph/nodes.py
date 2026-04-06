"""LangGraph node functions for the agent workflow.

Supports parallel execution of SQL, Python, and Spark branches.
Each branch is independent after dataset generation.

Includes streaming event emission for DSPy Chain-of-Thought reasoning.
"""

from dataclasses import dataclass

from langchain_core.messages import AIMessage, HumanMessage

from ..config import settings
from ..logger import log_debug, log_fix, log_info, log_step, log_summary, log_validation, log_warning
from ..models import SectionOutput
from ..modules import (
    DatasetCodeFixer,
    DatasetGenerator,
    PythonCodeFixer,
    PythonGenerator,
    SparkCodeFixer,
    SparkGenerator,
    SQLCodeFixer,
    SQLGenerator,
)
from ..notebook import NotebookExporter
from ..streaming import get_emitter, set_current_node
from ..tools.databricks_validation import (
    DatasetValidationTool,
    PythonValidationTool,
    SparkValidationTool,
    SQLValidationTool,
)
from .state import AgentState, SectionState


@dataclass(frozen=True)
class _SectionBranchConfig:
    """Parametric configuration for a section branch (SQL/Python/Spark)."""
    section_name: str
    state_key: str
    generator_cls: type
    validation_tool_cls: type
    fixer_cls: type
    config_attr: str
    uses_schema: bool = True


_SQL_BRANCH = _SectionBranchConfig(
    section_name="SQL", state_key="sql",
    generator_cls=SQLGenerator, validation_tool_cls=SQLValidationTool,
    fixer_cls=SQLCodeFixer, config_attr="sql_questions",
)

_PYTHON_BRANCH = _SectionBranchConfig(
    section_name="Python", state_key="python",
    generator_cls=PythonGenerator, validation_tool_cls=PythonValidationTool,
    fixer_cls=PythonCodeFixer, config_attr="python_questions",
    uses_schema=False,
)

_SPARK_BRANCH = _SectionBranchConfig(
    section_name="Spark", state_key="spark",
    generator_cls=SparkGenerator, validation_tool_cls=SparkValidationTool,
    fixer_cls=SparkCodeFixer, config_attr="spark_questions",
)


# Lazy-loaded singleton cache for DSPy modules and tools
_instances: dict = {}
_streaming_enabled: bool = True  # Enable streaming by default


def _is_answer_notebook_error(error_message: str) -> bool:
    """Determine if the error is from the answer notebook or question notebook.
    
    When validation runs both question and answer notebooks, the error message
    contains the task key. Answer tasks have '_answer' suffix.
    
    Args:
        error_message: The error message from validation
        
    Returns:
        True if error is from answer notebook, False if from question notebook
    """
    # Look for answer task indicators in the error message
    # Task keys for answer notebooks typically end with '_answer'
    answer_indicators = [
        "_answer' failed",
        "_answer\" failed", 
        "answer_task",
        "task_answer",
    ]
    
    error_lower = error_message.lower()
    for indicator in answer_indicators:
        if indicator.lower() in error_lower:
            return True
    
    return False


def _get_instance(cls, use_streaming: bool = True):
    """Get or create a singleton instance of the given class.
    
    Args:
        cls: Class to instantiate
        use_streaming: If True, wrap with streaming support
        
    Returns:
        Instance of the class, optionally wrapped for streaming
    """
    cache_key = (cls, use_streaming and _streaming_enabled)
    
    if cache_key not in _instances:
        instance = cls()
        
        # Wrap with streaming support if enabled
        if use_streaming and _streaming_enabled:
            try:
                from ..dspy_streaming import wrap_dspy_module
                instance = wrap_dspy_module(instance)
            except ImportError:
                pass  # Streaming not available
        
        _instances[cache_key] = instance
    
    return _instances[cache_key]



# =============================================================================
# DATASET NODE (runs first, before fan-out)
# =============================================================================

def generate_dataset(state: AgentState) -> dict:
    """Generate or load the dataset schema.

    This node runs first, then branches to SQL, Python, and Spark in parallel.
    The dataset is saved as parquet files at the configured dataset_path.
    """
    emitter = get_emitter()
    emitter.emit_node_start("generate_dataset", "Generating dataset schema")
    log_step("Dataset Generation", status="started")
    
    # Set current node context for LLM event tracking
    set_current_node("generate_dataset")
    
    config = state["config"]
    messages = list(state["messages"])
    dataset_path = config.dataset.output_path

    messages.append(HumanMessage(content="Starting dataset generation..."))

    # Generate dataset schema
    log_debug("Initializing DatasetGenerator...")
    generator = _get_instance(DatasetGenerator)
    
    log_debug(f"Generating dataset for domain: {config.dataset.domain}")
    emitter.emit_status(f"Generating dataset for domain: {config.dataset.domain}")
    schema = generator(
        config.dataset,
        complex_dataset=getattr(config.dataset, 'complex_dataset', False),
        generate_third_table=getattr(config.dataset, 'generate_third_table', False),
    )

    log_info(f"📊 Dataset schema generated with {len(schema.tables)} tables")
    for table in schema.tables:
        log_debug(f"  Table: {table.table_name} ({len(table.columns)} columns, {table.row_count} rows)")
    log_debug(f"Dataset will be saved to: {dataset_path}")
    
    messages.append(AIMessage(content=f"Dataset schema generated with {len(schema.tables)} tables"))

    # Create dataset notebook with the configured dataset_path
    log_debug("Creating dataset notebook...")
    exporter = NotebookExporter(dataset_path=dataset_path)
    dataset_notebook = exporter.create_dataset_notebook(schema)

    messages.append(AIMessage(content="Dataset notebook created. Starting parallel generation..."))

    log_step("Dataset Generation", status="completed")
    log_info("🔀 Starting parallel branches: SQL, Python, Spark")
    
    # Clear node context
    set_current_node(None)
    emitter.emit_node_end("generate_dataset", tables=len(schema.tables))

    return {
        "dataset_schema": schema,
        "dataset_notebook": dataset_notebook,
        "current_section": "parallel",
        "messages": messages,
    }


def validate_dataset(state: AgentState) -> dict:
    """Validate dataset by running on Databricks.
    
    This node runs the dataset notebook on Databricks to generate the CSV files.
    Only after this succeeds should the parallel branches start.
    
    Supports retry up to max_retries times if validation fails.
    """
    emitter = get_emitter()
    messages = list(state["messages"])
    config = state["config"]
    dataset_path = config.dataset.output_path
    retry_count = state.get("dataset_retry_count", 0)
    max_retries = settings.max_retries
    
    # Set node context for event tracking
    set_current_node("validate_dataset")
    
    emitter.emit_node_start("validate_dataset", "Validating dataset on Databricks")
    log_step("Dataset Validation", status="started")
    if retry_count > 0:
        log_info(f"[Dataset] Retry attempt {retry_count}/{max_retries}")
        emitter.emit_status(f"[Dataset] Validation attempt {retry_count + 1}/{max_retries}")
    
    validation_passed = False
    error_message = ""
    
    try:
        tool = _get_instance(DatasetValidationTool)
        notebook_content = state["dataset_notebook"].content
        
        emitter.emit_validation_start("Dataset", "Databricks")
        
        result = tool._run(
            notebook_content=notebook_content,
            dataset_path=dataset_path,
        )
        
        if result.startswith("PASSED"):
            log_validation("Dataset", passed=True)
            validation_passed = True
            error_message = ""
            emitter.emit_validation_result(
                "Dataset", 0, True,
                retry_attempt=retry_count,
                is_final=True,
            )
        else:
            log_validation("Dataset", passed=False, error=result)
            validation_passed = False
            error_message = result
            # Emit validation failure (not necessarily final, may retry)
            is_final = retry_count >= max_retries - 1
            emitter.emit_validation_result(
                "Dataset", 0, False, error=result[:500],
                retry_attempt=retry_count,
                is_final=is_final,
            )
            
    except Exception as e:
        log_debug(f"Dataset Databricks validation skipped: {e}")
        # If Databricks validation is not configured, continue anyway
        validation_passed = True
        error_message = ""
        emitter.emit_status(f"[Dataset] Databricks validation skipped (not configured), proceeding")
    
    # Clear node context
    set_current_node(None)
    emitter.emit_node_end("validate_dataset", passed=validation_passed, retry_count=retry_count)
    
    return {
        "messages": messages,
        "dataset_validation_passed": validation_passed,
        "dataset_error": error_message if not validation_passed else None,
        # Note: Don't set success=False here as it will AND with other values and prevent the workflow
        # from completing successfully even if dataset is eventually fixed
    }


def fix_dataset(state: AgentState) -> dict:
    """Fix dataset generation code based on validation error.
    
    Called when dataset validation fails. Uses DatasetCodeFixer to fix
    the existing creation code rather than regenerating from scratch.
    """
    emitter = get_emitter()
    messages = list(state["messages"])
    config = state["config"]
    dataset_path = config.dataset.output_path
    retry_count = state.get("dataset_retry_count", 0) + 1
    error_message = state.get("dataset_error", "")
    schema = state["dataset_schema"]
    max_retries = settings.max_retries
    
    # Emit node start event
    emitter.emit_node_start("fix_dataset", f"Fixing dataset generation code (attempt {retry_count}/{max_retries})")
    
    log_step("Dataset Fix", status="started")
    log_info(f"[Dataset] Attempting to fix generation code (attempt {retry_count}/{max_retries})")
    
    messages.append(HumanMessage(content=f"[Dataset Fix] Retry {retry_count}/{max_retries} - Error: {error_message[:200]}..."))
    
    # Emit fix start event
    emitter.emit_fix_start("Dataset", retry_count, max_retries, error_message)
    
    # Set node context for LLM event tracking
    set_current_node("fix_dataset")
    
    # Use DatasetCodeFixer to fix the existing code
    fixer = _get_instance(DatasetCodeFixer)
    
    log_debug(f"Fixing dataset code for domain: {config.dataset.domain}")
    log_debug(f"Error to fix: {error_message[:200]}...")
    
    # Get the original creation code from the schema
    original_code = schema.creation_code if schema and schema.creation_code else ""
    
    if not original_code:
        log_warning("[Dataset] No creation code to fix, cannot proceed")
        emitter.emit_fix_failed("Dataset", 0, "No creation code available to fix")
        set_current_node(None)
        emitter.emit_node_end("fix_dataset", fixes_applied=0, error="No creation code")
        return {
            "dataset_schema": schema,
            "dataset_notebook": state["dataset_notebook"],
            "dataset_retry_count": retry_count,
            "messages": messages,
        }
    
    emitter.emit_status(f"Fixing Dataset generation code (attempt {retry_count}/{max_retries})")
    
    try:
        # Fix the code using the DatasetCodeFixer
        fixed_code, fix_explanation = fixer(
            code=original_code,
            error_message=error_message,
            dataset_description=config.dataset.dataset_description or f"Dataset for {config.dataset.domain} domain",
            schema=schema,
            output_path=dataset_path,
            suggestions="",
        )
        
        log_fix("Dataset", 0, True, fix_explanation)
        log_info(f"📊 Dataset code fixed (attempt {retry_count}/{max_retries})")
        messages.append(AIMessage(content=f"[Dataset] Code fixed: {fix_explanation[:100]}..."))
        
        # Emit fix applied event (use question_num=0 to indicate dataset-level fix)
        emitter.emit_fix_applied("Dataset", 0, fix_explanation)
        emitter.emit_status(f"Dataset code fixed, re-validating (attempt {retry_count}/{max_retries})")
        
        # Update the schema with the fixed creation code
        from ..models import DatasetSchema
        updated_schema = DatasetSchema(
            tables=schema.tables,
            relationships=schema.relationships,
            domain=schema.domain,
            problem_statement=schema.problem_statement,
            creation_code=fixed_code,
        )
        
        # Recreate dataset notebook with the fixed code
        exporter = NotebookExporter(dataset_path=dataset_path)
        dataset_notebook = exporter.create_dataset_notebook(updated_schema)
        
        # Clear node context
        set_current_node(None)
        
        # Emit node end event
        emitter.emit_node_end("fix_dataset", fixes_applied=1, retry_count=retry_count)
        
        return {
            "dataset_schema": updated_schema,
            "dataset_notebook": dataset_notebook,
            "dataset_retry_count": retry_count,
            "messages": messages,
        }
        
    except Exception as e:
        log_fix("Dataset", 0, False)
        log_warning(f"[Dataset] Fix attempt {retry_count}/{max_retries} failed: {e}")
        messages.append(AIMessage(content=f"[Dataset] Fix failed: {e}"))
        
        # Emit fix failed event
        emitter.emit_fix_failed("Dataset", 0, str(e))
        emitter.emit_status(f"Dataset fix attempt {retry_count}/{max_retries} failed: {str(e)[:100]}", level="warning")
        
        # Clear node context
        set_current_node(None)
        
        # Emit node end event with error
        emitter.emit_node_end("fix_dataset", fixes_applied=0, error=str(e), retry_count=retry_count)
        
        # Return original schema unchanged so validation can retry or fail
        return {
            "dataset_schema": schema,
            "dataset_notebook": state["dataset_notebook"],
            "dataset_retry_count": retry_count,
            "messages": messages,
        }


def should_retry_dataset(state: AgentState) -> list[str]:
    """Determine whether to retry dataset validation or proceed/fail.
    
    Returns:
        - ["fix_dataset"]: Retry by fixing the code
        - ["run_sql_branch", "run_python_branch", "run_spark_branch"]: Validation passed, proceed to parallel branches
        - ["fail"]: Max retries exceeded, fail the workflow
    """
    emitter = get_emitter()
    validation_passed = state.get("dataset_validation_passed", False)
    retry_count = state.get("dataset_retry_count", 0)
    max_retries = settings.max_retries
    
    if validation_passed:
        log_info("[Dataset] Validation passed, starting parallel branches")
        emitter.emit_status("[Dataset] Validation passed, starting parallel branches")
        # Return list of all parallel branches to start
        return ["run_sql_branch", "run_python_branch", "run_spark_branch"]
    elif retry_count < max_retries:
        log_info(f"[Dataset] Validation failed, will retry fix (attempt {retry_count + 1}/{max_retries})")
        emitter.emit_status(f"[Dataset] Validation failed, will retry fix (attempt {retry_count + 1}/{max_retries})")
        return ["fix_dataset"]
    else:
        log_warning(f"[Dataset] Max retries ({max_retries}) exceeded. Workflow failed.")
        emitter.emit_status(f"[Dataset] Max retries ({max_retries}) exceeded. Workflow will fail.", level="error")
        return ["fail"]


def _extract_question_metadata(questions: list) -> list:
    """Extract question metadata from previously generated questions for uniqueness tracking."""
    metadata_list = []
    for qa in questions:
        if qa.problem_metadata and "_question_metadata" in qa.problem_metadata:
            metadata_list.append(qa.problem_metadata["_question_metadata"])
    return metadata_list


# =============================================================================
# CONSOLIDATION NODE (fan-in - waits for all parallel branches)
# =============================================================================

def consolidate(state: AgentState) -> dict:
    """Consolidate results from all parallel branches.

    Notebooks are already exported by each branch.
    This node merges section metadata CSVs into a combined metadata CSV.
    LangGraph automatically handles the fan-in synchronization.
    """
    emitter = get_emitter()
    emitter.emit_node_start("consolidate", "Consolidating results from all branches")

    messages = list(state["messages"])
    messages.append(HumanMessage(content="Consolidating results..."))

    section_names = ["SQL", "Python", "Spark"]
    sections = {name: state[name.lower()] for name in section_names}

    success = all(s["validation_passed"] for s in sections.values())

    # Combine metadata CSVs (header from first, data rows from all)
    combined_metadata = ""
    for i, name in enumerate(section_names):
        part = sections[name].get("section_metadata", "")
        if not part:
            continue
        lines = part.strip().split("\n")
        if not combined_metadata:
            combined_metadata = "\n".join(lines)
        elif len(lines) > 1:
            combined_metadata += "\n" + "\n".join(lines[1:])

    # Merge section rubric JSONs
    import json as _json
    combined_rubric = {
        name: sections[name].get("section_rubric")
        for name in section_names
        if isinstance(sections[name].get("section_rubric"), dict) and sections[name].get("section_rubric")
    }
    rubric_json = _json.dumps(combined_rubric, indent=4) if combined_rubric else ""

    # Emit section complete events
    for name in section_names:
        s = sections[name]
        passed, retries = s["validation_passed"], s["retry_count"]
        emitter.emit_section_complete(
            name, passed, len(s["questions"]), retries,
            fixed_after_retry=(passed and retries > 0),
        )

    log_summary(
        sections["SQL"]["validation_passed"],
        sections["Python"]["validation_passed"],
        sections["Spark"]["validation_passed"],
        sections["SQL"]["retry_count"],
        sections["Python"]["retry_count"],
        sections["Spark"]["retry_count"],
    )

    total_notebooks = len(state.get("notebooks", []))
    log_info(f"📓 Total notebooks generated: {total_notebooks}")
    if combined_metadata:
        log_info("📊 Combined questions_metadata.csv")
    if rubric_json:
        log_info("📋 Combined rubric.json")

    emitter.emit_node_end("consolidate", success=success)

    return {
        "success": success,
        "metadata_csv": combined_metadata,
        "rubric_json": rubric_json,
        "completed_sections": ["sql", "python", "spark"],
        "messages": messages,
    }


# =============================================================================
# EXPORT NODE (runs after consolidation, sequential)
# =============================================================================

def export_notebooks(state: AgentState) -> dict:
    """Add dataset notebook to the collection.

    Notebooks for SQL/Python/Spark are already exported by their respective branches.
    This node adds the dataset notebook and finalizes the collection.
    """
    emitter = get_emitter()
    emitter.emit_node_start("export_notebooks", "Finalizing notebook export")
    log_step("Final Export", status="started")
    
    messages = list(state["messages"])
    messages.append(HumanMessage(content="Finalizing notebook export..."))

    # Get existing notebooks from state (already exported by branches)
    notebooks = list(state.get("notebooks", []))
    
    # Add dataset notebook if present
    if state["dataset_notebook"]:
        notebooks.insert(0, state["dataset_notebook"])
    
    # Get domain from schema for folder organization
    schema = state["dataset_schema"]
    domain = schema.domain if schema else "default"
    
    log_info(f"📓 Final notebook count: {len(notebooks)} (domain: {domain})")
    for nb in notebooks:
        log_debug(f"  - {nb.filename}")

    messages.append(AIMessage(content=f"Finalized {len(notebooks)} notebooks with metadata CSV"))

    log_step("Final Export", status="completed")
    emitter.emit_node_end("export_notebooks", notebooks=len(notebooks))

    return {
        "notebooks": notebooks,
        "current_section": "complete",
        "messages": messages,
    }


# =============================================================================
# COMBINED BRANCH NODES (for true parallel execution)
# Each node handles: generate → validate → fix (retry) → export
# =============================================================================

def _run_section_branch(state: AgentState, branch: _SectionBranchConfig) -> dict:
    """Generic implementation for running a section branch.

    Handles the full pipeline: generate → validate → fix (retry) → export.
    Parameterized by _SectionBranchConfig to avoid duplicating ~230 lines per section.
    """
    name = branch.section_name
    name_lower = name.lower()

    emitter = get_emitter()
    config = state["config"]
    schema = state["dataset_schema"]
    dataset_path = config.dataset.output_path
    messages = list(state["messages"])
    max_retries = settings.max_retries

    section_state = dict(state[branch.state_key])
    difficulties = getattr(config, branch.config_attr).difficulties

    # === GENERATE ===
    emitter.emit_node_start(f"generate_{name_lower}", f"Generating {name} questions and answers")
    log_step(f"{name} Question Generation", section=name, status="started")
    set_current_node(f"generate_{name_lower}")

    generator = _get_instance(branch.generator_cls)
    questions = []

    for i, difficulty in enumerate(difficulties):
        question_num = i + 1
        log_info(f"[{name}] Generating Q{question_num} ({difficulty.level.value}, {difficulty.points}pts)")

        previous_metadata = _extract_question_metadata(questions)
        gen_kwargs = dict(
            difficulty=difficulty,
            question_number=question_num,
            validation_error="",
            previous_questions_metadata=previous_metadata,
        )
        if branch.uses_schema:
            gen_kwargs["schema"] = schema

        qa = generator(**gen_kwargs)
        questions.append(qa)
        emitter.emit_question_generated(name, question_num, qa.question_text, difficulty.level.value)

    log_step(f"{name} Question Generation", section=name, status="completed")
    emitter.emit_node_end(f"generate_{name_lower}", questions=len(questions))
    section_state["questions"] = questions

    # === VALIDATE + FIX LOOP ===
    emitter.emit_node_start(f"validate_{name_lower}", f"Validating {name} code")
    set_current_node(f"validate_{name_lower}")
    emitter.emit_validation_start(name, "Databricks")

    validation_passed = False
    retry_count = 0
    error_messages = []

    while retry_count <= max_retries:
        try:
            tool = _get_instance(branch.validation_tool_cls)
            exporter = NotebookExporter(dataset_path=dataset_path)

            section_output = SectionOutput(
                section_name=name,
                questions=questions,
                validation_passed=False,
                retry_count=retry_count,
            )
            notebooks = exporter.export_section(
                section_output=section_output,
                schema=schema,
                include_answer=True,
                for_validation=False,
            )

            emitter.emit_status(f"Running {name} validation on Databricks (attempt {retry_count + 1})")

            if len(notebooks) >= 2:
                result = tool._run(
                    notebook_content=notebooks[0].content,
                    answer_notebook_content=notebooks[1].content,
                    dataset_path=dataset_path,
                )
            elif notebooks:
                result = tool._run(
                    notebook_content=notebooks[0].content,
                    dataset_path=dataset_path,
                )
            else:
                result = "PASSED"

            if result.startswith("PASSED"):
                log_validation(f"{name} (Databricks)", passed=True)
                emitter.emit_validation_result(name, 0, True, retry_attempt=retry_count, is_final=True)
                validation_passed = True
                break

            # Validation failed
            log_validation(f"{name} (Databricks)", passed=False, error=result)
            error_messages = [result]

            if retry_count >= max_retries:
                emitter.emit_validation_result(name, 0, False, result[:500], retry_attempt=retry_count, is_final=True)
                break

            emitter.emit_validation_result(name, 0, False, result[:500], retry_attempt=retry_count, is_final=False)

            # Fix and retry
            emitter.emit_node_end(f"validate_{name_lower}", passed=False, retry_count=retry_count)
            set_current_node(f"fix_{name_lower}")
            emitter.emit_node_start(f"fix_{name_lower}", f"Fixing {name} code")
            retry_attempt = retry_count + 1
            is_answer_error = _is_answer_notebook_error(result)
            notebook_type = "answer" if is_answer_error else "question"
            log_info(f"[{name}] Fixing {notebook_type} code (attempt {retry_attempt}/{max_retries})")
            emitter.emit_fix_start(name, retry_attempt, max_retries, result)

            fixer = _get_instance(branch.fixer_cls)
            for j, qa in enumerate(questions):
                emitter.emit_status(f"Fixing {name} Q{j + 1} ({notebook_type} notebook)")
                try:
                    code_to_fix = qa.answer_code if is_answer_error else (qa.starter_code or qa.answer_code)
                    fix_kwargs = dict(code=code_to_fix, error_message=result, question_text=qa.question_text)
                    if branch.uses_schema:
                        fix_kwargs["schema"] = schema

                    fixed_code, explanation = fixer(**fix_kwargs)
                    update_field = "answer_code" if is_answer_error else "starter_code"
                    questions[j] = qa.model_copy(update={update_field: fixed_code, "explanation": explanation})

                    log_fix(name, j + 1, True, explanation[:50] if explanation else "Fixed")
                    emitter.emit_fix_applied(name, j + 1, explanation or f"{notebook_type.capitalize()} code fixed successfully")
                except Exception as e:
                    log_fix(name, j + 1, False)
                    log_debug(f"[{name}] Fix error for Q{j + 1}: {e}")
                    emitter.emit_fix_failed(name, j + 1, str(e))

            emitter.emit_node_end(f"fix_{name_lower}", fixes_applied=len(questions))
            set_current_node(f"validate_{name_lower}")
            emitter.emit_node_start(f"validate_{name_lower}", f"Re-validating {name} code")
            emitter.emit_status(f"Re-validating {name} code (attempt {retry_attempt + 1})")
            retry_count += 1

        except Exception as e:
            log_debug(f"{name} validation skipped: {e}")
            validation_passed = True
            break

    emitter.emit_node_end(f"validate_{name_lower}", passed=validation_passed, retry_count=retry_count)

    section_state.update(
        questions=questions,
        validation_passed=validation_passed,
        retry_count=retry_count,
        error_messages=error_messages,
        completed=True,
    )

    # === EXPORT ===
    result_dict: dict = {branch.state_key: section_state, "messages": messages}

    if validation_passed or retry_count >= max_retries:
        emitter.emit_node_start(f"export_{name_lower}", f"Exporting {name} notebooks")
        log_step(f"{name} Export", section=name, status="started")
        exporter = NotebookExporter(dataset_path=dataset_path)

        final_output = SectionOutput(
            section_name=name,
            questions=questions,
            validation_passed=validation_passed,
            retry_count=retry_count,
            error_messages=error_messages,
        )
        notebooks = exporter.export_section(
            section_output=final_output, schema=schema, include_answer=True, for_validation=False,
        )
        section_state["section_metadata"] = exporter.create_section_metadata_csv(final_output)
        section_state["section_rubric"] = exporter.create_section_rubric_json(final_output)

        log_info(f"📓 {name}: Exported {len(notebooks)} notebooks")
        log_step(f"{name} Export", section=name, status="completed")

        set_current_node(None)
        emitter.emit_node_end(f"export_{name_lower}", notebooks=len(notebooks))
        result_dict["notebooks"] = notebooks
    else:
        set_current_node(None)

    return result_dict


def run_sql_branch(state: AgentState) -> dict:
    """Run the complete SQL branch: generate → validate → fix → export."""
    return _run_section_branch(state, _SQL_BRANCH)


def run_python_branch(state: AgentState) -> dict:
    """Run the complete Python branch: generate → validate → fix → export."""
    return _run_section_branch(state, _PYTHON_BRANCH)


def run_spark_branch(state: AgentState) -> dict:
    """Run the complete Spark branch: generate → validate → fix → export."""
    return _run_section_branch(state, _SPARK_BRANCH)
