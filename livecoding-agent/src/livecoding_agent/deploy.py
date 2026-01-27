"""Databricks Apps deployment module.

Handles deploying the LiveCoding Agent as a Databricks App, including:
- Uploading local whl files to Databricks Volume
- Creating/updating Databricks Apps
- Managing app deployments

The user is expected to have both whl packages installed locally:
- livecoding-agent (core agent library)
- livecoding-agent-app (FastAPI app)

Usage:
    from .deploy import deploy_databricks_app
    
    deploy_databricks_app(
        workspace_client=client,
        app_name="livecoding-agent",
        volume_path="/Volumes/catalog/schema/volume",
    )
"""

import io
import json
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from databricks.sdk import WorkspaceClient
from databricks.sdk.service.apps import (
    App,
    AppDeployment,
    AppDeploymentMode,
    AppResource,
    AppResourceServingEndpoint,
    AppResourceServingEndpointServingEndpointPermission,
)

from .logger import log_debug, log_error, log_info, log_warning


# =============================================================================
# Constants
# =============================================================================

# Package names that need to be deployed
PACKAGE_NAMES = [
    "livecoding-agent",      # Core agent library
    "livecoding-agent-app",  # FastAPI app
]

# App.yml template for Databricks Apps
APP_YML_TEMPLATE = """command: ["uvicorn", "livecoding_agent_app.backend.app:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "2"]
"""


# =============================================================================
# Data Classes
# =============================================================================

@dataclass
class DeploymentResult:
    """Result of a Databricks App deployment."""
    app_name: str
    app_url: Optional[str]
    deployment_id: Optional[str]
    status: str
    message: str


# =============================================================================
# Local Package Discovery
# =============================================================================

def get_installed_package_location(package_name: str) -> Optional[Path]:
    """Get the installation location of a package.
    
    Args:
        package_name: Name of the installed package
        
    Returns:
        Path to the package's dist-info or None if not found
    """
    try:
        result = subprocess.run(
            [sys.executable, "-m", "pip", "show", package_name],
            capture_output=True,
            text=True,
            check=True,
        )
        for line in result.stdout.split("\n"):
            if line.startswith("Location:"):
                return Path(line.split(":", 1)[1].strip())
    except subprocess.CalledProcessError:
        return None
    return None


def find_local_whl_files(search_paths: Optional[list[Path]] = None) -> list[Path]:
    """Find whl files for our packages in common locations.
    
    Searches for whl files in:
    1. Current directory
    2. ./dist directory
    3. Provided search paths
    
    Args:
        search_paths: Additional paths to search
        
    Returns:
        List of paths to whl files found
    """
    whl_files = []
    
    # Default search locations
    paths_to_search = [
        Path.cwd(),
        Path.cwd() / "dist",
        Path.cwd() / "whls",
    ]
    
    if search_paths:
        paths_to_search.extend(search_paths)
    
    # Normalize package names for whl filename matching
    package_prefixes = [pkg.replace("-", "_") for pkg in PACKAGE_NAMES]
    
    for search_path in paths_to_search:
        if not search_path.exists():
            continue
            
        for whl_file in search_path.glob("*.whl"):
            for prefix in package_prefixes:
                if whl_file.name.startswith(prefix):
                    if whl_file not in whl_files:
                        whl_files.append(whl_file)
                        log_debug(f"Found whl: {whl_file}")
                    break
    
    return whl_files


def get_package_version(package_name: str) -> Optional[str]:
    """Get the version of an installed package.
    
    Args:
        package_name: Name of the package
        
    Returns:
        Version string or None if not found
    """
    try:
        result = subprocess.run(
            [sys.executable, "-m", "pip", "show", package_name],
            capture_output=True,
            text=True,
            check=True,
        )
        for line in result.stdout.split("\n"):
            if line.startswith("Version:"):
                return line.split(":", 1)[1].strip()
    except subprocess.CalledProcessError:
        return None
    return None


