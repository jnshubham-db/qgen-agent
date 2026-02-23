"""Tool configuration loader and workspace setup.

Loads tool configurations from tool_config.json (if present) or uses
built-in defaults. Provides functions to set up the Databricks workspace
with validation jobs, Unity Catalog resources, and volumes for dataset storage.

The tool_config.json file is OPTIONAL - the agent works out of the box
with sensible defaults. Run 'livecoding configure' to customize paths
and create Databricks resources.
"""

import base64
import json
import os
from pathlib import Path
from typing import Optional

from databricks.sdk import WorkspaceClient
from databricks.sdk.service.catalog import VolumeType
from databricks.sdk.service.jobs import JobSettings
from databricks.sdk.service.workspace import ImportFormat, Language
from pydantic import BaseModel, Field
from typing import Callable

from .config import get_workspace_client
from .logger import log_debug, log_info, log_warning


# =============================================================================
# Progress Callback Type
# =============================================================================

# Callback signature: (resource_id: str, status: str, message: str) -> None
ProgressCallback = Optional[Callable[[str, str, str], None]]


# =============================================================================
# Default Configuration Values
# =============================================================================

# Unity Catalog defaults
DEFAULT_CATALOG = "livecoding_agent"
DEFAULT_SCHEMA = "livecoding_agent"
DEFAULT_VOLUME = "qgen_data"

# Workspace defaults
DEFAULT_WORKSPACE_BASE_PATH = "/Workspace/app/QgenAgent"

# Derived paths (computed from base paths)
DEFAULT_VOLUME_BASE_PATH = f"/Volumes/{DEFAULT_CATALOG}/{DEFAULT_SCHEMA}/{DEFAULT_VOLUME}"
DEFAULT_DATASET_PATH = f"{DEFAULT_VOLUME_BASE_PATH}/datasets"
DEFAULT_HISTORY_PATH = f"{DEFAULT_VOLUME_BASE_PATH}/history"
DEFAULT_OUTPUT_PATH = f"{DEFAULT_WORKSPACE_BASE_PATH}/code"
DEFAULT_VALIDATION_PATH = f"{DEFAULT_WORKSPACE_BASE_PATH}/validation"


# =============================================================================
# Pydantic Models
# =============================================================================

class ToolConfig(BaseModel):
    """Configuration for a validation tool."""
    tool_name: str
    tool_description: str
    notebook_path: str
    notebook_name: str
    job_name: str
    job_task_key: str


class ToolsConfiguration(BaseModel):
    """Container for all tool configurations with path settings."""
    # Base paths
    volume_base_path: str = Field(default=DEFAULT_VOLUME_BASE_PATH)
    workspace_base_path: str = Field(default=DEFAULT_WORKSPACE_BASE_PATH)
    
    # Derived paths (can be overridden)
    dataset_output_path: str = Field(default=DEFAULT_DATASET_PATH)
    history_path: str = Field(default=DEFAULT_HISTORY_PATH)
    output_path: str = Field(default=DEFAULT_OUTPUT_PATH)
    validation_path: str = Field(default=DEFAULT_VALIDATION_PATH)
    
    # Tool configurations
    tools: list[ToolConfig] = Field(default_factory=list)


# =============================================================================
# Default Tool Definitions
# =============================================================================

def _get_default_tools(validation_path: str = DEFAULT_VALIDATION_PATH) -> list[ToolConfig]:
    """Get the default validation tool configurations.
    
    Args:
        validation_path: Path where validation notebooks will be stored
        
    Returns:
        List of default ToolConfig objects
    """
    # Use display names for proper capitalization (SQL, not Sql)
    tool_types = [
        ("dataset", "Dataset", "Validate and generate the dataset notebook - creates CSV files at the configured path"),
        ("sql", "SQL", "Validate SQL question and answer notebooks - runs both notebooks to verify SQL queries execute correctly"),
        ("python", "Python", "Validate Python question and answer notebooks - runs both notebooks to verify Python code executes correctly"),
        ("spark", "Spark", "Validate Spark optimization question and answer notebooks - runs both notebooks to verify PySpark code executes correctly"),
    ]
    
    return [
        ToolConfig(
            tool_name=f"{tool_type}_validation",
            tool_description=description,
            notebook_path=f"{validation_path}/",
            notebook_name=f"{tool_type}_validation.py",
            job_name=f"[LCA]{display_name}_Validation_Job",
            job_task_key=f"{tool_type}_validation_task",
        )
        for tool_type, display_name, description in tool_types
    ]


