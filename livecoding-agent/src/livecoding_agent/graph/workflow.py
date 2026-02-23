"""LangGraph workflow definition for the agent.

Implements TRUE PARALLEL execution for SQL, Python, and Spark branches.

## Parallel Execution Model

Each branch (SQL, Python, Spark) runs as a SINGLE COMBINED NODE:
- All generation, validation, fixing, and export happens in one node
- Branches truly run independently - if Python finishes first, it's done
- No waiting between steps within a branch

## Execution Flow

Dataset Phase (sequential):
    generate_dataset → validate_dataset → [fix_dataset retry loop] → FAN-OUT

Per-Branch (single combined node, runs in parallel):
    run_sql_branch    ─► (generate → validate → fix → export) ──┐
    run_python_branch ─► (generate → validate → fix → export) ──┼─► consolidate ─► finalize
    run_spark_branch  ─► (generate → validate → fix → export) ──┘

                         (TRUE PARALLEL EXECUTION)
                    ┌─► run_sql_branch ────────────────────────┐
                    │   (generate+validate+fix+export in one)   │
dataset ─► validate ┼─► run_python_branch ─────────────────────┼─► consolidate ─► finalize
                    │   (generate+validate+fix+export in one)   │
                    └─► run_spark_branch ──────────────────────┘
                        (generate+validate+fix+export in one)

Key Benefits:
- Each branch completes independently without blocking others
- If Python is faster, it finishes and waits at consolidate
- Consolidate just merges metadata CSVs (notebooks already exported)
"""

from pathlib import Path

from langgraph.graph import END, StateGraph

from ..config import configure_dspy
from ..models import (
    AgentConfig,
    AgentOutput,
    DatasetSchema,
    SectionOutput,
    TableSchema,
)
from ..notebook import NotebookExporter
from .nodes import (
    consolidate,
    export_notebooks,
    fix_dataset,
    generate_dataset,
    run_python_branch,
    run_spark_branch,
    run_sql_branch,
    should_retry_dataset,
    validate_dataset,
)
from .state import AgentState, create_initial_state


def _fail_workflow(state: AgentState) -> dict:
    """Node that marks the workflow as failed.
    
    Called when dataset validation fails after max retries.
    """
    from ..streaming import get_emitter
    from ..config import settings
    from ..logger import log_error
    
    emitter = get_emitter()
    error_message = state.get("dataset_error", f"Dataset validation failed after {settings.max_retries} retries")
    retry_count = state.get("dataset_retry_count", 0)
    
    # Emit events so UI knows the workflow has failed
    emitter.emit_node_start("fail", "Workflow failed - dataset validation exhausted all retries")
    log_error(f"[Workflow] Failed: {error_message}")
    emitter.emit_workflow_error(f"Dataset validation failed after {retry_count} attempts: {error_message[:200]}")
    emitter.emit_node_end("fail", success=False, error=error_message)
    
    return {
        "success": False,
        "error": error_message,
    }


def create_workflow() -> StateGraph:
    """Create the LangGraph workflow with parallel execution and validation pipeline.

    The workflow follows this structure:
    1. Generate dataset schema (sequential - runs first)
    2. FAN-OUT: Start SQL, Python, Spark branches in parallel
       - Each branch: Generate → Pre-validate (DSPy) → Databricks validate → Fix → Retry
    3. FAN-IN: Consolidate waits for all branches
    4. Export notebooks (sequential - runs last)

    Validation Pipeline per branch:
    - Pre-validation: DSPy LLM checks syntax and logic
    - Databricks validation: Runs notebook on Databricks job
    - Fix: DSPy LLM attempts to fix code based on errors
    - Retry: Up to 3 attempts

    Returns:
        StateGraph ready for compilation
    """
    workflow = StateGraph(AgentState)

    # ==========================================================================
    # ADD NODES
    # ==========================================================================

    # Dataset nodes (generate → validate → fix → retry up to 3x → then fan-out)
    workflow.add_node("generate_dataset", generate_dataset)
    workflow.add_node("validate_dataset", validate_dataset)
    workflow.add_node("fix_dataset", fix_dataset)
    workflow.add_node("fail", _fail_workflow)

    # Combined branch nodes (each handles full pipeline: generate → validate → fix → export)
    workflow.add_node("run_sql_branch", run_sql_branch)
    workflow.add_node("run_python_branch", run_python_branch)
    workflow.add_node("run_spark_branch", run_spark_branch)

    # Consolidation node (fan-in - merges metadata CSVs)
    workflow.add_node("consolidate", consolidate)

    # Final export node (adds dataset notebook)
    workflow.add_node("export_notebooks", export_notebooks)

    # ==========================================================================
    # SET ENTRY POINT
    # ==========================================================================

    workflow.set_entry_point("generate_dataset")

    # ==========================================================================
    # DATASET: generate → validate → fix (retry up to 3x) → then fan-out
    # Dataset must be generated on Databricks before parallel branches start
    # ==========================================================================

    workflow.add_edge("generate_dataset", "validate_dataset")
    
    # After validation, check if passed or need retry
    # For parallel fan-out, we return a list of targets
    workflow.add_conditional_edges(
        "validate_dataset",
        should_retry_dataset,
        {
            "fix_dataset": "fix_dataset",   # Failed → fix and retry
            "run_sql_branch": "run_sql_branch", # Passed → start SQL
            "run_python_branch": "run_python_branch", # Passed → start Python  
            "run_spark_branch": "run_spark_branch",   # Passed → start Spark
            "fail": "fail",                 # Max retries → fail workflow
        },
    )
    
    # Fix leads back to validate for retry
    workflow.add_edge("fix_dataset", "validate_dataset")
    
    # Fail node leads to END
    workflow.add_edge("fail", END)

    # ==========================================================================
    # PARALLEL BRANCHES: Each branch handles full pipeline internally
    # ==========================================================================

    # Each combined branch node goes directly to consolidate
    workflow.add_edge("run_sql_branch", "consolidate")
    workflow.add_edge("run_python_branch", "consolidate")
    workflow.add_edge("run_spark_branch", "consolidate")

    # ==========================================================================
    # FAN-IN: Consolidate waits for all branches, then exports
    # ==========================================================================

    # LangGraph automatically waits for all incoming edges before executing
    workflow.add_edge("consolidate", "export_notebooks")
    workflow.add_edge("export_notebooks", END)

    return workflow