# =============================================================================
# Volume Upload Functions
# =============================================================================

def upload_whl_to_volume(
    workspace_client: WorkspaceClient,
    volume_path: str,
    whl_path: Path,
) -> str:
    """Upload a whl file to a Databricks Volume.
    
    Args:
        workspace_client: Databricks workspace client
        volume_path: Base volume path (e.g., /Volumes/catalog/schema/volume)
        whl_path: Local path to the whl file
        
    Returns:
        Volume path where whl was uploaded
    """
    whls_folder = f"{volume_path.rstrip('/')}/whls"
    dest_path = f"{whls_folder}/{whl_path.name}"
    
    log_info(f"Uploading: {whl_path.name}")
    
    with open(whl_path, "rb") as f:
        workspace_client.files.upload(
            file_path=dest_path,
            contents=f,
            overwrite=True,
        )
    
    log_info(f"✅ Uploaded: {whl_path.name}")
    return dest_path


def upload_whls_to_volume(
    workspace_client: WorkspaceClient,
    volume_path: str,
    whl_paths: list[Path],
) -> list[str]:
    """Upload multiple whl files to a Databricks Volume.
    
    Args:
        workspace_client: Databricks workspace client
        volume_path: Base volume path (e.g., /Volumes/catalog/schema/volume)
        whl_paths: List of local whl file paths
        
    Returns:
        List of volume paths where whls were uploaded
    """
    uploaded_paths = []
    
    for whl_path in whl_paths:
        dest_path = upload_whl_to_volume(workspace_client, volume_path, whl_path)
        uploaded_paths.append(dest_path)
    
    return uploaded_paths


def create_requirements_txt(
    workspace_client: WorkspaceClient,
    volume_path: str,
    whl_paths: list[str],
) -> str:
    """Create requirements.txt file in the volume with whl references.
    
    Args:
        workspace_client: Databricks workspace client
        volume_path: Base volume path
        whl_paths: List of whl file paths in the volume
        
    Returns:
        Path to the created requirements.txt
    """
    whls_folder = f"{volume_path.rstrip('/')}/whls"
    requirements_path = f"{whls_folder}/requirements.txt"
    
    # Create requirements.txt content
    # For Databricks Apps, we reference the whl files directly
    lines = []
    for whl_path in whl_paths:
        # Use relative path from requirements.txt location
        whl_filename = whl_path.split("/")[-1]
        lines.append(f"./{whl_filename}")
    
    content = "\n".join(lines) + "\n"
    
    log_info(f"Creating requirements.txt at: {requirements_path}")
    workspace_client.files.upload(
        file_path=requirements_path,
        contents=io.BytesIO(content.encode("utf-8")),
        overwrite=True,
    )
    
    return requirements_path


def create_app_yml(
    workspace_client: WorkspaceClient,
    volume_path: str,
    command: Optional[list[str]] = None,
) -> str:
    """Create app.yml file in the volume.
    
    Args:
        workspace_client: Databricks workspace client
        volume_path: Base volume path
        command: Optional custom command (defaults to uvicorn command)
        
    Returns:
        Path to the created app.yml
    """
    whls_folder = f"{volume_path.rstrip('/')}/whls"
    app_yml_path = f"{whls_folder}/app.yml"
    
    if command:
        content = f'command: {json.dumps(command)}\n'
    else:
        content = APP_YML_TEMPLATE
    
    log_info(f"Creating app.yml at: {app_yml_path}")
    workspace_client.files.upload(
        file_path=app_yml_path,
        contents=io.BytesIO(content.encode("utf-8")),
        overwrite=True,
    )
    
    return app_yml_path


# =============================================================================
# Databricks Apps Deployment
# =============================================================================