def _get_default_config() -> ToolsConfiguration:
    """Get the default configuration with all paths and tools.
    
    Returns:
        ToolsConfiguration with sensible defaults
    """
    return ToolsConfiguration(
        volume_base_path=DEFAULT_VOLUME_BASE_PATH,
        workspace_base_path=DEFAULT_WORKSPACE_BASE_PATH,
        dataset_output_path=DEFAULT_DATASET_PATH,
        history_path=DEFAULT_HISTORY_PATH,
        output_path=DEFAULT_OUTPUT_PATH,
        validation_path=DEFAULT_VALIDATION_PATH,
        tools=_get_default_tools(DEFAULT_VALIDATION_PATH),
    )


# =============================================================================
# Configuration Loading
# =============================================================================

# Cache for loaded configuration
_config_cache: Optional[ToolsConfiguration] = None


def _find_config_file() -> Optional[Path]:
    """Find the tool_config.json file if it exists.
    
    Searches in order:
    1. Current working directory
    2. Project root (livecoding-agent/)
    3. Package directory
    4. UC Volume path (for serverless model serving)
    5. MLflow artifacts directory (if set via environment)
    
    Returns:
        Path to config file if found, None otherwise
    """
    search_paths = [
        Path.cwd() / "tool_config.json",
        Path(__file__).parent.parent.parent / "tool_config.json",
        Path(__file__).parent / "tool_config.json",
    ]
    
    # Add UC Volume paths for serverless environment
    # These paths are mounted in Databricks serverless containers
    uc_volume_paths = [
        Path("/Volumes/livecoding_agent/livecoding_agent/qgen_data/config/tool_config.json"),
        Path("/Volumes/livecoding_agent/livecoding_agent/datasets/config/tool_config.json"),
        Path("/Volumes/livecoding_agent/livecoding_agent/artifacts/config/tool_config.json"),
    ]
    search_paths.extend(uc_volume_paths)
    
    # Add MLflow artifacts path if available
    mlflow_artifacts = os.environ.get("MLFLOW_MODEL_ARTIFACTS_PATH")
    if mlflow_artifacts:
        search_paths.append(Path(mlflow_artifacts) / "tool_config.json")
    
    for path in search_paths:
        if path.exists():
            return path
    
    return None  # No config file found, will use defaults


def load_tool_config() -> ToolsConfiguration:
    """Load tool configuration from tool_config.json or use defaults.
    
    If tool_config.json exists, loads configuration from it.
    Otherwise, returns sensible defaults that work out of the box.
    
    Returns:
        ToolsConfiguration with all tool configs and paths
    """
    global _config_cache
    
    if _config_cache is not None:
        return _config_cache
    
    config_path = _find_config_file()
    
    if config_path is not None:
        # Load from file
        log_debug(f"Loading tool config from: {config_path}")
        with open(config_path) as f:
            data = json.load(f)
        
        # If tools are not in the file, use defaults
        if "tools" not in data or not data["tools"]:
            validation_path = data.get("validation_path", DEFAULT_VALIDATION_PATH)
            data["tools"] = [t.model_dump() for t in _get_default_tools(validation_path)]
        
        _config_cache = ToolsConfiguration(**data)
    else:
        # Use defaults
        log_debug("No tool_config.json found, using built-in defaults")
        _config_cache = _get_default_config()
    
    return _config_cache


def clear_config_cache() -> None:
    """Clear the configuration cache.
    
    Call this after modifying tool_config.json to reload on next access.
    """
    global _config_cache
    _config_cache = None


def get_tool_by_name(tool_name: str) -> Optional[ToolConfig]:
    """Get a specific tool configuration by name.
    
    Args:
        tool_name: Name of the tool (e.g., 'sql_validation')
        
    Returns:
        ToolConfig if found, None otherwise
    """
    config = load_tool_config()
    for tool in config.tools:
        if tool.tool_name == tool_name:
            return tool
    return None


