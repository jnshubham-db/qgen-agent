"""Rubric set management service.

Stores rubric set JSON files on a Databricks workspace path,
managed via the Databricks SDK workspace API.
Includes TTL-based caching for list and individual set reads.
"""

import json
import time
from pathlib import Path
from typing import Optional

from .app_config import get_app_config
from .dependencies import get_workspace_client as _get_workspace_client

# =============================================================================
# Cache
# =============================================================================

_list_cache: tuple[float, list[dict]] | None = None
_LIST_CACHE_TTL = 60

_set_cache: dict[str, tuple[float, dict]] = {}
_SET_CACHE_TTL = 300


def invalidate_sets_cache(name: str | None = None) -> None:
    """Invalidate rubric sets cache. Called after create/update/delete."""
    global _list_cache, _set_cache
    _list_cache = None
    if name is None:
        _set_cache.clear()
    else:
        _set_cache.pop(name, None)


# =============================================================================
# Workspace helpers
# =============================================================================


def _get_sets_path() -> str:
    """Get the workspace path for rubric sets from eval config."""
    config = get_app_config()
    return config.eval.rubric_sets_path


def _ensure_sets_directory() -> None:
    """Ensure the rubric sets directory exists in the workspace."""
    try:
        w = _get_workspace_client()
        sets_path = _get_sets_path()
        w.workspace.mkdirs(sets_path)
    except Exception as e:
        print(f"Warning: Could not create rubric sets directory: {e}")


def _read_workspace_file(path: str) -> Optional[dict]:
    """Read a JSON file from the Databricks workspace."""
    try:
        import io
        w = _get_workspace_client()
        from databricks.sdk.service.workspace import ExportFormat
        response = w.workspace.export(path, format=ExportFormat.AUTO)
        if response.content:
            import base64
            content = base64.b64decode(response.content)
            return json.loads(content.decode("utf-8"))
    except Exception as e:
        print(f"Warning: Could not read workspace file {path}: {e}")
    return None


def _write_workspace_file(path: str, data: dict) -> bool:
    """Write a JSON file to the Databricks workspace."""
    try:
        import io
        import base64
        w = _get_workspace_client()
        from databricks.sdk.service.workspace import ImportFormat, Language
        content = json.dumps(data, indent=2).encode("utf-8")
        encoded = base64.b64encode(content).decode("utf-8")
        w.workspace.import_(
            path=path,
            content=encoded,
            format=ImportFormat.AUTO,
            overwrite=True,
        )
        return True
    except Exception as e:
        print(f"Warning: Could not write workspace file {path}: {e}")
        return False


def _delete_workspace_file(path: str) -> bool:
    """Delete a file from the Databricks workspace."""
    try:
        w = _get_workspace_client()
        w.workspace.delete(path)
        return True
    except Exception as e:
        print(f"Warning: Could not delete workspace file {path}: {e}")
        return False


def _get_set_metadata(name: str, data: dict) -> dict:
    """Extract metadata from rubric data."""
    sections = []
    total_points: dict[str, int] = {}
    for section_name, section_data in data.items():
        if section_name.startswith("_"):
            continue
        sections.append(section_name)
        if isinstance(section_data, dict):
            points = sum(
                item.get("Points", 0)
                for item in section_data.values()
                if isinstance(item, dict)
            )
            total_points[section_name] = points
    return {
        "name": name,
        "sections": sections,
        "total_points": total_points,
    }


def list_sets(force_refresh: bool = False) -> list[dict]:
    """List all rubric sets from the workspace (cached)."""
    global _list_cache
    if not force_refresh and _list_cache is not None:
        cache_time, cached_items = _list_cache
        if time.time() - cache_time < _LIST_CACHE_TTL:
            return cached_items

    try:
        w = _get_workspace_client()
        sets_path = _get_sets_path()
        _ensure_sets_directory()

        items = []
        for obj in w.workspace.list(sets_path):
            if obj.path and obj.path.endswith(".json"):
                filename = obj.path.split("/")[-1]
                set_name = filename.replace(".json", "")
                data = _read_workspace_file(obj.path)
                if data:
                    meta = _get_set_metadata(set_name, data)
                    meta["filename"] = filename
                    items.append(meta)
                    _set_cache[set_name] = (time.time(), data)
                else:
                    items.append({
                        "name": set_name,
                        "filename": filename,
                        "sections": [],
                        "total_points": {},
                    })
        _list_cache = (time.time(), items)
        return items
    except Exception as e:
        print(f"Warning: Could not list rubric sets: {e}")
        return []


def get_set(name: str, force_refresh: bool = False) -> Optional[dict]:
    """Get a specific rubric set by name (cached)."""
    if not force_refresh and name in _set_cache:
        cache_time, cached_data = _set_cache[name]
        if time.time() - cache_time < _SET_CACHE_TTL:
            return cached_data

    sets_path = _get_sets_path()
    file_path = f"{sets_path}/{name}.json"
    data = _read_workspace_file(file_path)
    if data is not None:
        _set_cache[name] = (time.time(), data)
    return data


def create_set(name: str, data: dict) -> bool:
    """Create a new rubric set."""
    _ensure_sets_directory()
    sets_path = _get_sets_path()
    file_path = f"{sets_path}/{name}.json"
    result = _write_workspace_file(file_path, data)
    if result:
        invalidate_sets_cache(name)
    return result


def update_set(name: str, data: dict) -> bool:
    """Update an existing rubric set."""
    sets_path = _get_sets_path()
    file_path = f"{sets_path}/{name}.json"
    result = _write_workspace_file(file_path, data)
    if result:
        invalidate_sets_cache(name)
    return result


def delete_set(name: str) -> bool:
    """Delete a rubric set."""
    sets_path = _get_sets_path()
    file_path = f"{sets_path}/{name}.json"
    result = _delete_workspace_file(file_path)
    if result:
        invalidate_sets_cache(name)
    return result


def seed_default_sets() -> None:
    """Seed default rubric sets from the evaluation agent's rubric directory.

    Only seeds if the sets directory is empty.
    """
    existing = list_sets()
    if existing:
        return

    rubric_dir = Path(__file__).parent.parent.parent.parent.parent / "livecoding-agent-evaluation" / "rubric"
    if not rubric_dir.exists():
        return

    _ensure_sets_directory()
    for rubric_file in sorted(rubric_dir.glob("*.json")):
        set_name = rubric_file.stem
        try:
            with open(rubric_file, "r") as f:
                data = json.load(f)
            create_set(set_name, data)
            print(f"Seeded rubric set: {set_name}")
        except Exception as e:
            print(f"Warning: Could not seed rubric set {set_name}: {e}")
