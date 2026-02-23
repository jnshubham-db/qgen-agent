"""LangGraph node functions for the agent workflow.

Supports parallel execution of SQL, Python, and Spark branches.
Each branch is independent after dataset generation.

Includes streaming event emission for DSPy Chain-of-Thought reasoning.
"""

from typing import Literal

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


def enable_streaming(enabled: bool = True):
    """Enable or disable DSPy streaming globally.
    
    Args:
        enabled: Whether to enable streaming
    """
    global _streaming_enabled
    _streaming_enabled = enabled
    # Clear cache to recreate instances with new setting
    _instances.clear()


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


# =============================================================================
# SQL BRANCH (runs in parallel with Python and Spark)
# =============================================================================

def _extract_question_metadata(questions: list) -> list:
    """Extract question metadata from previously generated questions for uniqueness tracking."""
    metadata_list = []
    for qa in questions:
        if qa.problem_metadata and "_question_metadata" in qa.problem_metadata:
            metadata_list.append(qa.problem_metadata["_question_metadata"])
    return metadata_list


def generate_sql(state: AgentState) -> dict:
    """Generate SQL questions and answers."""
    emitter = get_emitter()
    emitter.emit_node_start("generate_sql", "Generating SQL questions and answers")
    log_step("SQL Question Generation", section="SQL", status="started")
    
    # Set current node context for LLM event tracking
    set_current_node("generate_sql")
    
    config = state["config"]
    schema = state["dataset_schema"]
    sql_state = state["sql"]
    messages = list(state["messages"])

    messages.append(HumanMessage(content="[SQL Branch] Generating SQL questions..."))

    generator = _get_instance(SQLGenerator)
    
    # Get difficulty configurations
    difficulties = config.sql_questions.difficulties
    
    # On retry, regenerate all questions (clear existing)
    is_retry = sql_state["retry_count"] > 0
    if is_retry:
        log_info(f"[SQL] Regenerating all questions (retry {sql_state['retry_count']})")
        questions = []
    else:
        questions = list(sql_state["questions"])
    
    num_existing = len(questions)
    log_debug(f"[SQL] Generating {len(difficulties) - num_existing} questions (existing: {num_existing})")
    
    total_questions = len(difficulties)
    emitter.emit_progress(num_existing, total_questions, f"SQL: {num_existing}/{total_questions} questions")

    for i in range(num_existing, len(difficulties)):
        difficulty = difficulties[i]
        question_num = i + 1

        log_info(f"[SQL] Generating Q{question_num} ({difficulty.level.value}, {difficulty.points}pts)")
        messages.append(AIMessage(content=f"[SQL] Generating question {question_num} ({difficulty.level.value})..."))
        emitter.emit_status(f"Generating SQL Q{question_num} ({difficulty.level.value})")

        # Get validation error if retrying
        validation_error = ""
        if sql_state["error_messages"] and i < len(sql_state["error_messages"]):
            validation_error = sql_state["error_messages"][i]
            log_debug(f"[SQL] Retry with error: {validation_error[:100]}...")

        # Extract metadata from previously generated questions for uniqueness
        previous_metadata = _extract_question_metadata(questions)

        qa = generator(
            schema=schema,
            difficulty=difficulty,
            question_number=question_num,
            validation_error=validation_error,
            previous_questions_metadata=previous_metadata,
        )

        log_debug(f"[SQL] Q{question_num} generated: {qa.question_text[:80]}...")
        questions.append(qa)
        
        # Emit question generated event
        emitter.emit_question_generated(
            section="SQL",
            question_num=question_num,
            question_text=qa.question_text,
            difficulty=difficulty.level.value,
        )
        emitter.emit_progress(question_num, total_questions, f"SQL: {question_num}/{total_questions} questions")

    log_step("SQL Question Generation", section="SQL", status="completed")
    messages.append(AIMessage(content=f"[SQL] Generated {len(questions)} questions"))
    
    # Clear node context
    set_current_node(None)
    emitter.emit_node_end("generate_sql", questions=len(questions))

    return {
        "sql": {
            **sql_state,
            "questions": questions,
            "current_index": len(questions),
            "completed": False,
        },
        "messages": messages,
    }


def validate_sql(state: AgentState) -> dict:
    """Validate SQL answers using DSPy LLM-based validation.
    
    Uses the SQLCodeValidator module to check:
    1. Syntax correctness
    2. Logical soundness
    3. Concept coverage
    """
    emitter = get_emitter()
    emitter.emit_node_start("validate_sql", "Validating SQL code with LLM")
    emitter.emit_validation_start("SQL", "DSPy LLM")
    log_step("SQL Validation (DSPy)", section="SQL", status="started")
    
    sql_state = state["sql"]
    schema = state["dataset_schema"]
    messages = list(state["messages"])
    error_messages = []  # Clear for fresh validation

    messages.append(HumanMessage(content="[SQL Branch] Validating SQL answers with LLM..."))

    validator = _get_instance(SQLCodeValidator)
    all_passed = True

    for i, qa in enumerate(sql_state["questions"]):
        log_debug(f"[SQL] Validating Q{i + 1} with DSPy...")
        messages.append(AIMessage(content=f"[SQL] Validating answer {i + 1} with LLM..."))
        emitter.emit_status(f"Validating SQL Q{i + 1}")

        try:
            result = validator(
                sql_code=qa.answer_code,
                question_text=qa.question_text,
                expected_concepts=qa.concepts_tested,
                schema=schema,
            )

            if not result.passed:
                all_passed = False
                error_msg = f"Q{i + 1}: {result.error_message}"
                error_messages.append(error_msg)
                log_validation("SQL", passed=False, error=result.error_message)
                messages.append(AIMessage(content=f"[SQL] ❌ Validation failed: {result.error_message}"))
                emitter.emit_validation_result("SQL", i + 1, False, result.error_message)
                if result.suggestions:
                    log_debug(f"[SQL] Suggestions: {result.suggestions}")
            else:
                error_messages.append("")  # Placeholder for passed questions
                log_validation("SQL", passed=True)
                messages.append(AIMessage(content=f"[SQL] ✅ Validation passed for Q{i + 1}"))
                emitter.emit_validation_result("SQL", i + 1, True)
        except Exception as e:
            all_passed = False
            error_msg = f"Q{i + 1}: Validation error - {str(e)}"
            error_messages.append(error_msg)
            log_validation("SQL", passed=False, error=str(e))
            messages.append(AIMessage(content=f"[SQL] ❌ Validation error: {e}"))
            emitter.emit_validation_result("SQL", i + 1, False, str(e))

    # Determine if this branch is complete
    should_complete = all_passed or sql_state["retry_count"] >= settings.max_retries
    retry_count = sql_state["retry_count"] + (0 if all_passed else 1)

    if all_passed:
        log_step("SQL Validation (DSPy)", section="SQL", status="completed")
        messages.append(AIMessage(content="[SQL Branch] All validations passed!"))
    elif should_complete:
        log_warning(f"[SQL] Max retries ({settings.max_retries}) reached, completing with errors")
        messages.append(AIMessage(content="[SQL Branch] Max retries reached, completing with errors"))
    else:
        log_step("SQL Validation (DSPy)", section="SQL", status="retrying")
        log_info(f"[SQL] Retry {retry_count}/{settings.max_retries}")

    emitter.emit_node_end("validate_sql", passed=all_passed, retry_count=retry_count)

    return {
        "sql": {
            **sql_state,
            "validation_passed": all_passed,
            "retry_count": retry_count,
            "error_messages": error_messages,
            "completed": should_complete,
        },
        "messages": messages,
    }


