"""Historical pollution trends and short-range hourly exposure-window analytics."""

import logging
from datetime import datetime, timezone
from typing import Any, List, Optional

import httpx

from app.core.cache import app_cache
from app.core.config import get_settings
from app.core.exceptions import UpstreamUnavailableError
from app.core.http_client import fetch_json
from app.schemas.common import DataStatus, LocationRef
from app.schemas.environment import HourlyTrendPoint, TrendsResponse

logger = logging.getLogger(__name__)


def _index_value(values: List[Any], idx: int, as_int: bool = False):
    if idx >= len(values):
        return None
    val = values[idx]
    if val is None:
        return None
    try:
        return int(round(float(val))) if as_int else round(float(val), 2)
    except (TypeError, ValueError):
        return None


def _identify_exposure_windows(points: List[HourlyTrendPoint]) -> tuple[Optional[str], Optional[str]]:
    """Identify lowest-AQI and peak-AQI hours from available readings."""
    scored = [
        (p.us_aqi if p.us_aqi is not None else p.pm25, p)
        for p in points
        if p.us_aqi is not None or p.pm25 is not None
    ]
    if not scored:
        return None, None
    best = min(scored, key=lambda pair: float(pair[0]))[1]
    worst = max(scored, key=lambda pair: float(pair[0]))[1]
    return best.hour_label, worst.hour_label


async def get_trends(
    location: LocationRef,
    hours: int = 48,
    client: Optional[httpx.AsyncClient] = None,
) -> TrendsResponse:
    """Retrieve hourly air-quality history and short-horizon forecast."""
    clamped_hours = max(12, min(hours, 96))
    cache_key = f"trends:{location.latitude:.3f}:{location.longitude:.3f}:{clamped_hours}"
    cached = app_cache.get(cache_key)
    if cached is not None:
        return TrendsResponse(**cached)

    settings = get_settings()
    retrieval_ts = datetime.now(timezone.utc).isoformat()
    past_days = 2 if clamped_hours <= 48 else 3

    try:
        raw = await fetch_json(
            settings.open_meteo_air_quality_url,
            params={
                "latitude": location.latitude,
                "longitude": location.longitude,
                "hourly": "us_aqi,pm2_5,pm10,nitrogen_dioxide,ozone",
                "past_days": past_days,
                "forecast_days": 2,
                "timezone": "UTC",
            },
            service_name="open_meteo_air_quality_trends",
            client=client,
        )
        if isinstance(raw, list):
            raw = raw[0] if raw else {}
    except UpstreamUnavailableError as exc:
        stale = app_cache.get_stale(cache_key)
        if stale is not None:
            stale["status"] = DataStatus.STALE.value
            stale["retrieval_timestamp"] = retrieval_ts
            return TrendsResponse(**stale)
        logger.warning("Trends unavailable for %s: %s", location.name, exc.message)
        return TrendsResponse(
            location=location,
            hours_requested=clamped_hours,
            points=[],
            source="Open-Meteo Air Quality API",
            retrieval_timestamp=retrieval_ts,
            status=DataStatus.UNAVAILABLE,
        )

    hourly = raw.get("hourly", {}) or {}
    times = hourly.get("time", []) or []
    us_aqi_arr = hourly.get("us_aqi", []) or []
    pm25_arr = hourly.get("pm2_5", []) or []
    pm10_arr = hourly.get("pm10", []) or []
    no2_arr = hourly.get("nitrogen_dioxide", []) or []
    o3_arr = hourly.get("ozone", []) or []

    now_utc = datetime.now(timezone.utc)
    points: List[HourlyTrendPoint] = []
    start_idx = max(0, len(times) - clamped_hours)

    for idx in range(start_idx, len(times)):
        ts = str(times[idx])
        iso_ts = f"{ts}:00+00:00" if len(ts) == 16 else ts
        try:
            dt = datetime.fromisoformat(iso_ts.replace("Z", "+00:00"))
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            is_forecast = dt > now_utc
            hour_label = dt.strftime("%b %d %H:%M UTC")
        except ValueError:
            is_forecast = False
            hour_label = ts

        points.append(
            HourlyTrendPoint(
                timestamp=iso_ts,
                hour_label=hour_label,
                us_aqi=_index_value(us_aqi_arr, idx, as_int=True),
                pm25=_index_value(pm25_arr, idx),
                pm10=_index_value(pm10_arr, idx),
                no2=_index_value(no2_arr, idx),
                o3=_index_value(o3_arr, idx),
                is_forecast=is_forecast,
            )
        )

    lowest_win, peak_win = _identify_exposure_windows(points)
    result = TrendsResponse(
        location=location,
        hours_requested=clamped_hours,
        points=points,
        lowest_exposure_window=lowest_win,
        peak_pollution_window=peak_win,
        source="Open-Meteo Air Quality API",
        retrieval_timestamp=retrieval_ts,
        status=DataStatus.CURRENT if points else DataStatus.UNAVAILABLE,
    )
    app_cache.set(cache_key, result.model_dump(), ttl_seconds=900)
    return result
