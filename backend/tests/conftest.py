"""Shared Pytest fixtures using isolated temporary SQLite databases and mocked upstreams."""

import os
import tempfile
from pathlib import Path
from typing import Generator

import pytest
from fastapi.testclient import TestClient

# Configure isolated test environment before importing app modules
_tmp_dir = tempfile.mkdtemp(prefix="airaware_test_")
os.environ["DATABASE_URL"] = f"sqlite:///{Path(_tmp_dir) / 'test_airaware.db'}"
os.environ["SECRET_KEY"] = "test-secret-key-at-least-32-chars-long"
os.environ["GEMINI_API_KEY"] = ""
os.environ["APP_ENV"] = "test"

from app.core.cache import app_cache  # noqa: E402
from app.core.config import get_settings  # noqa: E402
from app.core.database import Base, engine  # noqa: E402
from app.core.middleware import rate_limiter  # noqa: E402
from app.main import create_app  # noqa: E402


@pytest.fixture(autouse=True)
def reset_state() -> Generator[None, None, None]:
    """Ensure clean database tables, cache, and rate limiters per test."""
    get_settings.cache_clear()
    app_cache.clear()
    rate_limiter.reset()
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield


@pytest.fixture()
def client() -> Generator[TestClient, None, None]:
    """Return a FastAPI TestClient wired to a fresh isolated database."""
    app = create_app()
    with TestClient(app) as test_client:
        yield test_client