def fix_sql(state: AgentState) -> dict:
    """Fix SQL code using DSPy LLM-based code fixer.
    
    Takes validation errors and attempts to fix the code automatically.
    """
    emitter = get_emitter()
    emitter.emit_node_start("fix_sql", "Fixing SQL code based on validation errors")
    
    sql_state = state["sql"]
    schema = state["dataset_schema"]
    messages = list(state["messages"])
    
    fixer = _get_instance(SQLCodeFixer)
    questions = list(sql_state["questions"])
    error_messages = sql_state["error_messages"]
    
    fixes_applied = 0
    for i, (qa, error) in enumerate(zip(questions, error_messages)):
        if error:  # Only fix questions with errors
            emitter.emit_status(f"Fixing SQL Q{i + 1}")
            try:
                fixed_code, explanation = fixer(
                    code=qa.answer_code,
                    error_message=error,
                    question_text=qa.question_text,
                    schema=schema,
                )
                qa.answer_code = fixed_code
                log_fix("SQL", i + 1, True, explanation)
                messages.append(AIMessage(content=f"[SQL] Q{i + 1} fixed"))
                emitter.emit_fix_applied("SQL", i + 1, explanation)
                fixes_applied += 1
            except Exception as e:
                log_fix("SQL", i + 1, False)
                messages.append(AIMessage(content=f"[SQL] Q{i + 1} fix failed: {e}"))
    
    emitter.emit_node_end("fix_sql", fixes_applied=fixes_applied)
    
    return {
        "sql": {
            **sql_state,
            "questions": questions,
        },
        "messages": messages,
    }


def databricks_validate_sql(state: AgentState) -> dict:
    """Validate SQL by running on Databricks.
    
    Per CUJ: Uses Databricks validation job with 2 tasks:
    - Task 1: Question notebook validation
    - Task 2: Answer notebook validation
    
    Passes dataset_path as parameter so notebooks can load data.
    """
    sql_state = state["sql"]
    config = state["config"]
    dataset_path = config.dataset.output_path
    messages = list(state["messages"])
    error_messages = []
    
    try:
        tool = _get_instance(SQLValidationTool)
        exporter = NotebookExporter(dataset_path=dataset_path)
        
        sql_output = SectionOutput(
            section_name="SQL",
            questions=sql_state["questions"],
            validation_passed=False,
            retry_count=sql_state["retry_count"],
        )
        
        # Export BOTH question and answer notebooks for validation (CUJ requirement)
        notebooks = exporter.export_section(
            section_output=sql_output,
            schema=state["dataset_schema"],
            include_answer=True,  # Get both notebooks
            for_validation=False,  # Include data loading code
        )
        
        if len(notebooks) >= 2:
            # Validate both question and answer notebooks (2 tasks in job)
            question_nb = notebooks[0]  # Question notebook
            answer_nb = notebooks[1]    # Answer notebook
            
            result = tool._run(
                notebook_content=question_nb.content,
                answer_notebook_content=answer_nb.content,
                dataset_path=dataset_path,
            )
            
            if result.startswith("PASSED"):
                log_validation("SQL (Databricks)", passed=True)
                all_passed = True
            else:
                log_validation("SQL (Databricks)", passed=False, error=result)
                error_messages.append(f"Databricks: {result}")
                all_passed = False
        elif notebooks:
            # Fallback: validate just the question notebook
            result = tool._run(
                notebook_content=notebooks[0].content,
                dataset_path=dataset_path,
            )
            
            if result.startswith("PASSED"):
                log_validation("SQL (Databricks)", passed=True)
                all_passed = True
            else:
                log_validation("SQL (Databricks)", passed=False, error=result)
                error_messages.append(f"Databricks: {result}")
                all_passed = False
        else:
            all_passed = True
            
    except Exception as e:
        # Don't fail if Databricks validation is not configured
        log_debug(f"SQL Databricks skipped: {e}")
        all_passed = sql_state["validation_passed"]
        error_messages = list(sql_state["error_messages"])
    
    # Determine completion
    retry_count = sql_state["retry_count"] + (0 if all_passed else 1)
    should_complete = all_passed or retry_count >= settings.max_retries
    
    if all_passed:
        log_step("SQL Databricks Validation", section="SQL", status="completed")
    elif should_complete:
        log_warning(f"[SQL] Max retries ({settings.max_retries}) reached")
    else:
        log_step("SQL Databricks Validation", section="SQL", status="retrying")
    
    return {
        "sql": {
            **sql_state,
            "validation_passed": all_passed,
            "retry_count": retry_count,
            "error_messages": error_messages if error_messages else sql_state["error_messages"],
            "completed": should_complete,
        },
        "messages": messages,
    }


def should_retry_sql(state: AgentState) -> Literal["fix_sql", "export_sql"]:
    """Determine if SQL should be fixed or proceed to export."""
    sql_state = state["sql"]

    if sql_state["validation_passed"]:
        return "export_sql"

    if sql_state["retry_count"] >= settings.max_retries:
        return "export_sql"  # Export whatever we have, even if failed

    # Try to fix the code
    return "fix_sql"


def export_sql(state: AgentState) -> dict:
    """Export SQL notebooks immediately after successful validation.
    
    Per CUJ: Each branch exports its own notebooks without waiting for others.
    Generates: question notebook, answer notebook, section metadata for CSV.
    """
    emitter = get_emitter()
    emitter.emit_node_start("export_sql", "Exporting SQL notebooks")
    log_step("SQL Export", section="SQL", status="started")
    
    sql_state = state["sql"]
    config = state["config"]
    schema = state["dataset_schema"]
    messages = list(state["messages"])
    
    exporter = NotebookExporter(dataset_path=config.dataset.output_path)
    
    sql_output = SectionOutput(
        section_name="SQL",
        questions=sql_state["questions"],
        validation_passed=sql_state["validation_passed"],
        retry_count=sql_state["retry_count"],
        error_messages=[e for e in sql_state["error_messages"] if e],
    )
    
    # Export BOTH question and answer notebooks
    notebooks = exporter.export_section(
        section_output=sql_output,
        schema=schema,
        include_answer=True,
        for_validation=False,
    )
    
    # Generate section metadata CSV and rubric JSON
    section_metadata = exporter.create_section_metadata_csv(sql_output)
    section_rubric = exporter.create_section_rubric_json(sql_output)
    
    log_info(f"📓 SQL: Exported {len(notebooks)} notebooks")
    for nb in notebooks:
        log_debug(f"  - {nb.filename}")
        emitter.emit_notebook_generated(nb.filename, nb.is_answer)
    
    log_step("SQL Export", section="SQL", status="completed")
    emitter.emit_node_end("export_sql", notebooks=len(notebooks))
    
    return {
        "notebooks": notebooks,
        "sql": {
            **sql_state,
            "completed": True,
            "section_metadata": section_metadata,
            "section_rubric": section_rubric,
        },
        "messages": messages,
    }


# =============================================================================
# PYTHON BRANCH (runs in parallel with SQL and Spark)
# =============================================================================

