"""Application configuration loaded from config.json.

This module provides configuration management without database dependencies.
Configuration is read from config.json at the project root.

Path Structure (Q-gen Agent):
- workspace_base_path: Base path in Databricks Workspace for all workspace artifacts
  - {workspace_base_path}/code/       -> Generated notebooks
  - {workspace_base_path}/validation/ -> Validation notebooks (used by tool_config.json)
- volume_base_path: Base path in Unity Catalog Volumes for data storage
  - {volume_base_path}/datasets/ -> Dataset CSV files
  - {volume_base_path}/history/  -> Execution history JSON files

Path Structure (Eval Agent):
- eval.workspace_base_path: Workspace path for evaluation artifacts
  - {eval.workspace_base_path}/rubric_sets/ -> Rubric set JSON files
- eval.volume_base_path: Volume path for evaluation data
  - {eval.volume_base_path}/history/ -> Evaluation execution history
  - {eval.volume_base_path}/results/ -> Evaluation results/outputs
"""

import json
import os
from pathlib import Path
from typing import Optional

from pydantic import BaseModel, Field, computed_field


class AgentConfig(BaseModel):
    """Agent behavior settings.
    
    Note: max_retries and validation_timeout are NOT used - the agent
    reads these from environment variables via livecoding_agent.config.Settings.
    Only debug_mode is actually used by the app.
    """
    debug_mode: bool = False


class EvalConfig(BaseModel):
    """Evaluation agent configuration with its own path structure."""
    workspace_base_path: str = Field(
        default="/Workspace/app/QgenAgent/eval",
        description="Workspace path for evaluation artifacts (rubric sets, DBC expansion)"
    )
    volume_base_path: str = Field(
        default="/Volumes/livecoding_agent/livecoding_agent/qgen_data/eval",
        description="Volume path for evaluation history"
    )
    max_judge_retries: int = Field(
        default=3, ge=1, le=10,
        description="Maximum judge re-evaluation attempts per section"
    )
    debug_mode: bool = False

    @computed_field
    @property
    def rubric_sets_path(self) -> str:
        return f"{self.workspace_base_path.rstrip('/')}/rubric_sets"

    @computed_field
    @property
    def dest_dir(self) -> str:
        """Workspace path where uploaded DBC archives are expanded."""
        return f"{self.workspace_base_path.rstrip('/')}/imported_dbc"

    @computed_field
    @property
    def history_path(self) -> str:
        return f"{self.volume_base_path.rstrip('/')}/history"

    @computed_field
    @property
    def results_path(self) -> str:
        return f"{self.workspace_base_path.rstrip('/')}/results"


class AppConfig(BaseModel):
    """Application configuration model.
    
    Uses two base paths to derive all other paths:
    - workspace_base_path: For Databricks Workspace artifacts (notebooks)
    - volume_base_path: For Unity Catalog Volume data (datasets, history)
    """
    workspace_base_path: str = Field(
        default="/Workspace/app/QgenAgent",
        description="Base path in Databricks Workspace for notebooks and artifacts"
    )
    volume_base_path: str = Field(
        default="/Volumes/livecoding_agent/livecoding_agent/qgen_data",
        description="Base path in Unity Catalog Volumes for datasets and history"
    )
    agent: dict = Field(default_factory=lambda: AgentConfig().model_dump())
    eval: EvalConfig = Field(default_factory=EvalConfig)

    @computed_field
    @property
    def output_dir(self) -> str:
        return f"{self.workspace_base_path.rstrip('/')}/code"

    @computed_field
    @property
    def validation_path(self) -> str:
        return f"{self.workspace_base_path.rstrip('/')}/validation"

    @computed_field
    @property
    def dataset_path(self) -> str:
        return f"{self.volume_base_path.rstrip('/')}/datasets"

    @computed_field
    @property
    def history_path(self) -> str:
        return f"{self.volume_base_path.rstrip('/')}/history"


# Cached config instance
_config: Optional[AppConfig] = None


