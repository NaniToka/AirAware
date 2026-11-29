"""Open-Meteo Weather adapter with winter-smog stagnation and inversion risk assessment."""

import logging
from datetime import datetime, timezone
from typing import Any, Dict, Optional, Tuple

import httpx

from app.core.cache import app_cache
from app.core.config import get_settings
from app.core.exceptions import UpstreamUnavailableError
from app.core.http_client import fetch_json
from app.schemas.common import DataStatus, LocationRef
from app.schemas.environment import WeatherResponse
from app.services.air_quality import evaluate_freshness

logger = logging.getLogger(__name__)

WEATHER_SOURCE = "Open-Meteo Weather Forecast API"
WEATHER_REFERENCE = "https://open-meteo.com/en/docs"

WMO_WEATHER_LABELS: Dict[int, str] = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog / Haze",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    71: "Slight snow",
    80: "Rain showers",
    95: "Thunderstorm",
}


def assess_stagnation_risk(
    wind_speed_kmh: Optional[float],
    humidity_percent: Optional[float],
    temperature_c: Optional[float],
    pressure_hpa: Optional[float],
) -> Tuple[str, str]:
    """Assess atmospheric stagnation risk relevant to winter smog accumulation."""
    if wind_speed_kmh is None:
        return (
            "unknown",
            "Wind speed is unavailable; atmospheric dispersion conditions cannot be assessed.",
        )

    cool_air = temperature_c is not None and temperature_c <= 18.0
    high_humidity = humidity_percent is not None and humidity_percent >= 70.0
    high_pressure = pressure_hpa is not None and pressure_hpa >= 1016.0

    if wind_speed_kmh < 7.0 and (cool_air or high_humidity or high_pressure):
        return (
            "high",
            f"Calm winds ({wind_speed_kmh} km/h) combined with cool or humid conditions "
            "can trap pollutants near ground level (winter smog / temperature inversion risk).",
        )
    if wind_speed_kmh < 12.0:
        return (
            "moderate",
            f"Light winds ({wind_speed_kmh} km/h) provide limited pollutant dispersion; "
            "traffic corridors may accumulate higher concentrations.",
        )
    return (
        "low",
        f"Breezy conditions ({wind_speed_kmh} km/h) help disperse near-surface particulate matter.",
    )


def _float_or_none(val: Any) -> Optional[float]:
    if val is None:
        return None
    try:
        return round(float(val), 1)
    except (TypeError, ValueError):
        return None


async def get_weather(
    location: LocationRef,
    client: Optional[httpx.AsyncClient] = None,
) -> WeatherResponse:
    """Retrieve and normalize current weather telemetry for a location."""
    settings = get_settings()
    cache_key = f"wx:{location.latitude:.3f}:{location.longitude:.3f}"
    cached = app_cache.get(cache_key)
    if cached is not None:
        return WeatherResponse(**cached)

    retrieval_ts = datetime.now(timezone.utc).isoformat()
    params = {
        "latitude": location.latitude,
        "longitude": location.longitude,
        "current": (
            "temperature_2m,apparent_temperature,relative_humidity_2m,"
            "wind_speed_10m,wind_direction_10m,surface_pressure,precipitation,weather_code"
        ),
        "timezone": "UTC",
    }

    try:
        raw = await fetch_json(
            settings.open_meteo_weather_url,
            params=params,
            service_name="open_meteo_weather",
            client=client,
        )
    except UpstreamUnavailableError as exc:
        stale = app_cache.get_stale(cache_key)
        if stale is not None:
            stale["status"] = DataStatus.STALE.value
            stale["retrieval_timestamp"] = retrieval_ts
            return WeatherResponse(**stale)

        logger.warning("Weather API unavailable for %s: %s", location.name, exc.message)
        return WeatherResponse(
            location=location,
            weather_condition="Unavailable",
            stagnation_risk="unknown",
            stagnation_explanation="Weather service temporarily unreachable.",
            source=WEATHER_SOURCE,
            source_reference=WEATHER_REFERENCE,
            observation_timestamp=None,
            retrieval_timestamp=retrieval_ts,
            status=DataStatus.UNAVAILABLE,
        )

    current = raw.get("current", {}) or {}
    obs_ts = current.get("time")
    if obs_ts and "Z" not in obs_ts and "+" not in obs_ts:
        obs_ts = f"{obs_ts}:00+00:00" if len(obs_ts) == 16 else f"{obs_ts}+00:00"

    temp = _float_or_none(current.get("temperature_2m"))
    apparent = _float_or_none(current.get("apparent_temperature"))
    humidity = _float_or_none(current.get("relative_humidity_2m"))
    wind = _float_or_none(current.get("wind_speed_10m"))
    wind_dir = _float_or_none(current.get("wind_direction_10m"))
    pressure = _float_or_none(current.get("surface_pressure"))
    precip = _float_or_none(current.get("precipitation"))
    code = current.get("weather_code")
    condition = WMO_WEATHER_LABELS.get(int(code), "Variable") if code is not None else "Unknown"

    has_any = any(v is not None for v in (temp, humidity, wind, pressure))
    status, _ = evaluate_freshness(obs_ts, has_any_data=has_any)
    stagnation_risk, stagnation_explanation = assess_stagnation_risk(
        wind, humidity, temp, pressure
    )

    result = WeatherResponse(
        location=location,
        temperature_c=temp,
        apparent_temperature_c=apparent,
        humidity_percent=humidity,
        wind_speed_kmh=wind,
        wind_direction_deg=wind_dir,
        surface_pressure_hpa=pressure,
        precipitation_mm=precip,
        weather_condition=condition,
        stagnation_risk=stagnation_risk,
        stagnation_explanation=stagnation_explanation,
        source=WEATHER_SOURCE,
        source_reference=WEATHER_REFERENCE,
        observation_timestamp=obs_ts,
        retrieval_timestamp=retrieval_ts,
        status=status,
    )
    app_cache.set(cache_key, result.model_dump())
    return result