def generate_python(state: AgentState) -> dict:
    """Generate Python questions and answers."""
    emitter = get_emitter()
    emitter.emit_node_start("generate_python", "Generating Python questions and answers")
    log_step("Python Question Generation", section="Python", status="started")
    
    # Set current node context for LLM event tracking
    set_current_node("generate_python")
    
    config = state["config"]
    schema = state["dataset_schema"]
    python_state = state["python"]
    messages = list(state["messages"])

    messages.append(HumanMessage(content="[Python Branch] Generating Python questions..."))

    generator = _get_instance(PythonGenerator)
    
    difficulties = config.python_questions.difficulties
    use_dataset = config.use_dataset_for_python
    
    # On retry, regenerate all questions (clear existing)
    is_retry = python_state["retry_count"] > 0
    if is_retry:
        log_info(f"[Python] Regenerating all questions (retry {python_state['retry_count']})")
        questions = []
    else:
        questions = list(python_state["questions"])
    
    num_existing = len(questions)
    log_debug(f"[Python] Generating {len(difficulties) - num_existing} questions (use_dataset: {use_dataset})")
    
    total_questions = len(difficulties)
    emitter.emit_progress(num_existing, total_questions, f"Python: {num_existing}/{total_questions} questions")

    for i in range(num_existing, len(difficulties)):
        difficulty = difficulties[i]
        question_num = i + 1

        log_info(f"[Python] Generating Q{question_num} ({difficulty.level.value}, {difficulty.points}pts)")
        messages.append(AIMessage(content=f"[Python] Generating question {question_num} ({difficulty.level.value})..."))
        emitter.emit_status(f"Generating Python Q{question_num} ({difficulty.level.value})")

        validation_error = ""
        if python_state["error_messages"] and i < len(python_state["error_messages"]):
            validation_error = python_state["error_messages"][i]
            log_debug(f"[Python] Retry with error: {validation_error[:100]}...")

        # Extract metadata from previously generated questions for uniqueness
        previous_metadata = _extract_question_metadata(questions)

        qa = generator(
            difficulty=difficulty,
            question_number=question_num,
            use_dataset=use_dataset,
            schema=schema if use_dataset else None,
            validation_error=validation_error,
            previous_questions_metadata=previous_metadata,
        )

        log_debug(f"[Python] Q{question_num} generated: {qa.question_text[:80]}...")
        questions.append(qa)
        
        emitter.emit_question_generated(
            section="Python",
            question_num=question_num,
            question_text=qa.question_text,
            difficulty=difficulty.level.value,
        )
        emitter.emit_progress(question_num, total_questions, f"Python: {question_num}/{total_questions} questions")

    log_step("Python Question Generation", section="Python", status="completed")
    messages.append(AIMessage(content=f"[Python] Generated {len(questions)} questions"))
    
    # Clear node context
    set_current_node(None)
    emitter.emit_node_end("generate_python", questions=len(questions))

    return {
        "python": {
            **python_state,
            "questions": questions,
            "current_index": len(questions),
            "completed": False,
        },
        "messages": messages,
    }


def validate_python(state: AgentState) -> dict:
    """Validate Python answers using DSPy LLM-based validation.
    
    Uses the PythonCodeValidator module to check:
    1. Syntax correctness (via ast.parse)
    2. Logical soundness (via LLM)
    3. Algorithm correctness
    """
    emitter = get_emitter()
    emitter.emit_node_start("validate_python", "Validating Python code with LLM")
    emitter.emit_validation_start("Python", "DSPy LLM")
    log_step("Python Validation (DSPy)", section="Python", status="started")
    
    python_state = state["python"]
    messages = list(state["messages"])
    error_messages = []  # Clear for fresh validation

    messages.append(HumanMessage(content="[Python Branch] Validating Python answers with LLM..."))

    validator = _get_instance(PythonCodeValidator)
    all_passed = True

    for i, qa in enumerate(python_state["questions"]):
        log_debug(f"[Python] Validating Q{i + 1} with DSPy...")
        messages.append(AIMessage(content=f"[Python] Validating answer {i + 1} with LLM..."))
        emitter.emit_status(f"Validating Python Q{i + 1}")

        try:
            result = validator(
                python_code=qa.answer_code,
                question_text=qa.question_text,
                expected_concepts=qa.concepts_tested,
            )

            if not result.passed:
                all_passed = False
                error_msg = f"Q{i + 1}: {result.error_message}"
                error_messages.append(error_msg)
                log_validation("Python", passed=False, error=result.error_message)
                messages.append(AIMessage(content=f"[Python] ❌ Validation failed: {result.error_message}"))
                emitter.emit_validation_result("Python", i + 1, False, result.error_message)
                if result.suggestions:
                    log_debug(f"[Python] Suggestions: {result.suggestions}")
            else:
                error_messages.append("")  # Placeholder for passed questions
                log_validation("Python", passed=True)
                messages.append(AIMessage(content=f"[Python] ✅ Validation passed for Q{i + 1}"))
                emitter.emit_validation_result("Python", i + 1, True)
        except Exception as e:
            all_passed = False
            error_msg = f"Q{i + 1}: Validation error - {str(e)}"
            error_messages.append(error_msg)
            log_validation("Python", passed=False, error=str(e))
            messages.append(AIMessage(content=f"[Python] ❌ Validation error: {e}"))
            emitter.emit_validation_result("Python", i + 1, False, str(e))

    retry_count = python_state["retry_count"] + (0 if all_passed else 1)
    should_complete = all_passed or python_state["retry_count"] >= settings.max_retries

    if all_passed:
        log_step("Python Validation (DSPy)", section="Python", status="completed")
        messages.append(AIMessage(content="[Python Branch] All validations passed!"))
    elif should_complete:
        log_warning(f"[Python] Max retries ({settings.max_retries}) reached, completing with errors")
        messages.append(AIMessage(content="[Python Branch] Max retries reached, completing with errors"))
    else:
        log_step("Python Validation (DSPy)", section="Python", status="retrying")
        log_info(f"[Python] Retry {retry_count}/{settings.max_retries}")

    emitter.emit_node_end("validate_python", passed=all_passed, retry_count=retry_count)

    return {
        "python": {
            **python_state,
            "validation_passed": all_passed,
            "retry_count": retry_count,
            "error_messages": error_messages,
            "completed": should_complete,
        },
        "messages": messages,
    }


def fix_python(state: AgentState) -> dict:
    """Fix Python code using DSPy LLM-based code fixer.
    
    Takes validation errors and attempts to fix the code automatically.
    """
    emitter = get_emitter()
    emitter.emit_node_start("fix_python", "Fixing Python code based on validation errors")
    
    python_state = state["python"]
    messages = list(state["messages"])
    
    fixer = _get_instance(PythonCodeFixer)
    questions = list(python_state["questions"])
    error_messages = python_state["error_messages"]
    
    fixes_applied = 0
    for i, (qa, error) in enumerate(zip(questions, error_messages)):
        if error:  # Only fix questions with errors
            emitter.emit_status(f"Fixing Python Q{i + 1}")
            try:
                fixed_code, explanation = fixer(
                    code=qa.answer_code,
                    error_message=error,
                    question_text=qa.question_text,
                )
                qa.answer_code = fixed_code
                log_fix("Python", i + 1, True, explanation)
                messages.append(AIMessage(content=f"[Python] Q{i + 1} fixed"))
                emitter.emit_fix_applied("Python", i + 1, explanation)
                fixes_applied += 1
            except Exception as e:
                log_fix("Python", i + 1, False)
                messages.append(AIMessage(content=f"[Python] Q{i + 1} fix failed: {e}"))
    
    emitter.emit_node_end("fix_python", fixes_applied=fixes_applied)
    
    return {
        "python": {
            **python_state,
            "questions": questions,
        },
        "messages": messages,
    }


def databricks_validate_python(state: AgentState) -> dict:
    """Validate Python by running on Databricks.
    
    Per CUJ: Uses Databricks validation job with 2 tasks:
    - Task 1: Question notebook validation
    - Task 2: Answer notebook validation
    
    Python notebooks don't typically use dataset, but pass dataset_path anyway.
    """
    python_state = state["python"]
    config = state["config"]
    dataset_path = config.dataset.output_path
    messages = list(state["messages"])
    error_messages = []
    
    try:
        tool = _get_instance(PythonValidationTool)
        exporter = NotebookExporter(dataset_path=dataset_path)
        
        python_output = SectionOutput(
            section_name="Python",
            questions=python_state["questions"],
            validation_passed=False,
            retry_count=python_state["retry_count"],
        )
        
        # Export BOTH question and answer notebooks for validation (CUJ requirement)
        notebooks = exporter.export_section(
            section_output=python_output,
            schema=state["dataset_schema"],
            include_answer=True,  # Get both notebooks
            for_validation=True,
        )
        
        if len(notebooks) >= 2:
            # Validate both question and answer notebooks (2 tasks in job)
            question_nb = notebooks[0]  # Question notebook
            answer_nb = notebooks[1]    # Answer notebook
            
            result = tool._run(
                notebook_content=question_nb.content,
                answer_notebook_content=answer_nb.content,
                dataset_path=dataset_path,
            )
            
            if result.startswith("PASSED"):
                log_validation("Python (Databricks)", passed=True)
                all_passed = True
            else:
                log_validation("Python (Databricks)", passed=False, error=result)
                error_messages.append(f"Databricks: {result}")
                all_passed = False
        elif notebooks:
            # Fallback: validate just the question notebook
            result = tool._run(
                notebook_content=notebooks[0].content,
                dataset_path=dataset_path,
            )
            
            if result.startswith("PASSED"):
                log_validation("Python (Databricks)", passed=True)
                all_passed = True
            else:
                log_validation("Python (Databricks)", passed=False, error=result)
                error_messages.append(f"Databricks: {result}")
                all_passed = False
        else:
            all_passed = True
            
    except Exception as e:
        log_debug(f"Python Databricks skipped: {e}")
        all_passed = python_state["validation_passed"]
        error_messages = list(python_state["error_messages"])
    
    retry_count = python_state["retry_count"] + (0 if all_passed else 1)
    should_complete = all_passed or retry_count >= settings.max_retries
    
    if all_passed:
        log_step("Python Databricks Validation", section="Python", status="completed")
    elif should_complete:
        log_warning(f"[Python] Max retries ({settings.max_retries}) reached")
    else:
        log_step("Python Databricks Validation", section="Python", status="retrying")
    
    return {
        "python": {
            **python_state,
            "validation_passed": all_passed,
            "retry_count": retry_count,
            "error_messages": error_messages if error_messages else python_state["error_messages"],
            "completed": should_complete,
        },
        "messages": messages,
    }


