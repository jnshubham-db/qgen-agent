from pathlib import Path
from typing import Annotated, Optional

from databricks.sdk import WorkspaceClient
from dotenv import load_dotenv
from fastapi import Header

_project_root = Path(__file__).parent.parent.parent.parent
_env_file = _project_root / ".env"
if _env_file.exists():
    load_dotenv(dotenv_path=_env_file)
else:
    load_dotenv()

# Cached workspace client for non-OBO use
_workspace_client: Optional[WorkspaceClient] = None


def get_workspace_client() -> WorkspaceClient:
    """Get a Databricks WorkspaceClient using environment-based authentication.
    
    Uses environment variables for authentication:
    - DATABRICKS_HOST or DATABRICKS_CONFIG_PROFILE
    - DATABRICKS_TOKEN or profile-based auth
    
    The client is cached for reuse.
    """
    global _workspace_client
    
    if _workspace_client is None:
        _workspace_client = WorkspaceClient()
    
    return _workspace_client


def resolve_interviewer_email(headers: dict) -> str:
    """Resolve interviewer email from request headers or Databricks WorkspaceClient."""
    email = headers.get("x-forwarded-email", "")
    if email:
        return email
    try:
        ws = get_workspace_client()
        me = ws.current_user.me()
        return me.user_name or me.display_name or ""
    except Exception:
        return ""


def get_obo_ws(
    token: Annotated[str | None, Header(alias="X-Forwarded-Access-Token")] = None,
) -> WorkspaceClient:
    """
    Returns a Databricks Workspace client with authentication on behalf of user.
    If the request contains an X-Forwarded-Access-Token header, on behalf of user authentication is used.

    Example usage:
    @api.get("/items/")
    async def read_items(obo_ws: Annotated[WorkspaceClient, Depends(get_obo_ws)]):
        # do something with the obo_ws
        ...
    """
    if not token:
        raise ValueError(
            "OBO token is not provided in the header X-Forwarded-Access-Token"
        )

    return WorkspaceClient(token=token, auth_type="pat")
