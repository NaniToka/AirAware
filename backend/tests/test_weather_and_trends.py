"""Tests for Open-Meteo Weather stagnation diagnostics and Trends analytics."""

from datetime import datetime, timezone

import httpx
import pytest

from app.schemas.common import DataStatus, LocationRef
from app.services.trends import get_trends
from app.services.weather import assess_stagnation_risk, get_weather


def test_stagnation_risk_identifies_winter_inversion():
    risk, explanation = assess_stagnation_risk(
        wind_speed_kmh=4.5,
        humidity_percent=82.0,
        temperature_c=9.0,
        pressure_hpa=1020.0,
    )
    assert risk == "high"
    assert "inversion" in explanation.lower()


@pytest.mark.asyncio
async def test_weather_and_trends_parse_hourly_exposure_windows():
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M")

    def weather_handler(_req: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={
                "current": {
                    "time": now_iso,
                    "temperature_2m": 12.4,
                    "apparent_temperature": 11.2,
                    "relative_humidity_2m": 79,
                    "wind_speed_10m": 5.1,
                    "wind_direction_10m": 290,
                    "surface_pressure": 1018.5,
                    "precipitation": 0.0,
                    "weather_code": 45,
                }
            },
        )

    def trends_handler(_req: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={
                "hourly": {
                    "time": ["2026-11-29T05:00", "2026-11-29T14:00", "2026-11-29T21:00"],
                    "us_aqi": [220, 128, 205],
                    "pm2_5": [140.0, 46.0, 128.0],
                    "pm10": [210.0, 88.0, 190.0],
                    "nitrogen_dioxide": [65.0, 28.0, 58.0],
                    "ozone": [18.0, 62.0, 22.0],
                }
            },
        )

    loc = LocationRef(
        id="delhi", name="New Delhi", country="India", latitude=28.61, longitude=77.21
    )
    async with httpx.AsyncClient(transport=httpx.MockTransport(weather_handler)) as w_client:
        wx = await get_weather(loc, client=w_client)
    assert wx.status == DataStatus.CURRENT
    assert wx.stagnation_risk == "high"
    assert wx.weather_condition == "Fog / Haze"

    async with httpx.AsyncClient(transport=httpx.MockTransport(trends_handler)) as t_client:
        tr = await get_trends(loc, hours=24, client=t_client)
    assert tr.status == DataStatus.CURRENT
    assert len(tr.points) == 3
    assert "14:00" in (tr.lowest_exposure_window or "")
    assert "05:00" in (tr.peak_pollution_window or "")