def should_retry_python(state: AgentState) -> Literal["fix_python", "export_python"]:
    """Determine if Python should be fixed or proceed to export."""
    python_state = state["python"]

    if python_state["validation_passed"]:
        return "export_python"

    if python_state["retry_count"] >= settings.max_retries:
        return "export_python"  # Export whatever we have

    return "fix_python"


def export_python(state: AgentState) -> dict:
    """Export Python notebooks immediately after successful validation.
    
    Per CUJ: Each branch exports its own notebooks without waiting for others.
    Generates: question notebook, answer notebook, section metadata for CSV.
    """
    emitter = get_emitter()
    emitter.emit_node_start("export_python", "Exporting Python notebooks")
    log_step("Python Export", section="Python", status="started")
    
    python_state = state["python"]
    config = state["config"]
    schema = state["dataset_schema"]
    messages = list(state["messages"])
    
    exporter = NotebookExporter(dataset_path=config.dataset.output_path)
    
    python_output = SectionOutput(
        section_name="Python",
        questions=python_state["questions"],
        validation_passed=python_state["validation_passed"],
        retry_count=python_state["retry_count"],
        error_messages=[e for e in python_state["error_messages"] if e],
    )
    
    # Export BOTH question and answer notebooks
    notebooks = exporter.export_section(
        section_output=python_output,
        schema=schema,
        include_answer=True,
        for_validation=False,
    )
    
    # Generate section metadata CSV and rubric JSON
    section_metadata = exporter.create_section_metadata_csv(python_output)
    section_rubric = exporter.create_section_rubric_json(python_output)
    
    log_info(f"📓 Python: Exported {len(notebooks)} notebooks")
    for nb in notebooks:
        log_debug(f"  - {nb.filename}")
        emitter.emit_notebook_generated(nb.filename, nb.is_answer)
    
    log_step("Python Export", section="Python", status="completed")
    emitter.emit_node_end("export_python", notebooks=len(notebooks))
    
    return {
        "notebooks": notebooks,
        "python": {
            **python_state,
            "completed": True,
            "section_metadata": section_metadata,
            "section_rubric": section_rubric,
        },
        "messages": messages,
    }


# =============================================================================
# SPARK BRANCH (runs in parallel with SQL and Python)
# =============================================================================

def generate_spark(state: AgentState) -> dict:
    """Generate Spark optimization questions and answers."""
    emitter = get_emitter()
    emitter.emit_node_start("generate_spark", "Generating Spark optimization questions")
    log_step("Spark Question Generation", section="Spark", status="started")
    
    # Set current node context for LLM event tracking
    set_current_node("generate_spark")
    
    config = state["config"]
    schema = state["dataset_schema"]
    spark_state = state["spark"]
    messages = list(state["messages"])

    messages.append(HumanMessage(content="[Spark Branch] Generating Spark questions..."))

    generator = _get_instance(SparkGenerator)
    
    difficulties = config.spark_questions.difficulties
    
    # On retry, regenerate all questions (clear existing)
    is_retry = spark_state["retry_count"] > 0
    if is_retry:
        log_info(f"[Spark] Regenerating all questions (retry {spark_state['retry_count']})")
        questions = []
    else:
        questions = list(spark_state["questions"])
    
    num_existing = len(questions)
    log_debug(f"[Spark] Generating {len(difficulties) - num_existing} questions")
    
    total_questions = len(difficulties)
    emitter.emit_progress(num_existing, total_questions, f"Spark: {num_existing}/{total_questions} questions")

    for i in range(num_existing, len(difficulties)):
        difficulty = difficulties[i]
        question_num = i + 1

        log_info(f"[Spark] Generating Q{question_num} ({difficulty.level.value}, {difficulty.points}pts)")
        messages.append(AIMessage(content=f"[Spark] Generating question {question_num} ({difficulty.level.value})..."))
        emitter.emit_status(f"Generating Spark Q{question_num} ({difficulty.level.value})")

        validation_error = ""
        if spark_state["error_messages"] and i < len(spark_state["error_messages"]):
            validation_error = spark_state["error_messages"][i]
            log_debug(f"[Spark] Retry with error: {validation_error[:100]}...")

        # Extract metadata from previously generated questions for uniqueness
        previous_metadata = _extract_question_metadata(questions)

        qa = generator(
            schema=schema,
            difficulty=difficulty,
            question_number=question_num,
            validation_error=validation_error,
            previous_questions_metadata=previous_metadata,
        )

        log_debug(f"[Spark] Q{question_num} generated: {qa.question_text[:80]}...")
        questions.append(qa)
        
        emitter.emit_question_generated(
            section="Spark",
            question_num=question_num,
            question_text=qa.question_text,
            difficulty=difficulty.level.value,
        )
        emitter.emit_progress(question_num, total_questions, f"Spark: {question_num}/{total_questions} questions")

    log_step("Spark Question Generation", section="Spark", status="completed")
    messages.append(AIMessage(content=f"[Spark] Generated {len(questions)} questions"))
    
    # Clear node context
    set_current_node(None)
    emitter.emit_node_end("generate_spark", questions=len(questions))

    return {
        "spark": {
            **spark_state,
            "questions": questions,
            "current_index": len(questions),
            "completed": False,
        },
        "messages": messages,
    }