def get_or_create_app(
    workspace_client: WorkspaceClient,
    app_name: str,
    description: Optional[str] = None,
    serving_endpoint: Optional[str] = None,
) -> App:
    """Get existing app or create a new one.
    
    Args:
        workspace_client: Databricks workspace client
        app_name: Name of the app (lowercase alphanumeric and hyphens only)
        description: Optional app description
        serving_endpoint: Optional serving endpoint to grant access to
        
    Returns:
        The App object
    """
    # Normalize app name (must be lowercase alphanumeric with hyphens)
    normalized_name = app_name.lower().replace("_", "-")
    
    # Check if app already exists
    try:
        existing_app = workspace_client.apps.get(name=normalized_name)
        log_info(f"📱 Found existing app: {normalized_name}")
        return existing_app
    except Exception as e:
        if "NOT_FOUND" not in str(e).upper() and "does not exist" not in str(e).lower():
            raise
        log_debug(f"App not found, will create new: {normalized_name}")
    
    # Create new app
    log_info(f"📱 Creating new app: {normalized_name}")
    
    # Build resources list
    resources = []
    if serving_endpoint:
        resources.append(
            AppResource(
                name="llm-endpoint",
                serving_endpoint=AppResourceServingEndpoint(
                    name=serving_endpoint,
                    permission=AppResourceServingEndpointServingEndpointPermission.CAN_QUERY,
                ),
            )
        )
    
    app = App(
        name=normalized_name,
        description=description or "LiveCoding Agent - AI Interview Notebook Generator",
        resources=resources if resources else None,
    )
    
    # Create the app (this doesn't start it)
    result = workspace_client.apps.create_and_wait(app=app, no_compute=True)
    log_info(f"✅ Created app: {normalized_name}")
    
    return result


def deploy_app(
    workspace_client: WorkspaceClient,
    app_name: str,
    source_code_path: str,
) -> AppDeployment:
    """Deploy source code to a Databricks App.
    
    Args:
        workspace_client: Databricks workspace client
        app_name: Name of the app
        source_code_path: Path to the source code in a Volume
        
    Returns:
        AppDeployment object with deployment details
    """
    log_info(f"🚀 Deploying app: {app_name}")
    log_info(f"   Source: {source_code_path}")
    
    deployment = AppDeployment(
        source_code_path=source_code_path,
        mode=AppDeploymentMode.SNAPSHOT,
    )
    
    # Deploy and wait for completion
    result = workspace_client.apps.deploy_and_wait(
        app_name=app_name,
        app_deployment=deployment,
    )
    
    log_info(f"✅ Deployment complete: {result.deployment_id}")
    return result


def start_app(
    workspace_client: WorkspaceClient,
    app_name: str,
) -> App:
    """Start a Databricks App.
    
    Args:
        workspace_client: Databricks workspace client
        app_name: Name of the app
        
    Returns:
        App object with updated status
    """
    log_info(f"▶️  Starting app: {app_name}")
    
    result = workspace_client.apps.start_and_wait(name=app_name)
    log_info(f"✅ App started: {app_name}")
    
    return result


# =============================================================================
# Main Deployment Function
# =============================================================================

