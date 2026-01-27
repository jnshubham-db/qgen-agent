"""JSON-based history service for Q-gen Agent.

This module provides history storage using JSON files.

Strategy:
- During execution, history is saved to a LOCAL directory (temp or cwd-based)
- At the end of execution, we upload to Unity Catalog Volumes using Databricks SDK
- Reading history from volumes uses the Databricks SDK Files API

This approach handles:
1. Databricks Apps where volume paths may not be directly writable via filesystem
2. Local development where volume paths don't exist
3. Ensuring history is always saved somewhere reliable
"""

import json
import tempfile
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any, Optional

from dotenv import load_dotenv

from .app_config import get_app_config

# Load environment variables from .env file
load_dotenv()


# =============================================================================
# Databricks SDK Client Management
# =============================================================================

_workspace_client = None


def get_workspace_client():
    """Get a cached Databricks WorkspaceClient instance.
    
    Uses environment variables for authentication:
    - DATABRICKS_HOST or DATABRICKS_CONFIG_PROFILE
    - DATABRICKS_TOKEN or profile-based auth
    """
    global _workspace_client
    
    if _workspace_client is not None:
        return _workspace_client
    
    try:
        from databricks.sdk import WorkspaceClient
        _workspace_client = WorkspaceClient()
        return _workspace_client
    except Exception as e:
        print(f"Warning: Could not create WorkspaceClient: {e}")
        return None


# =============================================================================
# Local History Path (for reliable writes during execution)
# =============================================================================

_local_history_dir: Optional[Path] = None


def get_local_history_path() -> Path:
    """Get the LOCAL history storage path for reliable writes.
    
    This is a local directory that's always writable, used during execution.
    History files are later uploaded to the volume path via SDK.
    """
    global _local_history_dir
    
    if _local_history_dir is not None and _local_history_dir.exists():
        return _local_history_dir
    
    # Try multiple locations in order of preference:
    # 1. ./history (relative to cwd - good for local dev)
    # 2. System temp directory (always works)
    
    # Try cwd-based path first (easier to find for debugging)
    try:
        local_path = Path.cwd() / "history"
        local_path.mkdir(parents=True, exist_ok=True)
        _local_history_dir = local_path
        return _local_history_dir
    except Exception:
        pass
    
    # Fall back to temp directory
    try:
        temp_base = Path(tempfile.gettempdir()) / "livecoding_agent_history"
        temp_base.mkdir(parents=True, exist_ok=True)
        _local_history_dir = temp_base
        return _local_history_dir
    except Exception:
        # Last resort: use temp directory directly
        _local_history_dir = Path(tempfile.gettempdir())
        return _local_history_dir


def get_volume_history_path() -> str:
    """Get the Unity Catalog Volume history path from config.
    
    Returns the path string (e.g., /Volumes/catalog/schema/volume/history).
    """
    config = get_app_config()
    return config.history_path


# =============================================================================
# Volume Operations using Databricks SDK
# =============================================================================


def upload_to_volume(local_filepath: Path) -> bool:
    """Upload a local history file to the Unity Catalog Volume using SDK.
    
    Uses WorkspaceClient.files.upload() for reliable volume writes.
    
    Returns True if upload succeeded, False otherwise.
    """
    client = get_workspace_client()
    if client is None:
        print("Warning: No WorkspaceClient available for volume upload")
        return False
    
    volume_path = get_volume_history_path()
    target_path = f"{volume_path}/{local_filepath.name}"
    
    try:
        # Read local file and upload via SDK
        with open(local_filepath, "rb") as f:
            client.files.upload(target_path, f, overwrite=True)
        return True
    except Exception as e:
        print(f"Warning: Could not upload history to volume: {e}")
        return False