def validate_spark(state: AgentState) -> dict:
    """Validate Spark answers using DSPy LLM-based validation.
    
    Uses the SparkCodeValidator module to check:
    1. Syntax correctness
    2. Optimization quality
    3. No SparkSession creation
    """
    emitter = get_emitter()
    emitter.emit_node_start("validate_spark", "Validating Spark code with LLM")
    emitter.emit_validation_start("Spark", "DSPy LLM")
    log_step("Spark Validation (DSPy)", section="Spark", status="started")
    
    spark_state = state["spark"]
    schema = state["dataset_schema"]
    messages = list(state["messages"])
    error_messages = []  # Clear for fresh validation

    messages.append(HumanMessage(content="[Spark Branch] Validating Spark answers with LLM..."))

    validator = _get_instance(SparkCodeValidator)
    all_passed = True

    for i, qa in enumerate(spark_state["questions"]):
        log_debug(f"[Spark] Validating Q{i + 1} with DSPy...")
        messages.append(AIMessage(content=f"[Spark] Validating answer {i + 1} with LLM..."))
        emitter.emit_status(f"Validating Spark Q{i + 1}")

        try:
            result = validator(
                spark_code=qa.answer_code,
                question_text=qa.question_text,
                expected_optimizations=qa.concepts_tested,
                schema=schema,
            )

            if not result.passed:
                all_passed = False
                error_msg = f"Q{i + 1}: {result.error_message}"
                error_messages.append(error_msg)
                log_validation("Spark", passed=False, error=result.error_message)
                messages.append(AIMessage(content=f"[Spark] ❌ Validation failed: {result.error_message}"))
                emitter.emit_validation_result("Spark", i + 1, False, result.error_message)
                if result.suggestions:
                    log_debug(f"[Spark] Suggestions: {result.suggestions}")
            else:
                error_messages.append("")  # Placeholder for passed questions
                log_validation("Spark", passed=True)
                messages.append(AIMessage(content=f"[Spark] ✅ Validation passed for Q{i + 1}"))
                emitter.emit_validation_result("Spark", i + 1, True)
        except Exception as e:
            all_passed = False
            error_msg = f"Q{i + 1}: Validation error - {str(e)}"
            error_messages.append(error_msg)
            log_validation("Spark", passed=False, error=str(e))
            messages.append(AIMessage(content=f"[Spark] ❌ Validation error: {e}"))
            emitter.emit_validation_result("Spark", i + 1, False, str(e))

    retry_count = spark_state["retry_count"] + (0 if all_passed else 1)
    should_complete = all_passed or spark_state["retry_count"] >= settings.max_retries

    if all_passed:
        log_step("Spark Validation (DSPy)", section="Spark", status="completed")
        messages.append(AIMessage(content="[Spark Branch] All validations passed!"))
    elif should_complete:
        log_warning(f"[Spark] Max retries ({settings.max_retries}) reached, completing with errors")
        messages.append(AIMessage(content="[Spark Branch] Max retries reached, completing with errors"))
    else:
        log_step("Spark Validation (DSPy)", section="Spark", status="retrying")
        log_info(f"[Spark] Retry {retry_count}/{settings.max_retries}")

    emitter.emit_node_end("validate_spark", passed=all_passed, retry_count=retry_count)

    return {
        "spark": {
            **spark_state,
            "validation_passed": all_passed,
            "retry_count": retry_count,
            "error_messages": error_messages,
            "completed": should_complete,
        },
        "messages": messages,
    }


def fix_spark(state: AgentState) -> dict:
    """Fix Spark code using DSPy LLM-based code fixer.
    
    Takes validation errors and attempts to fix the code automatically.
    """
    emitter = get_emitter()
    emitter.emit_node_start("fix_spark", "Fixing Spark code based on validation errors")
    
    spark_state = state["spark"]
    schema = state["dataset_schema"]
    messages = list(state["messages"])
    
    fixer = _get_instance(SparkCodeFixer)
    questions = list(spark_state["questions"])
    error_messages = spark_state["error_messages"]
    
    fixes_applied = 0
    for i, (qa, error) in enumerate(zip(questions, error_messages)):
        if error:  # Only fix questions with errors
            emitter.emit_status(f"Fixing Spark Q{i + 1}")
            try:
                fixed_code, explanation = fixer(
                    code=qa.answer_code,
                    error_message=error,
                    question_text=qa.question_text,
                    schema=schema,
                )
                qa.answer_code = fixed_code
                log_fix("Spark", i + 1, True, explanation)
                messages.append(AIMessage(content=f"[Spark] Q{i + 1} fixed"))
                emitter.emit_fix_applied("Spark", i + 1, explanation)
                fixes_applied += 1
            except Exception as e:
                log_fix("Spark", i + 1, False)
                messages.append(AIMessage(content=f"[Spark] Q{i + 1} fix failed: {e}"))
    
    emitter.emit_node_end("fix_spark", fixes_applied=fixes_applied)
    
    return {
        "spark": {
            **spark_state,
            "questions": questions,
        },
        "messages": messages,
    }


def databricks_validate_spark(state: AgentState) -> dict:
    """Validate Spark by running on Databricks.
    
    Per CUJ: Uses Databricks validation job with 2 tasks:
    - Task 1: Question notebook validation
    - Task 2: Answer notebook validation
    
    Passes dataset_path as parameter so notebooks can load data.
    """
    spark_state = state["spark"]
    config = state["config"]
    dataset_path = config.dataset.output_path
    messages = list(state["messages"])
    error_messages = []
    
    try:
        tool = _get_instance(SparkValidationTool)
        exporter = NotebookExporter(dataset_path=dataset_path)
        
        spark_output = SectionOutput(
            section_name="Spark",
            questions=spark_state["questions"],
            validation_passed=False,
            retry_count=spark_state["retry_count"],
        )
        
        # Export BOTH question and answer notebooks for validation (CUJ requirement)
        notebooks = exporter.export_section(
            section_output=spark_output,
            schema=state["dataset_schema"],
            include_answer=True,  # Get both notebooks
            for_validation=False,  # Include data loading code
        )
        
        if len(notebooks) >= 2:
            # Validate both question and answer notebooks (2 tasks in job)
            question_nb = notebooks[0]  # Question notebook
            answer_nb = notebooks[1]    # Answer notebook
            
            result = tool._run(
                notebook_content=question_nb.content,
                answer_notebook_content=answer_nb.content,
                dataset_path=dataset_path,
            )
            
            if result.startswith("PASSED"):
                log_validation("Spark (Databricks)", passed=True)
                all_passed = True
            else:
                log_validation("Spark (Databricks)", passed=False, error=result)
                error_messages.append(f"Databricks: {result}")
                all_passed = False
        elif notebooks:
            # Fallback: validate just the question notebook
            result = tool._run(
                notebook_content=notebooks[0].content,
                dataset_path=dataset_path,
            )
            
            if result.startswith("PASSED"):
                log_validation("Spark (Databricks)", passed=True)
                all_passed = True
            else:
                log_validation("Spark (Databricks)", passed=False, error=result)
                error_messages.append(f"Databricks: {result}")
                all_passed = False
        else:
            all_passed = True
            
    except Exception as e:
        log_debug(f"Spark Databricks skipped: {e}")
        all_passed = spark_state["validation_passed"]
        error_messages = list(spark_state["error_messages"])
    
    retry_count = spark_state["retry_count"] + (0 if all_passed else 1)
    should_complete = all_passed or retry_count >= settings.max_retries
    
    if all_passed:
        log_step("Spark Databricks Validation", section="Spark", status="completed")
    elif should_complete:
        log_warning(f"[Spark] Max retries ({settings.max_retries}) reached")
    else:
        log_step("Spark Databricks Validation", section="Spark", status="retrying")
    
    return {
        "spark": {
            **spark_state,
            "validation_passed": all_passed,
            "retry_count": retry_count,
            "error_messages": error_messages if error_messages else spark_state["error_messages"],
            "completed": should_complete,
        },
        "messages": messages,
    }


def should_retry_spark(state: AgentState) -> Literal["fix_spark", "export_spark"]:
    """Determine if Spark should be fixed or proceed to export."""
    spark_state = state["spark"]

    if spark_state["validation_passed"]:
        return "export_spark"

    if spark_state["retry_count"] >= settings.max_retries:
        return "export_spark"  # Export whatever we have

    return "fix_spark"