def create_sample_validation_notebook(tool_name: str) -> str:
    """Create a sample validation notebook content.
    
    Args:
        tool_name: Name of the tool
        
    Returns:
        Notebook content as string
    """
    return f'''# Databricks notebook source
# MAGIC %md
# MAGIC # {tool_name.replace('_', ' ').title()}
# MAGIC 
# MAGIC This is a placeholder notebook for {tool_name}.
# MAGIC It will be replaced with actual validation code during agent execution.

# COMMAND ----------

# Placeholder - this notebook will be replaced during validation runs
print("Validation notebook placeholder for {tool_name}")
print("SUCCESS")
'''


def setup_workspace_folder(client: WorkspaceClient, folder_path: str) -> None:
    """Create the workspace folder if it doesn't exist.
    
    Args:
        client: WorkspaceClient instance
        folder_path: Path to create
    """
    try:
        client.workspace.mkdirs(folder_path)
        log_info(f"✅ Created workspace folder: {folder_path}")
    except Exception as e:
        if "already exists" in str(e).lower():
            log_info(f"📁 Workspace folder already exists: {folder_path}")
        else:
            raise


def upload_notebook(
    client: WorkspaceClient,
    folder_path: str,
    notebook_name: str,
    content: str,
) -> str:
    """Upload a notebook to the workspace.
    
    Args:
        client: WorkspaceClient instance
        folder_path: Folder path in workspace
        notebook_name: Name of the notebook
        content: Notebook content
        
    Returns:
        Full path to the uploaded notebook
    """
    # Remove .py extension if present for workspace path
    if notebook_name.endswith(".py"):
        notebook_name = notebook_name[:-3]
    
    notebook_path = f"{folder_path.rstrip('/')}/{notebook_name}"
    
    # Encode content as base64
    content_bytes = content.encode("utf-8")
    content_b64 = base64.b64encode(content_bytes).decode("utf-8")
    
    # Import the notebook
    client.workspace.import_(
        path=notebook_path,
        format=ImportFormat.SOURCE,
        language=Language.PYTHON,
        content=content_b64,
        overwrite=True,
    )
    
    log_info(f"✅ Uploaded notebook: {notebook_path}")
    return notebook_path


def create_validation_job(
    client: WorkspaceClient,
    tool: ToolConfig,
    notebook_path: str,
) -> int:
    """Create a validation job in Databricks.
    
    For SQL/Python/Spark validation, creates TWO tasks per CUJ:
    - Task 1: Question notebook validation (task_key from config)
    - Task 2: Answer notebook validation (task_key + "_answer")
    
    For dataset validation, creates only one task.
    
    Args:
        client: WorkspaceClient instance
        tool: Tool configuration
        notebook_path: Path to the notebook in workspace
        
    Returns:
        Job ID of the created job
    """
    # Determine if this is a dual-task job (SQL, Python, Spark) or single-task (dataset)
    is_dual_task = tool.tool_name in ["sql_validation", "python_validation", "spark_validation"]
    
    if is_dual_task:
        # Create two tasks: question and answer notebook validation
        answer_task_key = f"{tool.job_task_key}_answer"
        tasks = [
            {
                "task_key": tool.job_task_key,
                "notebook_task": {
                    "notebook_path": notebook_path,
                    "source": "WORKSPACE",
                },
                "environment_key": "Default",
            },
            {
                "task_key": answer_task_key,
                "notebook_task": {
                    "notebook_path": notebook_path,  # Will be updated during validation run
                    "source": "WORKSPACE",
                },
                "environment_key": "Default",
            },
        ]
        log_debug(f"Creating dual-task job for {tool.tool_name}: {tool.job_task_key}, {answer_task_key}")
    else:
        # Single task for dataset validation
        tasks = [
            {
                "task_key": tool.job_task_key,
                "notebook_task": {
                    "notebook_path": notebook_path,
                    "source": "WORKSPACE",
                },
                "environment_key": "Default",
            },
        ]
    
    job_settings = JobSettings.from_dict({
        "name": tool.job_name,
        "tasks": tasks,
        "queue": {
            "enabled": True,
        },
        "environments": [
            {
                "environment_key": "Default",
                "spec": {
                    "environment_version": "4",
                },
            },
        ],
        "performance_target": "PERFORMANCE_OPTIMIZED",
    })
    
    # Check if job already exists
    existing_jobs = list(client.jobs.list(name=tool.job_name))
    for job in existing_jobs:
        if job.settings and job.settings.name == tool.job_name:
            # Update existing job
            log_info(f"🔄 Updating existing job: {tool.job_name} (ID: {job.job_id})")
            client.jobs.reset(job_id=job.job_id, new_settings=job_settings)
            return job.job_id
    
    # Create new job
    result = client.jobs.create(**job_settings.as_shallow_dict())
    log_info(f"✅ Created job: {tool.job_name} (ID: {result.job_id})")
    return result.job_id


