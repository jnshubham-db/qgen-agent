"""Databricks Apps deployment module.

Handles deploying the LiveCoding Agent as a Databricks App, including:
- Uploading local whl files to Databricks Workspace
- Creating/updating Databricks Apps
- Managing app deployments

The deployment uses the same workspace path structure as validation and output:
- {workspace_base_path}/app/              <- App deployment files (whls, app.yml, requirements.txt)
- {workspace_base_path}/code/             <- Generated notebooks
- {workspace_base_path}/validation/       <- Validation notebooks
- {workspace_base_path}/eval/results/     <- Evaluation results
- {workspace_base_path}/eval/imported_dbc/<- Imported DBC archives
- {workspace_base_path}/eval/rubric_sets/ <- Rubric set JSON files

Usage:
    from .deploy import deploy_databricks_app
    
    deploy_databricks_app(
        workspace_client=client,
        app_name="livecoding-agent",
        workspace_path="/Workspace/app/QgenAgent",
    )
"""

import base64
import io
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Optional

from databricks.sdk import WorkspaceClient

# Progress callback type: (resource_id: str, status: str, message: str) -> None
ProgressCallback = Optional[Callable[[str, str, str], None]]
# Action callback type: (action: str) -> None
ActionCallback = Optional[Callable[[str], None]]
from databricks.sdk.service.apps import (
    App,
    AppDeployment,
    AppDeploymentMode,
    AppResource,
    AppResourceServingEndpoint,
    AppResourceServingEndpointServingEndpointPermission,
)
from databricks.sdk.service.catalog import PermissionsChange, Privilege
from databricks.sdk.service.iam import AccessControlRequest, PermissionLevel
from databricks.sdk.service.workspace import ImportFormat, ObjectType

from .logger import log_debug, log_error, log_info, log_warning


# Default serving endpoint for the app
DEFAULT_SERVING_ENDPOINT = "databricks-claude-opus-4-5"


# =============================================================================
# Constants
# =============================================================================

# Package names that need to be deployed
PACKAGE_NAMES = [
    "livecoding-agent",      # Core agent library
    "livecoding-agent-app",  # FastAPI app
    "evaluation-agent",      # Evaluation agent library
]

# App.yml template for Databricks Apps
# Note: env section is added dynamically by create_app_yml()
# Using single worker to avoid WebSocket connection issues with multiprocessing across workers
# Also setting timeout-keep-alive to a high value for long-running WebSocket connections
# APP_YML_COMMAND = '["uvicorn", "livecoding_agent_app.backend.app:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1", "--timeout-keep-alive", "300"]'
APP_YML_COMMAND = '["uvicorn", "livecoding_agent_app.backend.app:app"]'


# =============================================================================
# Data Classes
# =============================================================================

@dataclass
class DeploymentResult:
    """Result of a Databricks App deployment."""
    app_name: str
    app_url: Optional[str]
    deployment_id: Optional[str]
    app_path: Optional[str]
    service_principal_id: Optional[str]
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
    2. ./dist directory (shared build output)
    3. ./whls directory
    4. Subproject dist directories
    5. Provided search paths
    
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
        # Also check subproject dist folders
        Path.cwd() / "livecoding-agent" / "dist",
        Path.cwd() / "livecoding-agent-app" / "dist",
        Path.cwd() / "livecoding-agent-evaluation" / "dist",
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
# Workspace Upload Functions
# =============================================================================

def setup_app_folder(
    workspace_client: WorkspaceClient,
    workspace_base_path: str,
) -> str:
    """Create the app folder in the workspace, deleting it first if it exists.
    
    This ensures a clean state for deployment by removing any existing files
    (including old whl files) before uploading new ones.
    
    Args:
        workspace_client: Databricks workspace client
        workspace_base_path: Base workspace path (e.g., /Workspace/app/QgenAgent)
        
    Returns:
        Path to the app folder
    """
    app_folder = f"{workspace_base_path.rstrip('/')}/app"
    
    # First, try to delete the existing app folder to ensure clean state
    try:
        workspace_client.workspace.delete(app_folder, recursive=True)
        log_info(f"🗑️  Deleted existing app folder: {app_folder}")
    except Exception as e:
        # Folder doesn't exist or other error - that's fine, we'll create it
        if "does not exist" not in str(e).lower() and "not found" not in str(e).lower():
            log_debug(f"Could not delete app folder (may not exist): {e}")
    
    # Now create the fresh app folder
    try:
        workspace_client.workspace.mkdirs(app_folder)
        log_info(f"✅ Created app folder: {app_folder}")
    except Exception as e:
        if "already exists" in str(e).lower():
            log_info(f"📁 App folder already exists: {app_folder}")
        else:
            raise
    
    return app_folder