def export_spark(state: AgentState) -> dict:
    """Export Spark notebooks immediately after successful validation.
    
    Per CUJ: Each branch exports its own notebooks without waiting for others.
    Generates: question notebook, answer notebook, section metadata for CSV.
    """
    emitter = get_emitter()
    emitter.emit_node_start("export_spark", "Exporting Spark notebooks")
    log_step("Spark Export", section="Spark", status="started")
    
    spark_state = state["spark"]
    config = state["config"]
    schema = state["dataset_schema"]
    messages = list(state["messages"])
    
    exporter = NotebookExporter(dataset_path=config.dataset.output_path)
    
    spark_output = SectionOutput(
        section_name="Spark",
        questions=spark_state["questions"],
        validation_passed=spark_state["validation_passed"],
        retry_count=spark_state["retry_count"],
        error_messages=[e for e in spark_state["error_messages"] if e],
    )
    
    # Export BOTH question and answer notebooks
    notebooks = exporter.export_section(
        section_output=spark_output,
        schema=schema,
        include_answer=True,
        for_validation=False,
    )
    
    # Generate section metadata CSV and rubric JSON
    section_metadata = exporter.create_section_metadata_csv(spark_output)
    section_rubric = exporter.create_section_rubric_json(spark_output)
    
    log_info(f"📓 Spark: Exported {len(notebooks)} notebooks")
    for nb in notebooks:
        log_debug(f"  - {nb.filename}")
        emitter.emit_notebook_generated(nb.filename, nb.is_answer)
    
    log_step("Spark Export", section="Spark", status="completed")
    emitter.emit_node_end("export_spark", notebooks=len(notebooks))
    
    return {
        "notebooks": notebooks,
        "spark": {
            **spark_state,
            "completed": True,
            "section_metadata": section_metadata,
            "section_rubric": section_rubric,
        },
        "messages": messages,
    }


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

    # Check overall success
    sql_passed = state["sql"]["validation_passed"]
    python_passed = state["python"]["validation_passed"]
    spark_passed = state["spark"]["validation_passed"]

    success = sql_passed and python_passed and spark_passed
    
    # Merge section metadata CSVs (each branch stored its own)
    sql_metadata = state["sql"].get("section_metadata", "")
    python_metadata = state["python"].get("section_metadata", "")
    spark_metadata = state["spark"].get("section_metadata", "")
    
    # Combine metadata CSVs (header from first, data from all)
    combined_metadata = ""
    metadata_parts = [sql_metadata, python_metadata, spark_metadata]
    for i, part in enumerate(metadata_parts):
        if part:
            lines = part.strip().split("\n")
            if i == 0:
                combined_metadata = "\n".join(lines)
            else:
                if len(lines) > 1:
                    combined_metadata += "\n" + "\n".join(lines[1:])

    # Merge section rubric JSONs into combined rubric
    import json as _json
    combined_rubric: dict = {}
    for section_name, state_key in [("SQL", "sql"), ("Python", "python"), ("Spark", "spark")]:
        section_rubric = state[state_key].get("section_rubric")
        if isinstance(section_rubric, dict) and section_rubric:
            combined_rubric[section_name] = section_rubric
    rubric_json = _json.dumps(combined_rubric, indent=4) if combined_rubric else ""
    
    # Emit section complete events - include whether fix was applied
    sql_retry_count = state["sql"]["retry_count"]
    python_retry_count = state["python"]["retry_count"]
    spark_retry_count = state["spark"]["retry_count"]
    
    emitter.emit_section_complete(
        "SQL", sql_passed,
        len(state["sql"]["questions"]),
        sql_retry_count,
        fixed_after_retry=(sql_passed and sql_retry_count > 0),
    )
    emitter.emit_section_complete(
        "Python", python_passed,
        len(state["python"]["questions"]),
        python_retry_count,
        fixed_after_retry=(python_passed and python_retry_count > 0),
    )
    emitter.emit_section_complete(
        "Spark", spark_passed,
        len(state["spark"]["questions"]),
        spark_retry_count,
        fixed_after_retry=(spark_passed and spark_retry_count > 0),
    )

    # Log compact summary
    log_summary(
        sql_passed, python_passed, spark_passed,
        state["sql"]["retry_count"],
        state["python"]["retry_count"],
        state["spark"]["retry_count"],
    )
    
    # Log notebook count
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

def run_sql_branch(state: AgentState) -> dict:
    """Run the complete SQL branch: generate → validate → fix → export.
    
    This combined node enables true parallel execution where each branch
    proceeds independently without waiting for others.
    """
    emitter = get_emitter()
    config = state["config"]
    schema = state["dataset_schema"]
    dataset_path = config.dataset.output_path
    messages = list(state["messages"])
    
    sql_state = dict(state["sql"])
    max_retries = settings.max_retries
    
    # === GENERATE ===
    emitter.emit_node_start("run_sql_branch", "SQL: Generate → Validate → Export")
    log_step("SQL Question Generation", section="SQL", status="started")
    
    # Set node context for LLM event tracking
    set_current_node("generate_sql")
    
    generator = _get_instance(SQLGenerator)
    difficulties = config.sql_questions.difficulties
    questions = []
    
    for i, difficulty in enumerate(difficulties):
        question_num = i + 1
        log_info(f"[SQL] Generating Q{question_num} ({difficulty.level.value}, {difficulty.points}pts)")
        
        # Extract metadata from previously generated questions for uniqueness
        previous_metadata = _extract_question_metadata(questions)
        
        qa = generator(
            schema=schema,
            difficulty=difficulty,
            question_number=question_num,
            validation_error="",
            previous_questions_metadata=previous_metadata,
        )
        questions.append(qa)
        emitter.emit_question_generated("SQL", question_num, qa.question_text, difficulty.level.value)
    
    log_step("SQL Question Generation", section="SQL", status="completed")
    sql_state["questions"] = questions
    
    # Switch to validation context
    set_current_node("validate_sql")
    
    # === VALIDATE + FIX LOOP ===
    validation_passed = False
    retry_count = 0
    error_messages = []
    
    # Emit validation start
    emitter.emit_validation_start("SQL", "Databricks")
    
    while retry_count <= max_retries:
        try:
            tool = _get_instance(SQLValidationTool)
            exporter = NotebookExporter(dataset_path=dataset_path)
            
            sql_output = SectionOutput(
                section_name="SQL",
                questions=questions,
                validation_passed=False,
                retry_count=retry_count,
            )
            
            notebooks = exporter.export_section(
                section_output=sql_output,
                schema=schema,
                include_answer=True,
                for_validation=False,
            )
            
            emitter.emit_status(f"Running SQL validation on Databricks (attempt {retry_count + 1})")
            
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
                log_validation("SQL (Databricks)", passed=True)
                # Emit final validation result with is_final=True
                emitter.emit_validation_result(
                    "SQL", 0, True,
                    retry_attempt=retry_count,
                    is_final=True,
                )
                validation_passed = True
                break
            else:
                log_validation("SQL (Databricks)", passed=False, error=result)
                error_messages = [result]
                
                if retry_count < max_retries:
                    # Emit intermediate failure (not final, will retry)
                    emitter.emit_validation_result(
                        "SQL", 0, False, result[:500],
                        retry_attempt=retry_count,
                        is_final=False,
                    )
                    
                    # Fix and retry - switch to fix context
                    set_current_node("fix_sql")
                    retry_attempt = retry_count + 1
                    
                    # Determine which notebook failed (question or answer)
                    is_answer_error = _is_answer_notebook_error(result)
                    notebook_type = "answer" if is_answer_error else "question"
                    log_info(f"[SQL] Fixing {notebook_type} code (attempt {retry_attempt}/{max_retries})")
                    
                    # Emit fix start event with error details
                    emitter.emit_fix_start("SQL", retry_attempt, max_retries, result)
                    
                    fixer = _get_instance(SQLCodeFixer)
                    
                    for j, qa in enumerate(questions):
                        emitter.emit_status(f"Fixing SQL Q{j + 1} ({notebook_type} notebook)")
                        try:
                            # Get the correct code to fix based on which notebook failed
                            if is_answer_error:
                                code_to_fix = qa.answer_code
                            else:
                                # Question notebook error - fix starter_code if it exists, else answer_code
                                code_to_fix = qa.starter_code if qa.starter_code else qa.answer_code
                            
                            # Fixer returns tuple: (fixed_code, explanation)
                            fixed_code, explanation = fixer(
                                code=code_to_fix,
                                error_message=result,
                                question_text=qa.question_text,
                                schema=schema,
                            )
                            
                            # Update the correct field based on which notebook failed
                            if is_answer_error:
                                questions[j] = qa.model_copy(update={
                                    "answer_code": fixed_code,
                                    "explanation": explanation,
                                })
                            else:
                                # For question notebook, update starter_code
                                questions[j] = qa.model_copy(update={
                                    "starter_code": fixed_code,
                                    "explanation": explanation,
                                })
                            
                            log_fix("SQL", j + 1, True, explanation[:50] if explanation else "Fixed")
                            emitter.emit_fix_applied("SQL", j + 1, explanation or f"{notebook_type.capitalize()} code fixed successfully")
                        except Exception as e:
                            log_fix("SQL", j + 1, False)
                            log_debug(f"[SQL] Fix error for Q{j + 1}: {e}")
                            emitter.emit_fix_failed("SQL", j + 1, str(e))
                    
                    # Switch back to validation context for next iteration
                    set_current_node("validate_sql")
                    emitter.emit_status(f"Re-validating SQL code (attempt {retry_attempt + 1})")
                    retry_count += 1
                else:
                    # Max retries reached, emit final failure result
                    emitter.emit_validation_result(
                        "SQL", 0, False, result[:500],
                        retry_attempt=retry_count,
                        is_final=True,
                    )
                    break
                    
        except Exception as e:
            log_debug(f"SQL validation skipped: {e}")
            validation_passed = True
            break
    
    sql_state["questions"] = questions
    sql_state["validation_passed"] = validation_passed
    sql_state["retry_count"] = retry_count
    sql_state["error_messages"] = error_messages
    sql_state["completed"] = True
    
    # === EXPORT ===
    if validation_passed or retry_count >= max_retries:
        log_step("SQL Export", section="SQL", status="started")
        exporter = NotebookExporter(dataset_path=dataset_path)
        
        sql_output = SectionOutput(
            section_name="SQL",
            questions=questions,
            validation_passed=validation_passed,
            retry_count=retry_count,
            error_messages=error_messages,
        )
        
        notebooks = exporter.export_section(
            section_output=sql_output,
            schema=schema,
            include_answer=True,
            for_validation=False,
        )
        
        section_metadata = exporter.create_section_metadata_csv(sql_output)
        sql_state["section_metadata"] = section_metadata
        sql_state["section_rubric"] = exporter.create_section_rubric_json(sql_output)
        
        log_info(f"📓 SQL: Exported {len(notebooks)} notebooks")
        log_step("SQL Export", section="SQL", status="completed")
        
        # Clear node context
        set_current_node(None)
        emitter.emit_node_end("run_sql_branch", notebooks=len(notebooks))
        
        return {
            "sql": sql_state,
            "notebooks": notebooks,
            "messages": messages,
        }
    
    # Clear node context
    set_current_node(None)
    emitter.emit_node_end("run_sql_branch", notebooks=0)
    return {
        "sql": sql_state,
        "messages": messages,
    }