def compile_workflow():
    """Compile the workflow for execution.

    Returns:
        Compiled graph ready to invoke
    """
    workflow = create_workflow()
    return workflow.compile()


def _build_output(
    final_state: dict,
    output_dir: str,
    output_dir_databricks: str = "",
) -> AgentOutput:
    """Build AgentOutput from final workflow state.
    
    Per CUJ: Writes notebooks to domain-specific folder with metadata CSV.
    Optionally uploads notebooks to Databricks workspace.
    
    Args:
        final_state: Final state from the workflow
        output_dir: Local directory to write notebooks
        output_dir_databricks: Databricks workspace path to upload notebooks (optional)
        
    Returns:
        AgentOutput with all generated content
    """
    from ..logger import log_info
    
    default_schema = DatasetSchema(
        tables=[TableSchema(
            table_name="unknown",
            columns=[],
            row_count=0,
            description="",
        )],
        relationships=[],
        domain="unknown",
        problem_statement="",
    )

    # Get schema and domain for folder organization
    schema = final_state["dataset_schema"] or default_schema
    domain = schema.domain or "default"
    
    # Get metadata CSV and rubric JSON from state
    metadata_csv = final_state.get("metadata_csv", "")
    rubric_json = final_state.get("rubric_json", "")

    # Write notebooks to disk with domain folder, metadata CSV, and rubric JSON
    exporter = NotebookExporter(output_dir=Path(output_dir))
    if final_state["notebooks"]:
        exporter.write_notebooks(
            final_state["notebooks"],
            domain=domain,
            metadata_csv=metadata_csv,
            rubric_json=rubric_json,
        )
        
        # Upload to Databricks workspace if path is configured
        if output_dir_databricks:
            log_info(f"📤 Uploading notebooks to Databricks workspace: {output_dir_databricks}")
            try:
                exporter.upload_to_databricks(
                    notebooks=final_state["notebooks"],
                    databricks_path=output_dir_databricks,
                    domain=domain,
                    metadata_csv=metadata_csv,
                    rubric_json=rubric_json,
                )
            except Exception as e:
                log_info(f"⚠️ Failed to upload to Databricks: {e}")

    def section_output(name: str) -> SectionOutput:
        section = final_state[name.lower()]
        return SectionOutput(
            section_name=name,
            questions=section["questions"],
            validation_passed=section["validation_passed"],
            retry_count=section["retry_count"],
            error_messages=[e for e in section["error_messages"] if e],
        )

    # Calculate success based on section validation states
    # This is more reliable than relying on the merged state.success field
    # because LangGraph's state merging with parallel branches can be complex
    sql_output = section_output("SQL")
    python_output = section_output("Python")
    spark_output = section_output("Spark")
    
    # Success = all sections passed validation (including after retries)
    all_passed = (
        sql_output.validation_passed and
        python_output.validation_passed and
        spark_output.validation_passed
    )

    return AgentOutput(
        dataset_schema=schema,
        dataset_notebook=final_state["dataset_notebook"] or (final_state["notebooks"][0] if final_state["notebooks"] else None),
        sql_output=sql_output,
        python_output=python_output,
        spark_output=spark_output,
        notebooks=final_state["notebooks"],
        success=all_passed,  # Use calculated success instead of state["success"]
    )


def run_agent(
    config: AgentConfig,
    output_dir: str = "./output",
    output_dir_databricks: str = "",
) -> AgentOutput:
    """Run the agent with the given configuration.

    This is the main entry point for executing the agent workflow.
    SQL, Python, and Spark sections run in PARALLEL for faster execution.

    Args:
        config: Configuration for the agent
        output_dir: Local directory to write notebooks
        output_dir_databricks: Databricks workspace path to upload notebooks (optional)

    Returns:
        AgentOutput with all generated content
    """
    configure_dspy()
    initial_state = create_initial_state(config)
    app = compile_workflow()
    
    # Run the workflow (MLflow tracing removed - use WebSocket streaming for observability)
    final_state = app.invoke(initial_state)
    
    return _build_output(final_state, output_dir, output_dir_databricks)


async def run_agent_async(
    config: AgentConfig,
    output_dir: str = "./output",
    output_dir_databricks: str = "",
) -> AgentOutput:
    """Run the agent asynchronously.

    SQL, Python, and Spark sections run in PARALLEL for faster execution.

    Args:
        config: Configuration for the agent
        output_dir: Local directory to write notebooks
        output_dir_databricks: Databricks workspace path to upload notebooks (optional)

    Returns:
        AgentOutput with all generated content
    """
    configure_dspy()
    initial_state = create_initial_state(config)
    app = compile_workflow()
    
    # Run the workflow (MLflow tracing removed - use WebSocket streaming for observability)
    final_state = await app.ainvoke(initial_state)
    
    return _build_output(final_state, output_dir, output_dir_databricks)
