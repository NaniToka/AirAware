"""Tests for Render DATABASE_URL normalization, rate limiting, and knowledge search."""

from app.core.config import Settings
from app.core.middleware import SlidingWindowRateLimiter


def test_render_postgres_url_normalization():
    s1 = Settings(database_url="postgres://user:pass@host:5432/airaware")
    assert s1.database_url == "postgresql+psycopg://user:pass@host:5432/airaware"

    s2 = Settings(database_url="postgresql://user:pass@host:5432/airaware")
    assert s2.database_url == "postgresql+psycopg://user:pass@host:5432/airaware"


def test_sliding_window_rate_limiter_enforces_limit():
    limiter = SlidingWindowRateLimiter(window_seconds=60)
    assert limiter.allow("client-1", 2) == (True, 0)
    assert limiter.allow("client-1", 2) == (True, 0)
    allowed, retry_after = limiter.allow("client-1", 2)
    assert allowed is False
    assert retry_after >= 1


def test_knowledge_search_endpoint_returns_citations(client):
    res = client.get("/api/v1/knowledge/search?q=winter+inversion+pm2.5")
    assert res.status_code == 200
    items = res.json()
    assert len(items) >= 1
    assert all("reference_url" in item and "source" in item for item in items)