def upload_whl_to_workspace(
    workspace_client: WorkspaceClient,
    app_folder: str,
    whl_path: Path,
) -> str:
    """Upload a whl file to a Databricks Workspace folder.
    
    Args:
        workspace_client: Databricks workspace client
        app_folder: Workspace folder path (e.g., /Workspace/app/QgenAgent/app)
        whl_path: Local path to the whl file
        
    Returns:
        Workspace path where whl was uploaded
    """
    dest_path = f"{app_folder}/{whl_path.name}"
    
    log_info(f"Uploading: {whl_path.name}")
    
    # Read the whl file and encode as base64
    with open(whl_path, "rb") as f:
        content = f.read()
    content_b64 = base64.b64encode(content).decode("utf-8")
    
    # Import as a file to workspace
    workspace_client.workspace.import_(
        path=dest_path,
        format=ImportFormat.AUTO,
        content=content_b64,
        overwrite=True,
    )
    
    log_info(f"✅ Uploaded: {whl_path.name}")
    return dest_path


def upload_whls_to_workspace(
    workspace_client: WorkspaceClient,
    app_folder: str,
    whl_paths: list[Path],
) -> list[str]:
    """Upload multiple whl files to a Databricks Workspace folder.
    
    Args:
        workspace_client: Databricks workspace client
        app_folder: Workspace folder path
        whl_paths: List of local whl file paths
        
    Returns:
        List of workspace paths where whls were uploaded
    """
    uploaded_paths = []
    
    for whl_path in whl_paths:
        dest_path = upload_whl_to_workspace(workspace_client, app_folder, whl_path)
        uploaded_paths.append(dest_path)
    
    return uploaded_paths


def create_requirements_txt(
    workspace_client: WorkspaceClient,
    app_folder: str,
    whl_paths: list[str],
) -> str:
    """Create requirements.txt file in the workspace with whl references.
    
    Args:
        workspace_client: Databricks workspace client
        app_folder: Workspace folder path
        whl_paths: List of whl file paths in the workspace
        
    Returns:
        Path to the created requirements.txt
    """
    requirements_path = f"{app_folder}/requirements.txt"
    
    # Create requirements.txt content
    # For Databricks Apps, we reference the whl files directly (relative paths)
    lines = []
    for whl_path in whl_paths:
        # Use relative path from requirements.txt location
        whl_filename = whl_path.split("/")[-1]
        lines.append(f"./{whl_filename}")
    
    content = "\n".join(lines) + "\n"
    content_b64 = base64.b64encode(content.encode("utf-8")).decode("utf-8")
    
    log_info(f"Creating requirements.txt at: {requirements_path}")
    workspace_client.workspace.import_(
        path=requirements_path,
        format=ImportFormat.AUTO,
        content=content_b64,
        overwrite=True,
    )
    
    return requirements_path


