"""FastAPI application entry point with unified Render SPA serving."""

import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api import assistant, auth, environment, impact, indoor, planner, preferences
from app.core.config import get_settings
from app.core.database import init_db
from app.core.exceptions import register_exception_handlers
from app.core.http_client import close_shared_http_client
from app.core.logging import configure_logging
from app.core.middleware import SecurityAndRateLimitMiddleware

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Initialize resources at startup and close shared HTTP pools on shutdown."""
    settings = get_settings()
    configure_logging("DEBUG" if settings.debug else "INFO")
    init_db()
    logger.info("%s initialized (env=%s)", settings.app_name, settings.app_env)
    try:
        yield
    finally:
        await close_shared_http_client()


def create_app() -> FastAPI:
    """Construct and configure the AirAware AI FastAPI application."""
    settings = get_settings()
    app = FastAPI(
        title="AirAware AI API",
        description="Context-aware environmental decision-support and sustainable lifestyle assistant API.",
        version="1.0.0",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=("*" not in settings.cors_origins),
        allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        allow_headers=["Authorization", "Content-Type", "X-Session-Token", "X-Request-ID"],
    )
    app.add_middleware(SecurityAndRateLimitMiddleware)
    register_exception_handlers(app)

    api_prefix = "/api/v1"
    app.include_router(auth.router, prefix=api_prefix)
    app.include_router(environment.router, prefix=api_prefix)
    app.include_router(preferences.router, prefix=api_prefix)
    app.include_router(planner.router, prefix=api_prefix)
    app.include_router(indoor.router, prefix=api_prefix)
    app.include_router(impact.router, prefix=api_prefix)
    app.include_router(assistant.router, prefix=api_prefix)

    @app.get("/health", tags=["health"])
    @app.get("/api/v1/health", tags=["health"])
    def health_check():
        """Health endpoint used by Render and container readiness probes."""
        return {
            "status": "ok",
            "service": settings.app_name,
            "environment": settings.app_env,
            "genai_configured": bool(settings.gemini_api_key.strip()),
        }

    # Unified Render deployment: serve built React SPA if frontend/dist exists
    dist_path = Path(settings.frontend_dist_dir)
    if dist_path.is_dir() and (dist_path / "index.html").is_file():
        assets_dir = dist_path / "assets"
        if assets_dir.is_dir():
            app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="assets")

        @app.get("/{full_path:path}", include_in_schema=False)
        def serve_spa(full_path: str):
            candidate = (dist_path / full_path).resolve()
            if full_path and candidate.is_file() and candidate.is_relative_to(dist_path.resolve()):
                return FileResponse(str(candidate))
            return FileResponse(str(dist_path / "index.html"))

    return app


app = create_app()