def deploy_databricks_app(
    workspace_client: WorkspaceClient,
    app_name: str,
    volume_path: str,
    whl_paths: Optional[list[Path]] = None,
    serving_endpoint: Optional[str] = None,
    start_after_deploy: bool = True,
) -> DeploymentResult:
    """Deploy the LiveCoding Agent as a Databricks App.
    
    This function handles the complete deployment workflow:
    1. Find local whl files (if not provided)
    2. Upload whls to Databricks Volume
    3. Create requirements.txt and app.yml
    4. Create or update the Databricks App
    5. Deploy the app
    6. Optionally start the app
    
    Args:
        workspace_client: Databricks workspace client
        app_name: Name for the Databricks App
        volume_path: Volume path to store deployment files
        whl_paths: Optional list of local whl paths (auto-discovers if not provided)
        serving_endpoint: Optional LLM endpoint name to grant access
        start_after_deploy: Whether to start the app after deployment
        
    Returns:
        DeploymentResult with deployment status and details
    """
    try:
        # Step 1: Find whl files if not provided
        if whl_paths is None:
            log_info(f"\n📦 Searching for local whl files...")
            whl_paths = find_local_whl_files()
            
            if not whl_paths:
                return DeploymentResult(
                    app_name=app_name,
                    app_url=None,
                    deployment_id=None,
                    status="error",
                    message="No whl files found. Please provide paths to whl files or place them in the current directory or ./dist/",
                )
        
        log_info(f"   Found {len(whl_paths)} whl files:")
        for p in whl_paths:
            log_info(f"     • {p.name}")
        
        # Step 2: Upload whls to Volume
        log_info(f"\n📤 Uploading whls to Volume...")
        uploaded_paths = upload_whls_to_volume(
            workspace_client, volume_path, whl_paths
        )
        
        # Step 3: Create requirements.txt
        log_info(f"\n📝 Creating deployment files...")
        create_requirements_txt(workspace_client, volume_path, uploaded_paths)
        
        # Step 4: Create app.yml
        create_app_yml(workspace_client, volume_path)
        
        # Step 5: Create or get the app
        log_info(f"\n📱 Setting up Databricks App...")
        app = get_or_create_app(
            workspace_client,
            app_name,
            serving_endpoint=serving_endpoint,
        )
        
        # Step 6: Deploy the app
        log_info(f"\n🚀 Deploying app...")
        whls_folder = f"{volume_path.rstrip('/')}/whls"
        deployment = deploy_app(workspace_client, app.name, whls_folder)
        
        # Step 7: Start the app (optional)
        app_url = None
        if start_after_deploy:
            log_info(f"\n▶️  Starting app...")
            started_app = start_app(workspace_client, app.name)
            app_url = started_app.url
        
        return DeploymentResult(
            app_name=app.name,
            app_url=app_url,
            deployment_id=deployment.deployment_id,
            status="success",
            message=f"App deployed successfully. URL: {app_url or 'Not started'}",
        )
        
    except Exception as e:
        log_error(f"Deployment failed: {e}")
        return DeploymentResult(
            app_name=app_name,
            app_url=None,
            deployment_id=None,
            status="error",
            message=str(e),
        )


def get_app_status(
    workspace_client: WorkspaceClient,
    app_name: str,
) -> dict:
    """Get the current status of a Databricks App.
    
    Args:
        workspace_client: Databricks workspace client
        app_name: Name of the app
        
    Returns:
        Dictionary with app status information
    """
    try:
        app = workspace_client.apps.get(name=app_name)
        return {
            "name": app.name,
            "status": app.status.state.value if app.status else "UNKNOWN",
            "url": app.url,
            "create_time": str(app.create_time) if app.create_time else None,
            "update_time": str(app.update_time) if app.update_time else None,
        }
    except Exception as e:
        return {
            "name": app_name,
            "status": "NOT_FOUND",
            "error": str(e),
        }


def stop_app(
    workspace_client: WorkspaceClient,
    app_name: str,
) -> App:
    """Stop a running Databricks App.
    
    Args:
        workspace_client: Databricks workspace client
        app_name: Name of the app
        
    Returns:
        App object with updated status
    """
    log_info(f"⏹️  Stopping app: {app_name}")
    
    result = workspace_client.apps.stop_and_wait(name=app_name)
    log_info(f"✅ App stopped: {app_name}")
    
    return result


def delete_app(
    workspace_client: WorkspaceClient,
    app_name: str,
) -> bool:
    """Delete a Databricks App.
    
    Args:
        workspace_client: Databricks workspace client
        app_name: Name of the app
        
    Returns:
        True if deleted successfully
    """
    log_info(f"🗑️  Deleting app: {app_name}")
    
    try:
        workspace_client.apps.delete(name=app_name)
        log_info(f"✅ App deleted: {app_name}")
        return True
    except Exception as e:
        log_error(f"Failed to delete app: {e}")
        return False
