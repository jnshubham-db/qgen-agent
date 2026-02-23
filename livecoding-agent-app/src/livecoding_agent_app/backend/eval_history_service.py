"""JSON-based history service for Evaluation Agent.

Mirrors history_service.py but uses separate storage paths for evaluation
executions so coding and evaluation histories don't mix.
"""

import json
import tempfile
import time
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any, Optional

from .app_config import get_app_config


# =============================================================================
# Cache
# =============================================================================

_file_list_cache: tuple[float, list[str]] | None = None
_FILE_LIST_CACHE_TTL = 30

_execution_cache: dict[str, tuple[float, dict]] = {}
_EXECUTION_CACHE_TTL = 300


def invalidate_cache(filename: str | None = None) -> None:
    global _file_list_cache, _execution_cache
    if filename is None:
        _file_list_cache = None
        _execution_cache.clear()
    else:
        _file_list_cache = None
        _execution_cache.pop(filename, None)


# =============================================================================
# Databricks SDK Client
# =============================================================================

def get_workspace_client():
    try:
        from .dependencies import get_workspace_client as _get_ws
        return _get_ws()
    except Exception as e:
        print(f"Warning: Could not create WorkspaceClient: {e}")
        return None


# =============================================================================
# Local History Path
# =============================================================================

_local_history_dir: Optional[Path] = None


def get_local_history_path() -> Path:
    global _local_history_dir
    if _local_history_dir is not None and _local_history_dir.exists():
        return _local_history_dir

    try:
        local_path = Path.cwd() / "eval_history"
        local_path.mkdir(parents=True, exist_ok=True)
        _local_history_dir = local_path
        return _local_history_dir
    except Exception:
        pass

    try:
        temp_base = Path(tempfile.gettempdir()) / "eval_agent_history"
        temp_base.mkdir(parents=True, exist_ok=True)
        _local_history_dir = temp_base
        return _local_history_dir
    except Exception:
        _local_history_dir = Path(tempfile.gettempdir())
        return _local_history_dir


def get_volume_history_path() -> str:
    config = get_app_config()
    return config.eval.history_path


# =============================================================================
# Workspace Results Upload
# =============================================================================


def get_workspace_results_path() -> str:
    config = get_app_config()
    return config.eval.results_path


def upload_result_to_workspace(execution_id: str, result_data: dict) -> bool:
    """Upload evaluation result JSON to Databricks Workspace."""
    client = get_workspace_client()
    if client is None:
        return False

    import base64

    results_path = get_workspace_results_path()
    target_path = f"{results_path}/{execution_id}.json"

    try:
        from databricks.sdk.service.workspace import ImportFormat
        client.workspace.mkdirs(results_path)
        content = json.dumps(result_data, indent=2, default=str).encode("utf-8")
        encoded = base64.b64encode(content).decode("utf-8")
        client.workspace.import_(
            path=target_path,
            content=encoded,
            format=ImportFormat.AUTO,
            overwrite=True,
        )
        print(f"Eval result uploaded to workspace: {target_path}")
        return True
    except Exception as e:
        print(f"Warning: Could not upload eval result to workspace: {e}")
        return False


# =============================================================================
# Volume Operations (History only)
# =============================================================================


def upload_to_volume(local_filepath: Path) -> bool:
    client = get_workspace_client()
    if client is None:
        return False

    volume_path = get_volume_history_path()
    target_path = f"{volume_path}/{local_filepath.name}"

    try:
        with open(local_filepath, "rb") as f:
            client.files.upload(target_path, f, overwrite=True)
        invalidate_cache(local_filepath.name)
        return True
    except Exception as e:
        print(f"Warning: Could not upload eval history to volume: {e}")
        return False


def read_from_volume(filename: str, force_refresh: bool = False) -> Optional[dict]:
    global _execution_cache
    if not force_refresh and filename in _execution_cache:
        cache_time, cached_data = _execution_cache[filename]
        if time.time() - cache_time < _EXECUTION_CACHE_TTL:
            return cached_data

    client = get_workspace_client()
    if client is None:
        return None

    volume_path = get_volume_history_path()
    file_path = f"{volume_path}/{filename}"

    try:
        response = client.files.download(file_path)
        content = response.contents.read()
        if isinstance(content, bytes):
            data = json.loads(content.decode("utf-8"))
        else:
            data = json.loads(content)
        _execution_cache[filename] = (time.time(), data)
        return data
    except Exception as e:
        print(f"Warning: Could not read {filename} from eval volume: {e}")
        return None