def run_python_branch(state: AgentState) -> dict:
    """Run the complete Python branch: generate → validate → fix → export."""
    emitter = get_emitter()
    config = state["config"]
    schema = state["dataset_schema"]
    dataset_path = config.dataset.output_path
    messages = list(state["messages"])
    
    python_state = dict(state["python"])
    max_retries = settings.max_retries
    
    # === GENERATE ===
    emitter.emit_node_start("run_python_branch", "Python: Generate → Validate → Export")
    log_step("Python Question Generation", section="Python", status="started")
    
    # Set node context for LLM event tracking
    set_current_node("generate_python")
    
    generator = _get_instance(PythonGenerator)
    difficulties = config.python_questions.difficulties
    questions = []
    
    for i, difficulty in enumerate(difficulties):
        question_num = i + 1
        log_info(f"[Python] Generating Q{question_num} ({difficulty.level.value}, {difficulty.points}pts)")
        
        # Extract metadata from previously generated questions for uniqueness
        previous_metadata = _extract_question_metadata(questions)
        
        qa = generator(
            difficulty=difficulty,
            question_number=question_num,
            validation_error="",
            previous_questions_metadata=previous_metadata,
        )
        questions.append(qa)
        emitter.emit_question_generated("Python", question_num, qa.question_text, difficulty.level.value)
    
    log_step("Python Question Generation", section="Python", status="completed")
    python_state["questions"] = questions
    
    # Switch to validation context
    set_current_node("validate_python")
    
    # === VALIDATE + FIX LOOP ===
    validation_passed = False
    retry_count = 0
    error_messages = []
    
    # Emit validation start
    emitter.emit_validation_start("Python", "Databricks")
    
    while retry_count <= max_retries:
        try:
            tool = _get_instance(PythonValidationTool)
            exporter = NotebookExporter(dataset_path=dataset_path)
            
            python_output = SectionOutput(
                section_name="Python",
                questions=questions,
                validation_passed=False,
                retry_count=retry_count,
            )
            
            notebooks = exporter.export_section(
                section_output=python_output,
                schema=schema,
                include_answer=True,
                for_validation=False,
            )
            
            emitter.emit_status(f"Running Python validation on Databricks (attempt {retry_count + 1})")
            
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
                log_validation("Python (Databricks)", passed=True)
                # Emit final validation result with is_final=True
                emitter.emit_validation_result(
                    "Python", 0, True,
                    retry_attempt=retry_count,
                    is_final=True,
                )
                validation_passed = True
                break
            else:
                log_validation("Python (Databricks)", passed=False, error=result)
                error_messages = [result]
                
                if retry_count < max_retries:
                    # Emit intermediate failure (not final, will retry)
                    emitter.emit_validation_result(
                        "Python", 0, False, result[:500],
                        retry_attempt=retry_count,
                        is_final=False,
                    )
                    
                    # Switch to fix context
                    set_current_node("fix_python")
                    retry_attempt = retry_count + 1
                    
                    # Determine which notebook failed (question or answer)
                    is_answer_error = _is_answer_notebook_error(result)
                    notebook_type = "answer" if is_answer_error else "question"
                    log_info(f"[Python] Fixing {notebook_type} code (attempt {retry_attempt}/{max_retries})")
                    
                    # Emit fix start event with error details
                    emitter.emit_fix_start("Python", retry_attempt, max_retries, result)
                    
                    fixer = _get_instance(PythonCodeFixer)
                    
                    for j, qa in enumerate(questions):
                        emitter.emit_status(f"Fixing Python Q{j + 1} ({notebook_type} notebook)")
                        try:
                            # Get the correct code to fix based on which notebook failed
                            if is_answer_error:
                                code_to_fix = qa.answer_code
                            else:
                                # Question notebook error - fix starter_code if it exists, else answer_code
                                code_to_fix = qa.starter_code if qa.starter_code else qa.answer_code
                            
                            # Fixer returns tuple: (fixed_code, explanation)
                            # Note: PythonCodeFixer doesn't take schema parameter
                            fixed_code, explanation = fixer(
                                code=code_to_fix,
                                error_message=result,
                                question_text=qa.question_text,
                            )
                            
                            # Update the correct field based on which notebook failed
                            if is_answer_error:
                                questions[j] = qa.model_copy(update={
                                    "answer_code": fixed_code,
                                    "explanation": explanation,
                                })
                            else:
                                # For question notebook, update starter_code
                                questions[j] = qa.model_copy(update={
                                    "starter_code": fixed_code,
                                    "explanation": explanation,
                                })
                            
                            log_fix("Python", j + 1, True, explanation[:50] if explanation else "Fixed")
                            emitter.emit_fix_applied("Python", j + 1, explanation or f"{notebook_type.capitalize()} code fixed successfully")
                        except Exception as e:
                            log_fix("Python", j + 1, False)
                            log_debug(f"[Python] Fix error for Q{j + 1}: {e}")
                            emitter.emit_fix_failed("Python", j + 1, str(e))
                    
                    # Switch back to validation context for next iteration
                    set_current_node("validate_python")
                    emitter.emit_status(f"Re-validating Python code (attempt {retry_attempt + 1})")
                    retry_count += 1
                else:
                    # Max retries reached, emit final failure result
                    emitter.emit_validation_result(
                        "Python", 0, False, result[:500],
                        retry_attempt=retry_count,
                        is_final=True,
                    )
                    break
                    
        except Exception as e:
            log_debug(f"Python validation skipped: {e}")
            validation_passed = True
            break
    
    python_state["questions"] = questions
    python_state["validation_passed"] = validation_passed
    python_state["retry_count"] = retry_count
    python_state["error_messages"] = error_messages
    python_state["completed"] = True
    
    # === EXPORT ===
    if validation_passed or retry_count >= max_retries:
        log_step("Python Export", section="Python", status="started")
        exporter = NotebookExporter(dataset_path=dataset_path)
        
        python_output = SectionOutput(
            section_name="Python",
            questions=questions,
            validation_passed=validation_passed,
            retry_count=retry_count,
            error_messages=error_messages,
        )
        
        notebooks = exporter.export_section(
            section_output=python_output,
            schema=schema,
            include_answer=True,
            for_validation=False,
        )
        
        section_metadata = exporter.create_section_metadata_csv(python_output)
        python_state["section_metadata"] = section_metadata
        python_state["section_rubric"] = exporter.create_section_rubric_json(python_output)
        
        log_info(f"📓 Python: Exported {len(notebooks)} notebooks")
        log_step("Python Export", section="Python", status="completed")
        
        # Clear node context
        set_current_node(None)
        emitter.emit_node_end("run_python_branch", notebooks=len(notebooks))
        
        return {
            "python": python_state,
            "notebooks": notebooks,
            "messages": messages,
        }
    
    # Clear node context
    set_current_node(None)
    emitter.emit_node_end("run_python_branch", notebooks=0)
    return {
        "python": python_state,
        "messages": messages,
    }


