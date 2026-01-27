#!/usr/bin/env python
"""Generate OpenAPI schema from FastAPI app."""

import json
from pathlib import Path

from fastapi.openapi.utils import get_openapi

from livecoding_agent_app.backend.app import app


def main():
    """Generate OpenAPI JSON schema and write to project root."""
    openapi_schema = get_openapi(
        title=app.title,
        version="0.1.0",
        routes=app.routes,
    )
    
    # Write to project root (4 levels up from this script)
    project_root = Path(__file__).parent.parent.parent.parent.parent
    output_path = project_root / "openapi.json"
    
    with open(output_path, "w") as f:
        json.dump(openapi_schema, f, indent=2)
    
    print(f"OpenAPI schema written to {output_path}")


if __name__ == "__main__":
    main()