def setup_unity_catalog(
    client: WorkspaceClient,
    catalog: str = DEFAULT_CATALOG,
    schema: str = DEFAULT_SCHEMA,
    volume: str = DEFAULT_VOLUME,
    progress_callback: ProgressCallback = None,
) -> str:
    """Set up Unity Catalog resources for dataset storage.
    
    Creates:
    1. Catalog (if not exists)
    2. Schema (if not exists)
    3. Volume (if not exists) - this is the base volume that contains:
       - datasets/  (for dataset CSV files)
       - history/   (for execution history JSON files)
    
    Args:
        client: WorkspaceClient instance
        catalog: Catalog name
        schema: Schema name
        volume: Volume name (base volume, e.g., 'qgen_data')
        progress_callback: Optional callback for progress updates
        
    Returns:
        Volume base path (e.g., /Volumes/catalog/schema/qgen_data)
    """
    def notify(resource_id: str, status: str, message: str = ""):
        if progress_callback:
            progress_callback(resource_id, status, message)
    
    # Create catalog if not exists
    notify("catalog", "in_progress")
    try:
        client.catalogs.get(catalog)
        log_info(f"📁 Catalog already exists: {catalog}")
        notify("catalog", "exists", "Already exists")
    except Exception:
        try:
            client.catalogs.create(name=catalog)
            log_info(f"✅ Created catalog: {catalog}")
            notify("catalog", "success", "Created")
        except Exception as e:
            if "already exists" in str(e).lower():
                log_info(f"📁 Catalog already exists: {catalog}")
                notify("catalog", "exists", "Already exists")
            else:
                log_warning(f"Could not create catalog: {e}")
                notify("catalog", "failed", str(e)[:50])
                raise
    
    # Create schema if not exists
    full_schema = f"{catalog}.{schema}"
    notify("schema", "in_progress")
    try:
        client.schemas.get(full_name=full_schema)
        log_info(f"📁 Schema already exists: {full_schema}")
        notify("schema", "exists", "Already exists")
    except Exception:
        try:
            client.schemas.create(name=schema, catalog_name=catalog)
            log_info(f"✅ Created schema: {full_schema}")
            notify("schema", "success", "Created")
        except Exception as e:
            if "already exists" in str(e).lower():
                log_info(f"📁 Schema already exists: {full_schema}")
                notify("schema", "exists", "Already exists")
            else:
                log_warning(f"Could not create schema: {e}")
                notify("schema", "failed", str(e)[:50])
                raise
    
    # Create volume if not exists
    full_volume = f"{catalog}.{schema}.{volume}"
    volume_path = f"/Volumes/{catalog}/{schema}/{volume}"
    notify("volume", "in_progress")
    try:
        client.volumes.read(full_name=full_volume)
        log_info(f"📁 Volume already exists: {full_volume}")
        notify("volume", "exists", "Already exists")
    except Exception:
        try:
            client.volumes.create(
                catalog_name=catalog,
                schema_name=schema,
                name=volume,
                volume_type=VolumeType.MANAGED,
            )
            log_info(f"✅ Created volume: {full_volume}")
            notify("volume", "success", "Created")
        except Exception as e:
            if "already exists" in str(e).lower():
                log_info(f"📁 Volume already exists: {full_volume}")
                notify("volume", "exists", "Already exists")
            else:
                log_warning(f"Could not create volume: {e}")
                notify("volume", "failed", str(e)[:50])
                raise
    
    return volume_path