def read_from_volume(filename: str) -> Optional[dict]:
    """Read a history file from the Unity Catalog Volume using SDK.
    
    Uses WorkspaceClient.files.download() for reliable volume reads.
    The download() method returns a DownloadResponse with a .contents attribute
    that is a file-like object.
    
    Reference: https://databricks-sdk-py.readthedocs.io/en/latest/workspace/files/files.html
    
    Returns the parsed JSON dict, or None if read failed.
    """
    client = get_workspace_client()
    if client is None:
        return None
    
    volume_path = get_volume_history_path()
    file_path = f"{volume_path}/{filename}"
    
    try:
        response = client.files.download(file_path)
        # DownloadResponse has .contents which is a file-like object
        # Use .contents.read() to get the bytes
        content = response.contents.read()
        
        if isinstance(content, bytes):
            return json.loads(content.decode("utf-8"))
        else:
            return json.loads(content)
    except Exception as e:
        print(f"Warning: Could not read {filename} from volume: {e}")
        return None


def list_volume_files() -> list[str]:
    """List all JSON files in the volume history directory.
    
    Uses WorkspaceClient.files.list_directory_contents() for reliable listing.
    
    Returns list of filenames (not full paths).
    """
    client = get_workspace_client()
    if client is None:
        return []
    
    volume_path = get_volume_history_path()
    
    try:
        # Ensure path ends without trailing slash for list operation
        list_path = volume_path.rstrip("/")
        
        files = []
        for file_info in client.files.list_directory_contents(list_path):
            if file_info.path and file_info.path.endswith(".json"):
                # Extract just the filename
                filename = file_info.path.split("/")[-1]
                files.append(filename)
        
        return files
    except Exception as e:
        print(f"Warning: Could not list volume files: {e}")
        return []


def delete_from_volume(filename: str) -> bool:
    """Delete a history file from the Unity Catalog Volume using SDK.
    
    Uses WorkspaceClient.files.delete() for reliable deletion.
    
    Returns True if deletion succeeded, False otherwise.
    """
    client = get_workspace_client()
    if client is None:
        return False
    
    volume_path = get_volume_history_path()
    file_path = f"{volume_path}/{filename}"
    
    try:
        client.files.delete(file_path)
        return True
    except Exception as e:
        print(f"Warning: Could not delete {filename} from volume: {e}")
        return False


# =============================================================================
# Execution ID and Filename Helpers
# =============================================================================


def generate_execution_id() -> str:
    """Generate a unique execution ID."""
    return f"exec-{uuid.uuid4().hex[:12]}"


def get_execution_filename(execution_id: str, timestamp: datetime) -> str:
    """Generate a filename for an execution record."""
    date_str = timestamp.strftime("%Y-%m-%d")
    return f"{date_str}_{execution_id}.json"


# =============================================================================
# Execution History CRUD
# =============================================================================


def create_execution(config: dict) -> dict:
    """Create a new execution history record.
    
    Returns the execution record with generated ID and timestamp.
    """
    execution_id = generate_execution_id()
    timestamp = datetime.utcnow()
    
    execution = {
        "id": execution_id,
        "timestamp": timestamp.isoformat(),
        "config": config,
        "status": "PENDING",
        "duration_seconds": None,
        "artifacts": [],
        "logs": [],
        "workspace_folder": None,
        "notebooks": [],
        "error_message": None,
        "node_statuses": {},  # nodeId -> status (idle, running, success, error, retrying)
        "node_logs": {},  # nodeId -> list of events
    }
    
    # Save to file locally
    save_execution(execution)
    
    return execution


