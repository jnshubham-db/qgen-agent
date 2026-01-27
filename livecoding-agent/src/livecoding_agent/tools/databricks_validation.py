"""LangChain tools for Databricks job-based validation.

These tools upload notebooks and run them as Databricks jobs to validate
the generated code. Configuration is loaded from tool_config.json.

Supports streaming events for live UI updates.
"""

import base64
import time
from typing import Generator, Optional, Type

from databricks.sdk import WorkspaceClient
from databricks.sdk.service.jobs import RunLifeCycleState, RunResultState
from databricks.sdk.service.workspace import ImportFormat, Language
from langchain_core.tools import BaseTool
from pydantic import BaseModel, Field

from ..config import get_workspace_client
from ..logger import log_debug, log_info, log_warning
from ..streaming import AgentEvent, EventEmitter, get_emitter
from ..tool_config import ToolConfig, get_tool_by_name


class ValidationInput(BaseModel):
    """Input schema for validation tools."""

    notebook_content: str = Field(
        description="The notebook content to validate (Python source with COMMAND markers)"
    )
    answer_notebook_content: Optional[str] = Field(
        default=None,
        description="Optional answer notebook content for dual-task validation",
    )
    timeout_minutes: int = Field(
        default=10,
        description="Maximum time to wait for job completion",
    )
    dataset_path: Optional[str] = Field(
        default=None,
        description="Path to the dataset for the notebook to use",
    )