def setup_workspace_paths(
    client: WorkspaceClient,
    workspace_base_path: str = DEFAULT_WORKSPACE_BASE_PATH,
    progress_callback: ProgressCallback = None,
) -> dict[str, str]:
    """Set up Databricks Workspace folder structure.
    
    Creates:
    - {workspace_base_path}/code/              - For generated notebooks
    - {workspace_base_path}/validation/        - For validation notebooks
    - {workspace_base_path}/eval/results/      - For evaluation results
    - {workspace_base_path}/eval/imported_dbc/ - For imported DBC archives
    - {workspace_base_path}/eval/rubric_sets/  - For rubric set JSON files
    
    Args:
        client: WorkspaceClient instance
        workspace_base_path: Base path in Databricks Workspace
        progress_callback: Optional callback for progress updates
        
    Returns:
        Dictionary with created paths
    """
    def notify(resource_id: str, status: str, message: str = ""):
        if progress_callback:
            progress_callback(resource_id, status, message)
    
    base = workspace_base_path.rstrip("/")
    paths = {
        "base": base,
        "code": f"{base}/code",
        "validation": f"{base}/validation",
        "eval_results": f"{base}/eval/results",
        "eval_imported_dbc": f"{base}/eval/imported_dbc",
        "eval_rubric_sets": f"{base}/eval/rubric_sets",
    }
    
    # Map folder names to resource IDs
    folder_resource_map = {
        "code": "folder_code",
        "validation": "folder_validation",
        "eval_results": "folder_eval_results",
        "eval_imported_dbc": "folder_eval_imported_dbc",
        "eval_rubric_sets": "folder_eval_rubric_sets",
    }
    
    for name, path in paths.items():
        resource_id = folder_resource_map.get(name)
        if resource_id:
            notify(resource_id, "in_progress")
        
        try:
            client.workspace.mkdirs(path)
            log_info(f"✅ Created workspace folder: {path}")
            if resource_id:
                notify(resource_id, "success", "Created")
        except Exception as e:
            if "already exists" in str(e).lower():
                log_info(f"📁 Workspace folder already exists: {path}")
                if resource_id:
                    notify(resource_id, "exists", "Already exists")
            else:
                log_warning(f"Could not create folder {path}: {e}")
                if resource_id:
                    notify(resource_id, "failed", str(e)[:50])
    
    return paths


def save_tool_config(
    config: ToolsConfiguration,
    path: Optional[Path] = None,
) -> Path:
    """Save tool configuration to a JSON file.
    
    Args:
        config: The configuration to save
        path: Path to save to (defaults to ./tool_config.json)
        
    Returns:
        Path where config was saved
    """
    if path is None:
        path = Path.cwd() / "tool_config.json"
    
    data = config.model_dump()
    
    with open(path, "w") as f:
        json.dump(data, f, indent=2)
    
    log_info(f"✅ Saved tool config to: {path}")
    
    # Clear cache so next load picks up new value
    clear_config_cache()
    
    return path


def create_config_from_paths(
    volume_base_path: str,
    workspace_base_path: str,
) -> ToolsConfiguration:
    """Create a configuration from base paths.
    
    Derives all other paths from the base paths and creates
    default tool configurations.
    
    Args:
        volume_base_path: Base volume path (e.g., /Volumes/catalog/schema/qgen_data)
        workspace_base_path: Base workspace path (e.g., /Workspace/app/QgenAgent)
        
    Returns:
        ToolsConfiguration with all paths and tools configured
    """
    validation_path = f"{workspace_base_path.rstrip('/')}/validation"
    
    return ToolsConfiguration(
        volume_base_path=volume_base_path,
        workspace_base_path=workspace_base_path,
        dataset_output_path=f"{volume_base_path}/datasets",
        history_path=f"{volume_base_path}/history",
        output_path=f"{workspace_base_path.rstrip('/')}/code",
        validation_path=validation_path,
        tools=_get_default_tools(validation_path),
    )


def configure_workspace(save_config: bool = True) -> tuple[dict[str, int], ToolsConfiguration]:
    """Set up the workspace with validation folders, notebooks, jobs, and Unity Catalog.
    
    Uses default catalog/schema/volume names.
    
    Args:
        save_config: Whether to save tool_config.json (default True)
    
    Returns:
        Tuple of (job_ids dict, configuration used)
    """
    return configure_workspace_with_options(save_config=save_config)


# =============================================================================
# Convenience Functions for Path Access
# =============================================================================

def get_dataset_path() -> str:
    """Get the configured dataset output path.
    
    Returns:
        Path where datasets should be saved
    """
    return load_tool_config().dataset_output_path


def get_history_path() -> str:
    """Get the configured history path.
    
    Returns:
        Path where execution history should be saved
    """
    return load_tool_config().history_path


def get_output_path() -> str:
    """Get the configured output path for generated notebooks.
    
    Returns:
        Workspace path where notebooks should be uploaded
    """
    return load_tool_config().output_path