def create_app_yml(
    workspace_client: WorkspaceClient,
    app_folder: str,
    command: Optional[list[str]] = None,
    llm_endpoint: Optional[str] = None,
) -> str:
    """Create app.yml file in the workspace.
    
    Args:
        workspace_client: Databricks workspace client
        app_folder: Workspace folder path
        command: Optional custom command (defaults to uvicorn command)
        llm_endpoint: Optional LLM endpoint name (defaults to databricks-claude-opus-4-5)
        
    Returns:
        Path to the created app.yml
    """
    app_yml_path = f"{app_folder}/app.yml"
    
    # Use default endpoint if not provided
    endpoint = llm_endpoint or DEFAULT_SERVING_ENDPOINT
    # Ensure it has the databricks/ prefix
    if not endpoint.startswith("databricks/"):
        endpoint = f"databricks/{endpoint}"
    
    # Build app.yml content with command and env
    if command:
        import json
        cmd_str = json.dumps(command)
    else:
        cmd_str = APP_YML_COMMAND
    
    content = f"""command: {cmd_str}
env:
  - name: DATABRICKS_LLM_ENDPOINT
    value: '{endpoint}'
"""
    
    log_info(f"Creating app.yml with LLM endpoint: {endpoint}")
    content_b64 = base64.b64encode(content.encode("utf-8")).decode("utf-8")
    
    log_info(f"Creating app.yml at: {app_yml_path}")
    workspace_client.workspace.import_(
        path=app_yml_path,
        format=ImportFormat.AUTO,
        content=content_b64,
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
    
    # Create the app and wait for it to be active (compute will start automatically)
    log_info(f"   Waiting for app compute to start (this may take a few minutes)...")
    result = workspace_client.apps.create_and_wait(app=app)
    log_info(f"✅ Created app: {normalized_name}")
    
    return result


def deploy_app(
    workspace_client: WorkspaceClient,
    app_name: str,
    source_code_path: str,
) -> AppDeployment:
    """Deploy source code to a Databricks App.
    
    This function will start the app if it's stopped before deploying.
    
    Args:
        workspace_client: Databricks workspace client
        app_name: Name of the app
        source_code_path: Path to the source code in Workspace
        
    Returns:
        AppDeployment object with deployment details
    """
    log_info(f"🚀 Deploying app: {app_name}")
    log_info(f"   Source: {source_code_path}")
    
    # Check if app is stopped and start it if needed
    try:
        from databricks.sdk.service.apps import ComputeState
        app = workspace_client.apps.get(name=app_name)
        # Safely check status - some App objects may not have status populated
        if hasattr(app, 'compute_status') and app.compute_status:
            if hasattr(app.compute_status, 'state') and app.compute_status.state == ComputeState.STOPPED:
                log_info(f"   App compute is stopped, starting...")
                workspace_client.apps.start_and_wait(name=app_name)
                log_info(f"   App compute started")
    except Exception as e:
        # Only log at debug level - this is not critical since deploy_and_wait handles it
        log_debug(f"Could not check app status (this is usually fine): {e}")
    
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
    
    If the app is already running, returns the current app state.
    
    Args:
        workspace_client: Databricks workspace client
        app_name: Name of the app
        
    Returns:
        App object with updated status
    """
    from databricks.sdk.service.apps import ComputeState
    
    # Check if app is already running
    try:
        app = workspace_client.apps.get(name=app_name)
        if hasattr(app, 'compute_status') and app.compute_status:
            if hasattr(app.compute_status, 'state') and app.compute_status.state == ComputeState.ACTIVE:
                log_info(f"✅ App already running: {app_name}")
                return app
    except Exception:
        pass  # Continue to try starting
    
    log_info(f"▶️  Starting app: {app_name}")
    
    try:
        result = workspace_client.apps.start_and_wait(name=app_name)
        log_info(f"✅ App started: {app_name}")
        return result
    except Exception as e:
        # If the error is about app already being active, just return the current state
        if "ACTIVE" in str(e).upper():
            log_info(f"✅ App already running: {app_name}")
            return workspace_client.apps.get(name=app_name)
        raise


# =============================================================================
# Permission Assignment Functions
# =============================================================================

def get_app_service_principal(
    workspace_client: WorkspaceClient,
    app_name: str,
) -> Optional[str]:
    """Get the service principal application ID (UUID) created by a Databricks App.
    
    The app has a numeric service_principal_id, but for permission assignments
    we need the application_id (UUID format like 0192e815-bca1-4a7c-a13b-29a4560b9a51).
    
    Args:
        workspace_client: Databricks workspace client
        app_name: Name of the app
        
    Returns:
        Service principal application_id (UUID) or None if not found
    """
    try:
        app = workspace_client.apps.get(name=app_name)
        
        # Debug: Print the full app object to understand its structure
        log_debug(f"App object: {app}")
        log_debug(f"App attributes: {dir(app)}")
        log_info(f"📋 App details - name: {app.name}, service_principal_id: {app.service_principal_id}, service_principal_name: {getattr(app, 'service_principal_name', 'N/A')}")
        
        if not app.service_principal_id:
            log_warning(f"App {app_name} does not have a service principal ID")
            return None
        
        # The app.service_principal_id is a numeric ID, we need to look up
        # the service principal to get its application_id (UUID)
        sp_numeric_id = app.service_principal_id
        log_debug(f"App numeric service principal ID: {sp_numeric_id}")
        
        # Look up the service principal by ID to get the application_id
        try:
            sp = workspace_client.service_principals.get(id=str(sp_numeric_id))
            if sp.application_id:
                log_info(f"📋 App service principal: {sp.display_name} ({sp.application_id})")
                return sp.application_id
            else:
                log_warning(f"Service principal {sp_numeric_id} does not have an application_id")
                return None
        except Exception as e:
            log_error(f"Failed to look up service principal {sp_numeric_id}: {e}")
            return None
            
    except Exception as e:
        log_error(f"Failed to get app service principal: {e}")
        return None


def assign_workspace_permissions(
    workspace_client: WorkspaceClient,
    service_principal_id: str,
    workspace_path: str,
) -> bool:
    """Assign CAN_MANAGE permission on a workspace folder to a service principal.
    
    Uses update_permissions to add permissions without replacing existing ones.
    
    Args:
        workspace_client: Databricks workspace client
        service_principal_id: Service principal application ID (UUID)
        workspace_path: Workspace folder path
        
    Returns:
        True if successful
    """
    try:
        log_info(f"🔐 Assigning CAN_MANAGE on {workspace_path} to SP {service_principal_id}")
        
        # Get the object ID for the workspace path
        obj_info = workspace_client.workspace.get_status(workspace_path)
        if not obj_info.object_id:
            log_error(f"Could not get object ID for {workspace_path}")
            return False
        
        # Use update_permissions to add permissions without replacing existing ones
        workspace_client.permissions.update(
            request_object_type="directories",
            request_object_id=str(obj_info.object_id),
            access_control_list=[
                AccessControlRequest(
                    service_principal_name=service_principal_id,
                    permission_level=PermissionLevel.CAN_MANAGE,
                )
            ],
        )
        
        log_info(f"✅ Assigned CAN_MANAGE on {workspace_path}")
        return True
    except Exception as e:
        log_error(f"Failed to assign workspace permissions: {e}")
        return False


def assign_catalog_permissions(
    workspace_client: WorkspaceClient,
    service_principal_id: str,
    catalog_name: str,
) -> bool:
    """Assign ALL PRIVILEGES on a catalog to a service principal.
    
    Args:
        workspace_client: Databricks workspace client
        service_principal_id: Service principal application ID
        catalog_name: Name of the catalog
        
    Returns:
        True if successful
    """
    try:
        log_info(f"🔐 Assigning ALL PRIVILEGES on catalog {catalog_name} to SP {service_principal_id}")
        
        # Use string "catalog" instead of SecurableType enum
        workspace_client.grants.update(
            securable_type="catalog",
            full_name=catalog_name,
            changes=[
                PermissionsChange(
                    principal=service_principal_id,
                    add=[Privilege.ALL_PRIVILEGES],
                )
            ],
        )
        
        log_info(f"✅ Assigned ALL PRIVILEGES on catalog {catalog_name}")
        return True
    except Exception as e:
        log_error(f"Failed to assign catalog permissions: {e}")
        return False


def assign_job_permissions(
    workspace_client: WorkspaceClient,
    service_principal_id: str,
    job_ids: list[int],
) -> bool:
    """Assign CAN_MANAGE permission on jobs to a service principal.
    
    Uses update_permissions instead of set to preserve the existing owner.
    
    Args:
        workspace_client: Databricks workspace client
        service_principal_id: Service principal application ID (UUID)
        job_ids: List of job IDs
        
    Returns:
        True if all successful
    """
    success = True
    for job_id in job_ids:
        try:
            log_info(f"🔐 Assigning CAN_MANAGE on job {job_id} to SP {service_principal_id}")
            
            # Use update_permissions to add permissions without replacing the owner
            workspace_client.permissions.update(
                request_object_type="jobs",
                request_object_id=str(job_id),
                access_control_list=[
                    AccessControlRequest(
                        service_principal_name=service_principal_id,
                        permission_level=PermissionLevel.CAN_MANAGE,
                    )
                ],
            )
            
            log_info(f"✅ Assigned CAN_MANAGE on job {job_id}")
        except Exception as e:
            log_error(f"Failed to assign permissions on job {job_id}: {e}")
            success = False
    
    return success


def assign_app_permissions(
    workspace_client: WorkspaceClient,
    app_name: str,
    workspace_path: str,
    catalog_name: str,
    job_ids: list[int],
) -> bool:
    """Assign all required permissions to the app's service principal.
    
    This function:
    1. Gets the service principal ID from the app
    2. Assigns CAN_MANAGE on the workspace folder
    3. Assigns ALL PRIVILEGES on the catalog
    4. Assigns CAN_MANAGE on all validation jobs
    
    Args:
        workspace_client: Databricks workspace client
        app_name: Name of the Databricks app
        workspace_path: Workspace base path (e.g., /Workspace/app/QgenAgent)
        catalog_name: Name of the Unity Catalog
        job_ids: List of validation job IDs
        
    Returns:
        True if all permissions were assigned successfully
    """
    log_info(f"\n🔒 Assigning permissions to app service principal...")
    
    # Get service principal ID
    sp_id = get_app_service_principal(workspace_client, app_name)
    if not sp_id:
        log_error("Could not get service principal ID from app")
        return False
    
    all_success = True
    
    # Assign workspace permissions
    if not assign_workspace_permissions(workspace_client, sp_id, workspace_path):
        all_success = False
    
    # Assign catalog permissions
    if not assign_catalog_permissions(workspace_client, sp_id, catalog_name):
        all_success = False
    
    # Assign job permissions
    if job_ids and not assign_job_permissions(workspace_client, sp_id, job_ids):
        all_success = False
    
    if all_success:
        log_info("✅ All permissions assigned successfully")
    else:
        log_warning("⚠️  Some permissions could not be assigned")
    
    return all_success


# =============================================================================
# Main Deployment Function
# =============================================================================

def deploy_databricks_app(
    workspace_client: WorkspaceClient,
    app_name: str,
    workspace_path: str,
    whl_paths: Optional[list[Path]] = None,
    serving_endpoint: Optional[str] = None,
    start_after_deploy: bool = True,
    catalog_name: Optional[str] = None,
    job_ids: Optional[list[int]] = None,
    progress_callback: ProgressCallback = None,
    action_callback: ActionCallback = None,
) -> DeploymentResult:
    """Deploy the LiveCoding Agent as a Databricks App.
    
    This function handles the complete deployment workflow:
    1. Find local whl files (if not provided)
    2. Create app folder in workspace ({workspace_path}/app/)
    3. Upload whls to workspace
    4. Create requirements.txt and app.yml
    5. Create or update the Databricks App
    6. Deploy the app
    7. Optionally start the app
    8. Assign permissions to app service principal (if catalog/jobs provided)
    
    The deployment uses the same workspace path structure:
    - {workspace_path}/app/         <- Deployment files
    - {workspace_path}/code/        <- Generated notebooks
    - {workspace_path}/validation/  <- Validation notebooks
    
    Args:
        workspace_client: Databricks workspace client
        app_name: Name for the Databricks App
        workspace_path: Workspace base path (e.g., /Workspace/app/QgenAgent)
        whl_paths: Optional list of local whl paths (auto-discovers if not provided)
        serving_endpoint: Optional LLM endpoint name to grant access
        start_after_deploy: Whether to start the app after deployment
        catalog_name: Optional catalog name for permission assignment
        job_ids: Optional list of job IDs for permission assignment
        progress_callback: Optional callback for resource status updates
        action_callback: Optional callback for current action updates
        
    Returns:
        DeploymentResult with deployment status and details
    """
    def notify(resource_id: str, status: str, message: str = ""):
        if progress_callback:
            progress_callback(resource_id, status, message)
    
    def set_action(action: str):
        if action_callback:
            action_callback(action)
    
    service_principal_id = None
    
    try:
        # Step 1: Find whl files if not provided
        set_action("Searching for whl files...")
        if whl_paths is None:
            log_info(f"\n📦 Searching for local whl files...")
            whl_paths = find_local_whl_files()
            
            if not whl_paths:
                notify("app_whls", "failed", "No whl files found")
                return DeploymentResult(
                    app_name=app_name,
                    app_url=None,
                    deployment_id=None,
                    app_path=None,
                    service_principal_id=None,
                    status="error",
                    message="No whl files found. Please provide paths to whl files or place them in the current directory or ./dist/",
                )
        
        log_info(f"   Found {len(whl_paths)} whl files:")
        for p in whl_paths:
            log_info(f"     • {p.name}")
        
        # Step 2: Create app folder in workspace
        set_action("Setting up app folder...")
        notify("app_folder", "in_progress")
        log_info(f"\n📁 Setting up app folder...")
        app_folder = setup_app_folder(workspace_client, workspace_path)
        notify("app_folder", "success", "Created")
        
        # Step 3: Upload whls to workspace
        set_action("Uploading whl files...")
        notify("app_whls", "in_progress")
        log_info(f"\n📤 Uploading whls to Workspace...")
        uploaded_paths = upload_whls_to_workspace(
            workspace_client, app_folder, whl_paths
        )
        notify("app_whls", "success", f"{len(whl_paths)} files")
        
        # Step 4: Create requirements.txt
        set_action("Creating deployment files...")
        notify("app_config", "in_progress")
        log_info(f"\n📝 Creating deployment files...")
        create_requirements_txt(workspace_client, app_folder, uploaded_paths)
        
        # Step 5: Create app.yml with LLM endpoint configuration
        create_app_yml(workspace_client, app_folder, llm_endpoint=serving_endpoint)
        notify("app_config", "success", "Created")
        
        # Step 6: Create or get the app
        set_action("Setting up Databricks App...")
        notify("app_create", "in_progress")
        log_info(f"\n📱 Setting up Databricks App...")
        app = get_or_create_app(
            workspace_client,
            app_name,
            serving_endpoint=serving_endpoint,
        )
        notify("app_create", "success", "Ready")
        
        # Step 7: Deploy the app
        set_action("Deploying app...")
        notify("app_deploy", "in_progress")
        log_info(f"\n🚀 Deploying app...")
        deployment = deploy_app(workspace_client, app.name, app_folder)
        notify("app_deploy", "success", f"ID: {deployment.deployment_id[:12]}...")
        
        # Step 8: Start/restart the app if requested
        # If app is already running, restart it to pick up new deployment
        app_url = None
        if start_after_deploy:
            set_action("Starting app (this may take a few minutes)...")
            notify("app_start", "in_progress")
            started_app = restart_app(workspace_client, app.name)
            app_url = started_app.url
            notify("app_start", "success", "Running")
        else:
            # Even if not starting, try to get the URL if app is already running
            notify("app_start", "skipped", "Not requested")
            try:
                current_app = workspace_client.apps.get(name=app.name)
                app_url = current_app.url
            except Exception:
                pass
        
        # Step 9: Get service principal and assign permissions
        set_action("Configuring permissions...")
        notify("app_permissions", "in_progress")
        log_info(f"\n🔐 Configuring permissions...")
        service_principal_id = get_app_service_principal(workspace_client, app.name)
        
        if service_principal_id:
            if catalog_name or job_ids:
                assign_app_permissions(
                    workspace_client=workspace_client,
                    app_name=app.name,
                    workspace_path=workspace_path,
                    catalog_name=catalog_name or "",
                    job_ids=job_ids or [],
                )
                notify("app_permissions", "success", "Assigned")
            else:
                log_info("   No catalog or jobs specified, skipping permission assignment")
                notify("app_permissions", "skipped", "No catalog/jobs")
        else:
            log_warning("   Could not get service principal ID, skipping permission assignment")
            notify("app_permissions", "failed", "No SP found")
        
        set_action("App deployment complete!")
        return DeploymentResult(
            app_name=app.name,
            app_url=app_url,
            deployment_id=deployment.deployment_id,
            app_path=app_folder,
            service_principal_id=service_principal_id,
            status="success",
            message=f"App deployed successfully. URL: {app_url or 'Not started'}",
        )
        
    except Exception as e:
        log_error(f"Deployment failed: {e}")
        return DeploymentResult(
            app_name=app_name,
            app_url=None,
            deployment_id=None,
            app_path=None,
            service_principal_id=service_principal_id,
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


def restart_app(
    workspace_client: WorkspaceClient,
    app_name: str,
) -> App:
    """Restart a Databricks App (stop then start).
    
    If the app is not running, just starts it.
    
    Args:
        workspace_client: Databricks workspace client
        app_name: Name of the app
        
    Returns:
        App object with updated status after restart
    """
    from databricks.sdk.service.apps import ComputeState
    
    # Check if app is running
    try:
        app = workspace_client.apps.get(name=app_name)
        is_running = (
            hasattr(app, 'compute_status') and 
            app.compute_status and
            hasattr(app.compute_status, 'state') and 
            app.compute_status.state == ComputeState.ACTIVE
        )
        
        if is_running:
            log_info(f"🔄 Restarting app: {app_name}")
            # Stop the app first
            stop_app(workspace_client, app_name)
    except Exception as e:
        log_debug(f"Could not check app state (will attempt start): {e}")
    
    # Start the app
    log_info(f"▶️  Starting app: {app_name}")
    result = workspace_client.apps.start_and_wait(name=app_name)
    log_info(f"✅ App started: {app_name}")
    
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
