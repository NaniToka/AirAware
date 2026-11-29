"""Tests verifying unified Render SPA serving alongside FastAPI API routes."""

from pathlib import Path

from fastapi.testclient import TestClient

from app.core.config import get_settings
from app.main import create_app


def test_unified_spa_serves_index_html_when_dist_exists(tmp_path: Path, monkeypatch):
    dist_dir = tmp_path / "dist"
    assets_dir = dist_dir / "assets"
    assets_dir.mkdir(parents=True)
    (dist_dir / "index.html").write_text(
        "<!DOCTYPE html><html><body><div id='root'>AirAware</div></body></html>",
        encoding="utf-8",
    )
    (assets_dir / "app.js").write_text("console.log('ok');", encoding="utf-8")

    monkeypatch.setenv("FRONTEND_DIST_DIR", str(dist_dir))
    get_settings.cache_clear()

    app = create_app()
    with TestClient(app) as client:
        root_res = client.get("/")
        assert root_res.status_code == 200
        assert "AirAware" in root_res.text

        asset_res = client.get("/assets/app.js")
        assert asset_res.status_code == 200
        assert "console.log" in asset_res.text

        health_res = client.get("/health")
        assert health_res.status_code == 200
        assert health_res.json()["status"] == "ok"

    get_settings.cache_clear()