class DatabricksValidationTool(BaseTool):
    """Base tool for Databricks notebook validation.

    Uploads a notebook to a temporary workspace location,
    updates an existing job to use this notebook, runs the job,
    and returns the results.
    
    Configuration is loaded from tool_config.json.
    """

    name: str = "databricks_validation"
    description: str = "Validate a notebook by running it on Databricks"
    args_schema: Type[BaseModel] = ValidationInput

    tool_name: str = ""  # Must match tool_name in tool_config.json
    
    _client: Optional[WorkspaceClient] = None
    _tool_config: Optional[ToolConfig] = None

    @property
    def client(self) -> WorkspaceClient:
        """Get the Databricks WorkspaceClient."""
        if self._client is None:
            self._client = get_workspace_client()
        return self._client

    def _get_workspace_host(self) -> str:
        """Get the Databricks workspace host URL.
        
        Returns:
            The workspace host URL (e.g., 'https://my-workspace.cloud.databricks.com')
        """
        # The WorkspaceClient has the host in its config
        config = self.client.config
        host = config.host
        # Ensure host doesn't have trailing slash
        return host.rstrip("/") if host else ""

    def _build_run_url(self, job_id: int, run_id: int) -> str:
        """Build the full URL to a job run in the Databricks workspace.
        
        Args:
            job_id: The Databricks job ID
            run_id: The Databricks job run ID
            
        Returns:
            Full URL to the job run (e.g., 'https://workspace.cloud.databricks.com/#job/123/run/456')
        """
        host = self._get_workspace_host()
        if host:
            return f"{host}/#job/{job_id}/run/{run_id}"
        return ""

    @property
    def tool_config(self) -> ToolConfig:
        """Get the tool configuration from tool_config.json."""
        if self._tool_config is None:
            config = get_tool_by_name(self.tool_name)
            if config is None:
                raise ValueError(f"Tool '{self.tool_name}' not found in tool_config.json")
            self._tool_config = config
        return self._tool_config

    def _upload_notebook(self, content: str, name: str) -> str:
        """Upload notebook content to workspace.

        Args:
            content: Notebook content (Python source)
            name: Name for the notebook

        Returns:
            Workspace path to the notebook
        """
        workspace_path = self.tool_config.notebook_path.rstrip("/")
        notebook_path = f"{workspace_path}/{name}"

        # Encode content as base64
        content_bytes = content.encode("utf-8")
        content_b64 = base64.b64encode(content_bytes).decode("utf-8")

        # Create workspace directory if needed
        try:
            self.client.workspace.mkdirs(workspace_path)
        except Exception:
            pass  # Directory may already exist

        # Import the notebook
        self.client.workspace.import_(
            path=notebook_path,
            format=ImportFormat.SOURCE,
            language=Language.PYTHON,
            content=content_b64,
            overwrite=True,
        )

        log_debug(f"Uploaded notebook to: {notebook_path}")
        return notebook_path

    def _find_job(self) -> Optional[int]:
        """Find the validation job by name.

        Returns:
            Job ID if found, None otherwise
        """
        job_name = self.tool_config.job_name
        jobs = self.client.jobs.list(name=job_name)
        for job in jobs:
            if job.settings and job.settings.name == job_name:
                return job.job_id
        return None

    def _update_job_notebook(
        self,
        job_id: int,
        notebook_path: str,
        answer_notebook_path: Optional[str] = None,
    ) -> None:
        """Update job to use different notebook(s).

        For SQL/Python/Spark, the job should have two tasks:
        - Task 1: Question notebook (task_key from config)
        - Task 2: Answer notebook (task_key + "_answer")

        If the answer task doesn't exist, it will be added dynamically.

        Args:
            job_id: ID of the job to update
            notebook_path: Path to the question notebook
            answer_notebook_path: Optional path to the answer notebook
        """
        from databricks.sdk.service.jobs import NotebookTask, Task
        
        job = self.client.jobs.get(job_id)
        task_key = self.tool_config.job_task_key
        answer_task_key = f"{task_key}_answer"

        question_task_found = False
        answer_task_found = False

        # Find and update existing tasks
        for task in job.settings.tasks:
            if task.task_key == task_key:
                if task.notebook_task:
                    task.notebook_task.notebook_path = notebook_path
                question_task_found = True
            elif task.task_key == answer_task_key:
                if task.notebook_task and answer_notebook_path:
                    task.notebook_task.notebook_path = answer_notebook_path
                answer_task_found = True

        # Add answer task if it doesn't exist and we have an answer notebook
        if answer_notebook_path and not answer_task_found:
            log_debug(f"Adding answer task {answer_task_key} to job {job_id}")
            # Create a new task for the answer notebook
            answer_task = Task(
                task_key=answer_task_key,
                notebook_task=NotebookTask(
                    notebook_path=answer_notebook_path,
                    source="WORKSPACE",
                ),
                environment_key="Default",
            )
            job.settings.tasks.append(answer_task)

        # Update the job
        self.client.jobs.update(
            job_id=job_id,
            new_settings=job.settings,
        )
        
        if answer_notebook_path:
            log_debug(f"Updated job {job_id} with question: {notebook_path}, answer: {answer_notebook_path}")
        else:
            log_debug(f"Updated job {job_id} to use notebook: {notebook_path}")

    def _get_failed_task_outputs(self, job_run_id: int) -> list[dict]:
        """Get detailed error output from failed tasks in a multi-task job.

        For multi-task jobs, the Jobs API returns output only for the task run ID,
        not the job run ID. This method fetches outputs per task run to get
        the actual error, error_trace, and notebook output.

        Args:
            job_run_id: The job run ID

        Returns:
            List of dicts with task error details including:
            - task_key: Name of the failed task
            - task_run_id: The task's run ID
            - result_state: The task's result state
            - state_message: High-level state message
            - error: Short error message from task output
            - error_trace: Full stack trace when available
            - notebook_result: Notebook output result if available
            - task_run_page_url: URL to the task run page
        """
        # Get the multi-task job run with task details
        run = self.client.jobs.get_run(run_id=job_run_id, include_history=True)

        results = []
        for task in run.tasks or []:
            state = task.state
            if not state:
                continue

            # Identify failed tasks (FAILED or TERMINATED with a message)
            is_failed = (
                state.result_state == RunResultState.FAILED or
                (state.life_cycle_state == RunLifeCycleState.TERMINATED and state.state_message)
            )
            if not is_failed:
                continue

            # IMPORTANT: Get output with the TASK run_id, not the JOB run_id
            try:
                output = self.client.jobs.get_run_output(run_id=task.run_id)
                
                results.append({
                    "task_key": task.task_key,
                    "task_run_id": task.run_id,
                    "result_state": str(state.result_state) if state.result_state else None,
                    "state_message": state.state_message,
                    "error": output.error,  # Short error message
                    "error_trace": output.error_trace,  # Stack trace when available
                    "notebook_result": (
                        output.notebook_output.result
                        if getattr(output, "notebook_output", None) else None
                    ),
                    "task_run_page_url": output.metadata.run_page_url if output.metadata else None,
                })
            except Exception as e:
                # If we can't get task output, still record what we know
                log_warning(f"Failed to get output for task {task.task_key}: {e}")
                results.append({
                    "task_key": task.task_key,
                    "task_run_id": task.run_id,
                    "result_state": str(state.result_state) if state.result_state else None,
                    "state_message": state.state_message,
                    "error": state.state_message,
                    "error_trace": None,
                    "notebook_result": None,
                    "task_run_page_url": None,
                })

        return results

    def _format_error_message(self, failed_tasks: list[dict]) -> str:
        """Format failed task outputs into a detailed error message for LLM.

        Args:
            failed_tasks: List of failed task dicts from _get_failed_task_outputs

        Returns:
            Formatted error message with full error details and stack traces
        """
        if not failed_tasks:
            return "Job failed with no task-level error details available"

        error_parts = []
        for task in failed_tasks:
            task_key = task.get("task_key", "unknown")
            error = task.get("error") or task.get("state_message") or "No error message"
            error_trace = task.get("error_trace")
            notebook_result = task.get("notebook_result")

            parts = [f"Task '{task_key}' failed:"]
            parts.append(f"  Error: {error}")
            
            if error_trace:
                # Include the full stack trace for LLM to analyze
                parts.append(f"  Stack trace:\n{error_trace}")
            
            if notebook_result:
                parts.append(f"  Notebook output: {notebook_result}")

            error_parts.append("\n".join(parts))

        return "\n\n".join(error_parts)

    def _run_job_and_wait(
        self,
        job_id: int,
        timeout_minutes: int = 10,
        dataset_path: Optional[str] = None,
    ) -> tuple[bool, str]:
        """Run a job and wait for completion.

        Args:
            job_id: ID of the job to run
            timeout_minutes: Maximum wait time
            dataset_path: Optional path to pass as notebook parameter

        Returns:
            Tuple of (success, output_message)
        """
        # Get event emitter for streaming
        emitter = get_emitter()
        
        # Start the job run with optional dataset_path parameter
        notebook_params = {"dataset_path": dataset_path} if dataset_path else None
        run = self.client.jobs.run_now(
            job_id=job_id,
            notebook_params=notebook_params,
        )
        run_id = run.run_id
        log_info(f"Started job run: {run_id}")
        
        # Build the full run URL for the Databricks workspace
        run_url = self._build_run_url(job_id, run_id)
        if run_url:
            log_info(f"Job run URL: {run_url}")
        
        # Emit tool call event with run URL
        emitter.emit_tool_call(
            self.tool_name,
            job_id=job_id,
            parameters=notebook_params,
            run_url=run_url,
        )

        # Wait for completion
        start_time = time.time()
        timeout_seconds = timeout_minutes * 60
        last_status = None

        while True:
            run_status = self.client.jobs.get_run(run_id=run_id)
            current_status = str(run_status.state.life_cycle_state)
            
            # Emit status update if changed (include run_url for easy access)
            if current_status != last_status:
                emitter.emit_tool_running(
                    self.tool_name,
                    run_id=run_id,
                    status=current_status,
                    run_url=run_url,
                )
                last_status = current_status

            if run_status.state.life_cycle_state in [
                RunLifeCycleState.TERMINATED,
                RunLifeCycleState.SKIPPED,
                RunLifeCycleState.INTERNAL_ERROR,
            ]:
                break

            if time.time() - start_time > timeout_seconds:
                # Cancel the run
                self.client.jobs.cancel_run(run_id=run_id)
                log_warning(f"Job timed out after {timeout_minutes} minutes")
                emitter.emit_tool_error(
                    self.tool_name,
                    f"Job timed out after {timeout_minutes} minutes",
                    run_url=run_url,
                )
                return False, f"Job timed out after {timeout_minutes} minutes"

            time.sleep(5)

        # Check result
        if run_status.state.result_state == RunResultState.SUCCESS:
            emitter.emit_tool_result(
                self.tool_name,
                success=True,
                output="Job completed successfully",
                run_id=run_id,
                run_url=run_url,
            )
            return True, "Job completed successfully"
        else:
            # For failed jobs, get detailed error output from each failed task
            # This is critical for multi-task jobs where we need per-task error details
            failed_tasks = self._get_failed_task_outputs(run_id)
            
            if failed_tasks:
                # Format detailed error message with stack traces for LLM
                error_msg = self._format_error_message(failed_tasks)
                log_debug(f"Failed tasks ({len(failed_tasks)}): {[t['task_key'] for t in failed_tasks]}")
            else:
                # Fallback to high-level state message if no task-level details
                error_msg = run_status.state.state_message or "Job failed"
            
            emitter.emit_tool_result(
                self.tool_name,
                success=False,
                output=error_msg,
                run_id=run_id,
                run_url=run_url,
            )
            return False, error_msg

    def _run(
        self,
        notebook_content: str,
        timeout_minutes: int = 10,
        dataset_path: Optional[str] = None,
        answer_notebook_content: Optional[str] = None,
    ) -> str:
        """Run the validation.

        For SQL/Python/Spark sections, this validates both question and answer notebooks
        if answer_notebook_content is provided. The job should have two tasks per CUJ:
        - Task 1: Question notebook validation
        - Task 2: Answer notebook validation

        Args:
            notebook_content: Question notebook content to validate
            timeout_minutes: Maximum wait time
            dataset_path: Path to dataset for notebook to use
            answer_notebook_content: Optional answer notebook content for dual-task validation

        Returns:
            Validation result message
        """
        try:
            timestamp = int(time.time())
            
            # Upload question notebook
            notebook_name = f"validation_{self.tool_name}_question_{timestamp}"
            notebook_path = self._upload_notebook(notebook_content, notebook_name)

            # Upload answer notebook if provided
            answer_notebook_path = None
            if answer_notebook_content:
                answer_notebook_name = f"validation_{self.tool_name}_answer_{timestamp}"
                answer_notebook_path = self._upload_notebook(answer_notebook_content, answer_notebook_name)

            # Find the job
            job_id = self._find_job()
            if job_id is None:
                return (
                    f"ERROR: Job '{self.tool_config.job_name}' not found. "
                    "Run 'livecoding configure' to create validation jobs."
                )

            # Update job with new notebook(s)
            self._update_job_notebook(job_id, notebook_path, answer_notebook_path)

            # Run and wait (pass dataset_path as parameter)
            success, message = self._run_job_and_wait(job_id, timeout_minutes, dataset_path)

            if success:
                return f"PASSED: {message}"
            else:
                return f"FAILED: {message}"

        except Exception as e:
            log_warning(f"Validation error: {e}")
            return f"ERROR: {str(e)}"


class DatasetValidationTool(DatabricksValidationTool):
    """Tool for validating and generating dataset notebooks."""
    name: str = "dataset_validation"
    description: str = "Validate and generate dataset by running the notebook on Databricks"
    tool_name: str = "dataset_validation"


class SQLValidationTool(DatabricksValidationTool):
    """Tool for validating SQL notebooks."""
    name: str = "sql_validation"
    description: str = "Validate a SQL notebook by running it on Databricks"
    tool_name: str = "sql_validation"


class PythonValidationTool(DatabricksValidationTool):
    """Tool for validating Python notebooks."""
    name: str = "python_validation"
    description: str = "Validate a Python notebook by running it on Databricks"
    tool_name: str = "python_validation"


class SparkValidationTool(DatabricksValidationTool):
    """Tool for validating Spark optimization notebooks."""
    name: str = "spark_validation"
    description: str = "Validate a Spark optimization notebook by running it on Databricks"
    tool_name: str = "spark_validation"


def get_validation_tools() -> list[BaseTool]:
    """Get all validation tools."""
    return [
        DatasetValidationTool(),
        SQLValidationTool(),
        PythonValidationTool(),
        SparkValidationTool(),
    ]