def get_validation_path() -> str:
    """Get the configured validation notebooks path.
    
    Returns:
        Workspace path where validation notebooks are stored
    """
    return load_tool_config().validation_path


def configure_workspace_with_options(
    catalog: str = DEFAULT_CATALOG,
    schema: str = DEFAULT_SCHEMA,
    volume: str = DEFAULT_VOLUME,
    workspace_base_path: str = DEFAULT_WORKSPACE_BASE_PATH,
    save_config: bool = True,
    progress_callback: ProgressCallback = None,
    action_callback: Optional[Callable[[str], None]] = None,
) -> tuple[dict[str, int], ToolsConfiguration]:
    """Set up the workspace with custom configuration.
    
    Creates:
    1. Unity Catalog: catalog, schema, and volume for datasets/history
    2. Workspace folder structure:
       - {workspace_base_path}/code/              - For generated notebooks
       - {workspace_base_path}/validation/        - For validation notebooks
       - {workspace_base_path}/eval/results/      - For evaluation results
       - {workspace_base_path}/eval/imported_dbc/ - For imported DBC archives
       - {workspace_base_path}/eval/rubric_sets/  - For rubric set JSON files
    3. Sample validation notebooks for each tool
    4. Databricks jobs that reference these notebooks
    5. Optionally saves tool_config.json with configured paths
    
    Path Structure:
    - Volume: /Volumes/{catalog}/{schema}/{volume}/
      - datasets/  -> Dataset CSV files
      - history/   -> Execution history JSON files
    - Workspace: {workspace_base_path}/
      - code/       -> Generated notebooks
      - validation/ -> Validation notebooks
    
    Args:
        catalog: Unity Catalog name
        schema: Schema name within the catalog
        volume: Volume name within the schema (base volume)
        workspace_base_path: Base path in Databricks Workspace
        save_config: Whether to save tool_config.json (default True)
        progress_callback: Optional callback for resource status updates
        action_callback: Optional callback for current action updates
    
    Returns:
        Tuple of (job_ids dict, configuration used)
    """
    def set_action(action: str):
        if action_callback:
            action_callback(action)
    
    client = get_workspace_client()
    
    # Step 1: Set up Unity Catalog resources (volume for datasets + history)
    set_action("Setting up Unity Catalog resources...")
    log_info("\n📦 Setting up Unity Catalog resources...")
    volume_base_path = setup_unity_catalog(
        client, catalog, schema, volume, progress_callback
    )
    
    # Step 2: Set up Workspace folder structure
    set_action("Setting up Workspace folders...")
    log_info("\n📂 Setting up Workspace folders...")
    workspace_paths = setup_workspace_paths(
        client, workspace_base_path, progress_callback
    )
    
    # Step 3: Create configuration from the paths
    set_action("Creating configuration...")
    config = create_config_from_paths(
        volume_base_path=volume_base_path,
        workspace_base_path=workspace_base_path,
    )
    
    # Step 4: Optionally save the configuration
    if save_config:
        save_tool_config(config)
    
    # Step 5: Set up validation tools
    job_ids: dict[str, int] = {}
    validation_folder = workspace_paths["validation"]
    
    for tool in config.tools:
        tool_display_name = tool.tool_name.replace("_", " ").title()
        set_action(f"Configuring {tool_display_name}...")
        log_info(f"\n📋 Configuring tool: {tool.tool_name}")
        
        # Notify notebook upload starting
        notebook_resource_id = f"notebook_{tool.tool_name}"
        if progress_callback:
            progress_callback(notebook_resource_id, "in_progress", "")
        
        # Create and upload sample notebook to the new validation path
        notebook_content = create_sample_validation_notebook(tool.tool_name)
        notebook_name = tool.notebook_name.replace(".py", "")
        notebook_full_path = upload_notebook(
            client,
            validation_folder,
            notebook_name,
            notebook_content,
        )
        
        if progress_callback:
            progress_callback(notebook_resource_id, "success", "Uploaded")
        
        # Notify job creation starting
        job_resource_id = f"job_{tool.tool_name}"
        if progress_callback:
            progress_callback(job_resource_id, "in_progress", "")
        
        # Create or update job
        job_id = create_validation_job(client, tool, notebook_full_path)
        job_ids[tool.tool_name] = job_id
        
        if progress_callback:
            progress_callback(job_resource_id, "success", f"ID: {job_id}")
    
    set_action("Deployment complete!")
    return job_ids, config