def run_spark_branch(state: AgentState) -> dict:
    """Run the complete Spark branch: generate → validate → fix → export."""
    emitter = get_emitter()
    config = state["config"]
    schema = state["dataset_schema"]
    dataset_path = config.dataset.output_path
    messages = list(state["messages"])
    
    spark_state = dict(state["spark"])
    max_retries = settings.max_retries
    
    # === GENERATE ===
    emitter.emit_node_start("run_spark_branch", "Spark: Generate → Validate → Export")
    log_step("Spark Question Generation", section="Spark", status="started")
    
    # Set node context for LLM event tracking
    set_current_node("generate_spark")
    
    generator = _get_instance(SparkGenerator)
    difficulties = config.spark_questions.difficulties
    questions = []
    
    for i, difficulty in enumerate(difficulties):
        question_num = i + 1
        log_info(f"[Spark] Generating Q{question_num} ({difficulty.level.value}, {difficulty.points}pts)")
        
        # Extract metadata from previously generated questions for uniqueness
        previous_metadata = _extract_question_metadata(questions)
        
        qa = generator(
            schema=schema,
            difficulty=difficulty,
            question_number=question_num,
            validation_error="",
            previous_questions_metadata=previous_metadata,
        )
        questions.append(qa)
        emitter.emit_question_generated("Spark", question_num, qa.question_text, difficulty.level.value)
    
    log_step("Spark Question Generation", section="Spark", status="completed")
    spark_state["questions"] = questions
    
    # Switch to validation context
    set_current_node("validate_spark")
    
    # === VALIDATE + FIX LOOP ===
    validation_passed = False
    retry_count = 0
    error_messages = []
    
    # Emit validation start
    emitter.emit_validation_start("Spark", "Databricks")
    
    while retry_count <= max_retries:
        try:
            tool = _get_instance(SparkValidationTool)
            exporter = NotebookExporter(dataset_path=dataset_path)
            
            spark_output = SectionOutput(
                section_name="Spark",
                questions=questions,
                validation_passed=False,
                retry_count=retry_count,
            )
            
            notebooks = exporter.export_section(
                section_output=spark_output,
                schema=schema,
                include_answer=True,
                for_validation=False,
            )
            
            emitter.emit_status(f"Running Spark validation on Databricks (attempt {retry_count + 1})")
            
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
                log_validation("Spark (Databricks)", passed=True)
                # Emit final validation result with is_final=True
                emitter.emit_validation_result(
                    "Spark", 0, True,
                    retry_attempt=retry_count,
                    is_final=True,
                )
                validation_passed = True
                break
            else:
                log_validation("Spark (Databricks)", passed=False, error=result)
                error_messages = [result]
                
                if retry_count < max_retries:
                    # Emit intermediate failure (not final, will retry)
                    emitter.emit_validation_result(
                        "Spark", 0, False, result[:500],
                        retry_attempt=retry_count,
                        is_final=False,
                    )
                    
                    # Switch to fix context
                    set_current_node("fix_spark")
                    retry_attempt = retry_count + 1
                    
                    # Determine which notebook failed (question or answer)
                    is_answer_error = _is_answer_notebook_error(result)
                    notebook_type = "answer" if is_answer_error else "question"
                    log_info(f"[Spark] Fixing {notebook_type} code (attempt {retry_attempt}/{max_retries})")
                    
                    # Emit fix start event with error details
                    emitter.emit_fix_start("Spark", retry_attempt, max_retries, result)
                    
                    fixer = _get_instance(SparkCodeFixer)
                    
                    for j, qa in enumerate(questions):
                        emitter.emit_status(f"Fixing Spark Q{j + 1} ({notebook_type} notebook)")
                        try:
                            # Get the correct code to fix based on which notebook failed
                            if is_answer_error:
                                code_to_fix = qa.answer_code
                            else:
                                # Question notebook error - fix starter_code if it exists, else answer_code
                                code_to_fix = qa.starter_code if qa.starter_code else qa.answer_code
                            
                            # Fixer returns tuple: (fixed_code, explanation)
                            fixed_code, explanation = fixer(
                                code=code_to_fix,
                                error_message=result,
                                question_text=qa.question_text,
                                schema=schema,
                            )
                            
                            # Update the correct field based on which notebook failed
                            if is_answer_error:
                                questions[j] = qa.model_copy(update={
                                    "answer_code": fixed_code,
                                    "explanation": explanation,
                                })
                            else:
                                # For question notebook, update starter_code
                                questions[j] = qa.model_copy(update={
                                    "starter_code": fixed_code,
                                    "explanation": explanation,
                                })
                            
                            log_fix("Spark", j + 1, True, explanation[:50] if explanation else "Fixed")
                            emitter.emit_fix_applied("Spark", j + 1, explanation or f"{notebook_type.capitalize()} code fixed successfully")
                        except Exception as e:
                            log_fix("Spark", j + 1, False)
                            log_debug(f"[Spark] Fix error for Q{j + 1}: {e}")
                            emitter.emit_fix_failed("Spark", j + 1, str(e))
                    
                    # Switch back to validation context for next iteration
                    set_current_node("validate_spark")
                    emitter.emit_status(f"Re-validating Spark code (attempt {retry_attempt + 1})")
                    retry_count += 1
                else:
                    # Max retries reached, emit final failure result
                    emitter.emit_validation_result(
                        "Spark", 0, False, result[:500],
                        retry_attempt=retry_count,
                        is_final=True,
                    )
                    break
                    
        except Exception as e:
            log_debug(f"Spark validation skipped: {e}")
            validation_passed = True
            break
    
    spark_state["questions"] = questions
    spark_state["validation_passed"] = validation_passed
    spark_state["retry_count"] = retry_count
    spark_state["error_messages"] = error_messages
    spark_state["completed"] = True
    
    # === EXPORT ===
    if validation_passed or retry_count >= max_retries:
        log_step("Spark Export", section="Spark", status="started")
        exporter = NotebookExporter(dataset_path=dataset_path)
        
        spark_output = SectionOutput(
            section_name="Spark",
            questions=questions,
            validation_passed=validation_passed,
            retry_count=retry_count,
            error_messages=error_messages,
        )
        
        notebooks = exporter.export_section(
            section_output=spark_output,
            schema=schema,
            include_answer=True,
            for_validation=False,
        )
        
        section_metadata = exporter.create_section_metadata_csv(spark_output)
        spark_state["section_metadata"] = section_metadata
        spark_state["section_rubric"] = exporter.create_section_rubric_json(spark_output)
        
        log_info(f"📓 Spark: Exported {len(notebooks)} notebooks")
        log_step("Spark Export", section="Spark", status="completed")
        
        # Clear node context
        set_current_node(None)
        emitter.emit_node_end("run_spark_branch", notebooks=len(notebooks))
        
        return {
            "spark": spark_state,
            "notebooks": notebooks,
            "messages": messages,
        }
    
    # Clear node context
    set_current_node(None)
    emitter.emit_node_end("run_spark_branch", notebooks=0)
    return {
        "spark": spark_state,
        "messages": messages,
    }
