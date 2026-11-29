"""Tests for Open-Meteo Air Quality parsing, freshness/staleness, and missing data."""

from datetime import datetime, timedelta, timezone

import httpx
import pytest

from app.core.cache import app_cache
from app.schemas.common import AqiCategory, DataStatus, LocationRef
from app.services.air_quality import evaluate_freshness, get_air_quality


def test_freshness_marks_stale_readings():
    old_ts = (datetime.now(timezone.utc) - timedelta(hours=18)).isoformat()
    status, notice = evaluate_freshness(old_ts, has_any_data=True)
    assert status == DataStatus.STALE
    assert notice is not None and "stale" in notice.lower()


def test_freshness_marks_delayed_readings():
    delayed_ts = (datetime.now(timezone.utc) - timedelta(hours=5)).isoformat()
    status, notice = evaluate_freshness(delayed_ts, has_any_data=True)
    assert status == DataStatus.DELAYED
    assert notice is not None


@pytest.mark.asyncio
async def test_valid_aqi_and_missing_pollutants_do_not_crash():
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M")

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={
                "current": {
                    "time": now_iso,
                    "us_aqi": 168,
                    "pm2_5": 78.4,
                    "pm10": None,
                    "nitrogen_dioxide": 42.1,
                    "sulphur_dioxide": None,
                    "ozone": 31.0,
                    "carbon_monoxide": 540.0,
                }
            },
        )

    transport = httpx.MockTransport(handler)
    loc = LocationRef(
        id="delhi", name="New Delhi", country="India", latitude=28.61, longitude=77.21
    )
    async with httpx.AsyncClient(transport=transport) as client:
        res = await get_air_quality(loc, include_stations=False, client=client)

    assert res.aqi == 168
    assert res.aqi_category == AqiCategory.POOR
    assert res.is_synthetic_aqi is False
    pm10 = next(p for p in res.pollutants if p.code == "pm10")
    assert pm10.value is None
    assert pm10.status == DataStatus.UNAVAILABLE


@pytest.mark.asyncio
async def test_missing_aqi_never_manufactures_synthetic_aqi():
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M")

    def handler(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={
                "current": {
                    "time": now_iso,
                    "us_aqi": None,
                    "pm2_5": 62.0,
                    "pm10": 110.0,
                }
            },
        )

    transport = httpx.MockTransport(handler)
    loc = LocationRef(
        id="test", name="Test City", country="IN", latitude=20.0, longitude=78.0
    )
    async with httpx.AsyncClient(transport=transport) as client:
        res = await get_air_quality(loc, include_stations=False, client=client)

    assert res.aqi is None
    assert res.is_synthetic_aqi is False
    assert res.aqi_category == AqiCategory.POOR
    assert "without fabricating AQI" in (res.data_notice or "")


@pytest.mark.asyncio
async def test_upstream_failure_returns_unavailable_without_crashing():
    app_cache.clear()

    def handler(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(503, json={"error": "down"})

    transport = httpx.MockTransport(handler)
    loc = LocationRef(
        id="down-city", name="Down City", country="IN", latitude=18.5, longitude=73.8
    )
    async with httpx.AsyncClient(transport=transport) as client:
        res = await get_air_quality(loc, include_stations=False, client=client)

    assert res.status == DataStatus.UNAVAILABLE
    assert res.aqi is None
    assert res.data_notice is not None