def find_config_file() -> Path:
    """Find the config.json file.
    
    Searches in order:
    1. CONFIG_PATH environment variable
    2. Current working directory
    3. Project root (relative to this file)
    """
    # Check environment variable
    if os.environ.get("CONFIG_PATH"):
        return Path(os.environ["CONFIG_PATH"])
    
    # Check current working directory
    cwd_config = Path.cwd() / "config.json"
    if cwd_config.exists():
        return cwd_config
    
    # Check project root (assuming we're in src/livecoding_agent/backend/)
    project_root = Path(__file__).parent.parent.parent.parent.parent
    root_config = project_root / "config.json"
    if root_config.exists():
        return root_config
    
    # Default to cwd config (will be created with defaults)
    return cwd_config


def load_config() -> AppConfig:
    """Load configuration from config.json.
    
    Handles migration from old config format (with history_volume_path, llm, databricks)
    to new format (with workspace_base_path, volume_base_path).
    """
    config_path = find_config_file()
    
    if config_path.exists():
        try:
            with open(config_path, "r") as f:
                data = json.load(f)
            
            # Migrate from old format if necessary
            if "history_volume_path" in data or "llm" in data or "databricks" in data:
                print("Migrating config.json from old format to new format...")
                migrated = _migrate_old_config(data)
                return AppConfig(**migrated)
            
            return AppConfig(**data)
        except Exception as e:
            print(f"Warning: Could not load config.json: {e}. Using defaults.")
    
    # Return default config
    return AppConfig()


def _migrate_old_config(old_data: dict) -> dict:
    """Migrate old config format to new format.
    
    Old format:
    - history_volume_path: str
    - llm: {model, temperature, max_tokens}
    - agent: {max_retries, validation_timeout, debug_mode}
    - databricks: {output_dir}
    
    New format:
    - workspace_base_path: str
    - volume_base_path: str
    - agent: {debug_mode}
    """
    new_data = {}
    
    # Extract workspace base path from old databricks.output_dir
    if "databricks" in old_data and "output_dir" in old_data["databricks"]:
        old_output_dir = old_data["databricks"]["output_dir"]
        # Remove /code suffix if present, otherwise use parent
        if old_output_dir.endswith("/code"):
            new_data["workspace_base_path"] = old_output_dir.rsplit("/code", 1)[0]
        else:
            # Old format used output_dir directly, so we treat it as the code directory
            # and derive base path by going up one level
            new_data["workspace_base_path"] = str(Path(old_output_dir).parent)
    
    # Extract volume base path from old history_volume_path
    if "history_volume_path" in old_data:
        old_history_path = old_data["history_volume_path"]
        # If it's a local path (starts with .), use defaults
        if old_history_path.startswith(".") or old_history_path.startswith("./"):
            # Use default volume path
            pass
        elif old_history_path.endswith("/history"):
            new_data["volume_base_path"] = old_history_path.rsplit("/history", 1)[0]
        else:
            # Assume the path is the base, not history subfolder
            new_data["volume_base_path"] = old_history_path
    
    # Migrate agent config - only keep debug_mode
    if "agent" in old_data:
        new_data["agent"] = {
            "debug_mode": old_data["agent"].get("debug_mode", False)
        }
    
    # If workspace_base_path wasn't set, use default
    if "workspace_base_path" not in new_data:
        new_data["workspace_base_path"] = "/Workspace/app/QgenAgent"
    
    # If volume_base_path wasn't set, use default
    if "volume_base_path" not in new_data:
        new_data["volume_base_path"] = "/Volumes/livecoding_agent/livecoding_agent/qgen_data"
    
    return new_data


def get_app_config() -> AppConfig:
    """Get the application configuration (cached)."""
    global _config
    if _config is None:
        _config = load_config()
    return _config


def reload_config() -> AppConfig:
    """Reload configuration from file."""
    global _config
    _config = load_config()
    return _config


def save_config(config: AppConfig) -> None:
    """Save configuration to config.json.
    
    Only saves the base fields, not computed fields (which are derived).
    """
    config_path = find_config_file()
    
    save_data = {
        "workspace_base_path": config.workspace_base_path,
        "volume_base_path": config.volume_base_path,
        "agent": config.agent,
        "eval": {
            "workspace_base_path": config.eval.workspace_base_path,
            "volume_base_path": config.eval.volume_base_path,
            "max_judge_retries": config.eval.max_judge_retries,
            "debug_mode": config.eval.debug_mode,
        },
    }
    
    with open(config_path, "w") as f:
        json.dump(save_data, f, indent=2)
    
    # Update cache
    global _config
    _config = config
