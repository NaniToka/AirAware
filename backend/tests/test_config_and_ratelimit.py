"""Tests for Render DATABASE_URL normalization, cache bounds, rate limiting, and security headers."""

from app.core.cache import HybridTTLCache
from app.core.config import Settings
from app.core.middleware import SlidingWindowRateLimiter


def test_render_postgres_url_normalization():
    s1 = Settings(database_url="postgres://user:pass@host:5432/airaware")
    assert s1.database_url == "postgresql+psycopg://user:pass@host:5432/airaware"

    s2 = Settings(database_url="postgresql://user:pass@host:5432/airaware")
    assert s2.database_url == "postgresql+psycopg://user:pass@host:5432/airaware"


def test_production_mode_replaces_default_placeholder_secret():
    prod_settings = Settings(app_env="production")
    assert prod_settings.is_production is True
    assert prod_settings.secret_key != "airaware-dev-secret-change-in-production"
    assert len(prod_settings.secret_key) >= 32


def test_sliding_window_rate_limiter_enforces_limit_and_evicts_excess_buckets():
    limiter = SlidingWindowRateLimiter(window_seconds=60, max_buckets=64)
    assert limiter.allow("client-1", 2) == (True, 0)
    assert limiter.allow("client-1", 2) == (True, 0)
    allowed, retry_after = limiter.allow("client-1", 2)
    assert allowed is False
    assert retry_after >= 1

    for idx in range(90):
        limiter.allow(f"bulk-{idx}", 5)
    assert len(limiter._buckets) <= 64


def test_bounded_ttl_cache_evicts_lru_entries():
    cache = HybridTTLCache(max_entries=32)
    for idx in range(25):
        cache.set(f"city-{idx}", {"idx": idx}, ttl_seconds=120)
    assert len(cache._memory) <= 32
    assert cache.get("city-24") == {"idx": 24}
    assert cache.get_stale("city-24") == {"idx": 24}


def test_csp_and_security_headers_attached(client):
    res = client.get("/health")
    assert res.status_code == 200
    assert res.headers["Cross-Origin-Opener-Policy"] == "same-origin"
    assert res.headers["Cross-Origin-Resource-Policy"] == "same-origin"
    assert "Content-Security-Policy" in res.headers
    assert "https://tile.openstreetmap.org" in res.headers["Content-Security-Policy"]


def test_knowledge_search_endpoint_returns_citations(client):
    res = client.get("/api/v1/knowledge/search?q=winter+inversion+pm2.5")
    assert res.status_code == 200
    items = res.json()
    assert len(items) >= 1
    assert all("reference_url" in item and "source" in item for item in items)
