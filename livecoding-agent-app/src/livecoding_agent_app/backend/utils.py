from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException
from .config import conf
from .logger import logger


def add_not_found_handler(app: FastAPI):
    """Add a 404 handler that supports SPA routing."""
    async def http_exception_handler(request: Request, exc: StarletteHTTPException):
        logger.info(
            f"HTTP exception handler called for request {request.url.path} with status code {exc.status_code}"
        )
        if exc.status_code == 404:
            path = request.url.path
            accept = request.headers.get("accept", "")

            is_api = path.startswith(conf.api_prefix)
            
            # Check if this is a browser page navigation (GET with text/html accept)
            # OR if it's a GET request for a known frontend route (SPA routes)
            is_get = request.method == "GET"
            wants_html = "text/html" in accept
            is_get_page_nav = is_get and wants_html

            # Heuristic: if the last path segment looks like a file (has a dot), don't SPA-fallback
            looks_like_asset = "." in path.split("/")[-1]
            
            # Known SPA routes that should always serve index.html
            known_spa_routes = ["/monitor", "/history", "/settings", "/generate", "/eval"]
            is_spa_route = any(path.startswith(route) for route in known_spa_routes)

            logger.debug(
                f"SPA routing check: path={path}, is_api={is_api}, is_get={is_get}, "
                f"wants_html={wants_html}, looks_like_asset={looks_like_asset}, is_spa_route={is_spa_route}"
            )

            if (not is_api) and is_get and (not looks_like_asset) and (wants_html or is_spa_route):
                # Let the SPA router handle it
                logger.info(f"Serving index.html for SPA route: {path}")
                return FileResponse(conf.static_assets_path / "index.html")
        # Default: return the original HTTP error (JSON 404 for API, etc.)
        return JSONResponse({"detail": exc.detail}, status_code=exc.status_code)

    app.exception_handler(StarletteHTTPException)(http_exception_handler)