def list_volume_files(force_refresh: bool = False) -> list[str]:
    global _file_list_cache
    if not force_refresh and _file_list_cache is not None:
        cache_time, cached_files = _file_list_cache
        if time.time() - cache_time < _FILE_LIST_CACHE_TTL:
            return cached_files

    client = get_workspace_client()
    if client is None:
        return []

    volume_path = get_volume_history_path()

    try:
        list_path = volume_path.rstrip("/")
        files = []
        for file_info in client.files.list_directory_contents(list_path):
            if file_info.path and file_info.path.endswith(".json"):
                filename = file_info.path.split("/")[-1]
                files.append(filename)
        _file_list_cache = (time.time(), files)
        return files
    except Exception as e:
        print(f"Warning: Could not list eval volume files: {e}")
        return []


def delete_from_volume(filename: str) -> bool:
    client = get_workspace_client()
    if client is None:
        return False

    volume_path = get_volume_history_path()
    file_path = f"{volume_path}/{filename}"

    try:
        client.files.delete(file_path)
        invalidate_cache(filename)
        return True
    except Exception as e:
        print(f"Warning: Could not delete {filename} from eval volume: {e}")
        return False


# =============================================================================
# Execution ID / Filename Helpers
# =============================================================================


def generate_execution_id() -> str:
    return f"eval-{uuid.uuid4().hex[:12]}"


def get_execution_filename(execution_id: str, timestamp: datetime) -> str:
    timestamp_str = timestamp.strftime("%Y-%m-%dT%H-%M-%S")
    return f"{timestamp_str}_{execution_id}.json"


# =============================================================================
# Execution History CRUD
# =============================================================================


def create_execution(config: dict) -> dict:
    execution_id = generate_execution_id()
    timestamp = datetime.utcnow()

    execution = {
        "id": execution_id,
        "timestamp": timestamp.isoformat(),
        "config": config,
        "status": "PENDING",
        "duration_seconds": None,
        "logs": [],
        "error_message": None,
        "node_statuses": {},
        "node_logs": {},
        "result": None,
    }

    save_execution(execution)
    return execution


def save_execution(execution: dict, upload_to_volume_now: bool = False) -> None:
    local_history_path = get_local_history_path()
    timestamp = datetime.fromisoformat(execution["timestamp"])
    filename = get_execution_filename(execution["id"], timestamp)
    local_filepath = local_history_path / filename

    try:
        with open(local_filepath, "w") as f:
            json.dump(execution, f, indent=2, default=str)

        if upload_to_volume_now:
            uploaded = upload_to_volume(local_filepath)
            if uploaded:
                print(f"Eval history uploaded to volume: {filename}")
            else:
                print(f"Eval history saved locally only: {local_filepath}")
    except Exception as e:
        print(f"Warning: Could not save eval execution history: {e}")


def update_execution(execution_id: str, **kwargs) -> Optional[dict]:
    execution = get_execution(execution_id)
    if not execution:
        return None

    for key, value in kwargs.items():
        execution[key] = value

    status = kwargs.get("status", execution.get("status"))
    is_terminal = status in ("COMPLETED", "FAILED", "CANCELLED")

    save_execution(execution, upload_to_volume_now=is_terminal)
    return execution


def get_execution(execution_id: str) -> Optional[dict]:
    local_path = get_local_history_path()
    try:
        for filepath in local_path.glob("*.json"):
            if execution_id in filepath.name:
                with open(filepath, "r") as f:
                    return json.load(f)
    except Exception:
        pass

    volume_files = list_volume_files()
    for filename in volume_files:
        if execution_id in filename:
            execution = read_from_volume(filename)
            if execution:
                return execution

    return None


def get_all_executions(limit: int = 50, offset: int = 0) -> list[dict]:
    volume_files = list_volume_files()
    if not volume_files:
        return []

    sorted_files = sorted(volume_files, reverse=True)
    paginated_files = sorted_files[offset : offset + limit]

    executions = []
    for filename in paginated_files:
        execution = read_from_volume(filename)
        if execution:
            executions.append(execution)

    executions.sort(key=lambda x: x.get("timestamp", ""), reverse=True)
    return executions


def count_executions() -> int:
    return len(list_volume_files())


def delete_execution(execution_id: str) -> bool:
    volume_files = list_volume_files()
    for filename in volume_files:
        if execution_id in filename:
            return delete_from_volume(filename)
    return False