def save_execution(execution: dict, upload_to_volume_now: bool = False) -> None:
    """Save an execution record to a JSON file.
    
    Strategy:
    1. Always save to LOCAL history directory (reliable, always works)
    2. Optionally upload to volume via SDK (set upload_to_volume_now=True for final save)
    
    Args:
        execution: The execution record to save
        upload_to_volume_now: If True, upload to Unity Catalog Volume via SDK
    """
    local_history_path = get_local_history_path()
    
    timestamp = datetime.fromisoformat(execution["timestamp"])
    filename = get_execution_filename(execution["id"], timestamp)
    local_filepath = local_history_path / filename
    
    try:
        # Always save locally first (reliable)
        with open(local_filepath, "w") as f:
            json.dump(execution, f, indent=2, default=str)
        
        # Optionally upload to volume via SDK
        if upload_to_volume_now:
            uploaded = upload_to_volume(local_filepath)
            if uploaded:
                print(f"History uploaded to volume: {filename}")
            else:
                print(f"History saved locally only: {local_filepath}")
                
    except Exception as e:
        print(f"Warning: Could not save execution history: {e}")


def update_execution(execution_id: str, **kwargs) -> Optional[dict]:
    """Update an execution history record.
    
    If status is being set to a terminal state (COMPLETED, FAILED, CANCELLED),
    the history file will be uploaded to the Unity Catalog Volume.
    """
    execution = get_execution(execution_id)
    if not execution:
        return None
    
    # Update fields (allow new fields to be added)
    for key, value in kwargs.items():
        execution[key] = value
    
    # Determine if this is a final update (terminal status)
    status = kwargs.get("status", execution.get("status"))
    is_terminal = status in ("COMPLETED", "FAILED", "CANCELLED")
    
    # Save updated record, upload to volume if terminal
    save_execution(execution, upload_to_volume_now=is_terminal)
    
    return execution


def get_execution(execution_id: str) -> Optional[dict]:
    """Get a specific execution by ID.
    
    Searches local path first (for active executions), then volume (for history).
    """
    # Search local path first (most recent writes / active executions)
    local_path = get_local_history_path()
    try:
        for filepath in local_path.glob("*.json"):
            if execution_id in filepath.name:
                with open(filepath, "r") as f:
                    return json.load(f)
    except Exception:
        pass
    
    # Search volume via SDK (completed executions)
    volume_files = list_volume_files()
    for filename in volume_files:
        if execution_id in filename:
            execution = read_from_volume(filename)
            if execution:
                return execution
    
    return None


def get_all_executions(limit: int = 50, offset: int = 0) -> list[dict]:
    """Get all executions, ordered by timestamp descending.
    
    Only reads from the Unity Catalog Volume (the permanent storage).
    Uses Databricks SDK for reliable volume access.
    """
    executions: list[dict] = []
    
    # Get list of files from volume via SDK
    volume_files = list_volume_files()
    
    if not volume_files:
        return []
    
    # Sort by filename (which includes date) descending
    sorted_files = sorted(volume_files, reverse=True)
    
    # Apply pagination
    paginated_files = sorted_files[offset : offset + limit]
    
    # Read each file
    for filename in paginated_files:
        execution = read_from_volume(filename)
        if execution:
            executions.append(execution)
    
    return executions


def count_executions() -> int:
    """Count total number of execution records.
    
    Only counts from the Unity Catalog Volume (the permanent storage).
    """
    volume_files = list_volume_files()
    return len(volume_files)


def delete_execution(execution_id: str) -> bool:
    """Delete an execution record from the volume."""
    volume_files = list_volume_files()
    
    for filename in volume_files:
        if execution_id in filename:
            return delete_from_volume(filename)
    
    return False


# =============================================================================
# Settings (stored in config.json, not database)
# =============================================================================


def get_all_settings() -> dict[str, Any]:
    """Get all settings from config.json.
    
    Returns the new config structure with base paths and derived paths.
    """
    config = get_app_config()
    return {
        "workspace_base_path": config.workspace_base_path,
        "volume_base_path": config.volume_base_path,
        "agent": config.agent,
        # Derived paths (read-only, computed from base paths)
        "derived_paths": {
            "output_dir": config.output_dir,
            "validation_path": config.validation_path,
            "dataset_path": config.dataset_path,
            "history_path": config.history_path,
        },
    }


def get_setting(key: str) -> Optional[Any]:
    """Get a specific setting by key."""
    settings = get_all_settings()
    return settings.get(key)
