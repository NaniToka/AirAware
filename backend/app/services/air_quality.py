"""Open-Meteo Air Quality integration with strict provenance, freshness, and missing-data rules."""

import logging
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple

import httpx

from app.core.cache import app_cache
from app.core.config import get_settings
from app.core.exceptions import UpstreamUnavailableError
from app.core.http_client import fetch_json
from app.schemas.common import AqiCategory, DataStatus, LocationRef, StationReading
from app.schemas.environment import AirQualityResponse, PollutantReading
from app.services.aqi_standards import (
    POLLUTANT_METADATA,
    classify_from_pm25_fallback,
    classify_us_aqi,
)
from app.services.city_catalog import SPATIAL_ZONE_OFFSETS, haversine_km

logger = logging.getLogger(__name__)

AIR_QUALITY_SOURCE = "Open-Meteo Air Quality API (CAMS / Global Model)"
AIR_QUALITY_REFERENCE = "https://open-meteo.com/en/docs/air-quality-api"


def parse_iso_utc(timestamp_str: Optional[str]) -> Optional[datetime]:
    """Parse an ISO-8601 timestamp string into an aware UTC datetime."""
    if not timestamp_str:
        return None
    try:
        cleaned = timestamp_str.replace("Z", "+00:00")
        parsed = datetime.fromisoformat(cleaned)
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)
        return parsed.astimezone(timezone.utc)
    except ValueError:
        return None


def evaluate_freshness(
    observation_ts: Optional[str],
    has_any_data: bool,
    from_stale_cache: bool = False,
) -> Tuple[DataStatus, Optional[str]]:
    """Determine freshness DataStatus and human-readable notice."""
    if not has_any_data:
        return (
            DataStatus.UNAVAILABLE,
            "Upstream environmental measurements are currently unavailable.",
        )
    if from_stale_cache:
        return (
            DataStatus.STALE,
            "Upstream API temporarily unreachable; showing last verified cached reading.",
        )
    obs_dt = parse_iso_utc(observation_ts)
    if obs_dt is None:
        return (
            DataStatus.DELAYED,
            "Observation timestamp could not be verified; treat timing cautiously.",
        )
    settings = get_settings()
    age_hours = (datetime.now(timezone.utc) - obs_dt).total_seconds() / 3600.0
    if age_hours > max(settings.stale_threshold_hours * 2, 12):
        return (
            DataStatus.STALE,
            f"Latest reading is {age_hours:.1f} hours old and marked stale.",
        )
    if age_hours > 3.0:
        return (
            DataStatus.DELAYED,
            f"Latest reading is {age_hours:.1f} hours old.",
        )
    return DataStatus.CURRENT, None


def _safe_float(value: Any) -> Optional[float]:
    if value is None:
        return None
    try:
        num = float(value)
        return round(num, 2)
    except (TypeError, ValueError):
        return None


def _safe_int(value: Any) -> Optional[int]:
    if value is None:
        return None
    try:
        return int(round(float(value)))
    except (TypeError, ValueError):
        return None


def _find_dominant_pollutant(pollutants: List[PollutantReading]) -> Optional[str]:
    """Identify the pollutant with highest ratio against its WHO 24h guideline."""
    best_code: Optional[str] = None
    best_ratio = 0.0
    for item in pollutants:
        if item.value is None or not item.who_24h_guideline:
            continue
        ratio = item.value / item.who_24h_guideline
        if ratio > best_ratio:
            best_ratio = ratio
            best_code = item.code.upper()
    return best_code


def _build_pollutant_readings(
    current: Dict[str, Any],
    obs_timestamp: Optional[str],
) -> List[PollutantReading]:
    readings: List[PollutantReading] = []
    for api_key, meta in POLLUTANT_METADATA.items():
        val = _safe_float(current.get(api_key))
        guideline = meta["who_24h_guideline"]
        exceeds = (
            val > float(guideline)
            if (val is not None and guideline is not None)
            else None
        )
        readings.append(
            PollutantReading(
                code=str(meta["code"]),
                label=str(meta["label"]),
                value=val,
                unit=str(meta["unit"]),
                who_24h_guideline=float(guideline) if guideline is not None else None,
                exceeds_who_guideline=exceeds,
                source=AIR_QUALITY_SOURCE,
                observation_timestamp=obs_timestamp,
                status=DataStatus.CURRENT if val is not None else DataStatus.UNAVAILABLE,
            )
        )
    return readings


async def fetch_nearby_zone_readings(
    location: LocationRef,
    client: Optional[httpx.AsyncClient] = None,
) -> List[StationReading]:
    """Fetch real Open-Meteo grid points around the target city in a single batched call."""
    settings = get_settings()
    lats = [round(location.latitude + d_lat, 4) for _, _, d_lat, _ in SPATIAL_ZONE_OFFSETS]
    lons = [round(location.longitude + d_lon, 4) for _, _, _, d_lon in SPATIAL_ZONE_OFFSETS]

    try:
        payload = await fetch_json(
            settings.open_meteo_air_quality_url,
            params={
                "latitude": ",".join(str(x) for x in lats),
                "longitude": ",".join(str(x) for x in lons),
                "current": "us_aqi,pm2_5",
                "timezone": "UTC",
            },
            service_name="open_meteo_air_quality_grid",
            client=client,
        )
    except UpstreamUnavailableError:
        return []

    items = payload if isinstance(payload, list) else [payload]
    stations: List[StationReading] = []
    for idx, meta in enumerate(SPATIAL_ZONE_OFFSETS):
        if idx >= len(items) or not isinstance(items[idx], dict):
            continue
        zone_id, zone_label, _, _ = meta
        current = items[idx].get("current", {}) or {}
        aqi = _safe_int(current.get("us_aqi"))
        pm25 = _safe_float(current.get("pm2_5"))
        category, _, _ = (
            classify_us_aqi(aqi) if aqi is not None else classify_from_pm25_fallback(pm25)
        )
        stations.append(
            StationReading(
                station_id=f"{location.id}-{zone_id}",
                name=f"{location.name} - {zone_label}",
                latitude=lats[idx],
                longitude=lons[idx],
                us_aqi=aqi,
                pm25=pm25,
                category=category,
                source_type="open_meteo_spatial_grid",
                distance_km=haversine_km(
                    location.latitude, location.longitude, lats[idx], lons[idx]
                ),
            )
        )
    return stations


async def get_air_quality(
    location: LocationRef,
    include_stations: bool = True,
    client: Optional[httpx.AsyncClient] = None,
) -> AirQualityResponse:
    """Retrieve and normalize live air-quality telemetry for a validated location."""
    settings = get_settings()
    cache_key = f"aq:{location.latitude:.3f}:{location.longitude:.3f}:{int(include_stations)}"
    cached = app_cache.get(cache_key)
    if cached is not None:
        return AirQualityResponse(**cached)

    retrieval_ts = datetime.now(timezone.utc).isoformat()
    params = {
        "latitude": location.latitude,
        "longitude": location.longitude,
        "current": (
            "us_aqi,european_aqi,pm2_5,pm10,nitrogen_dioxide,"
            "sulphur_dioxide,ozone,carbon_monoxide"
        ),
        "timezone": "UTC",
    }

    try:
        raw = await fetch_json(
            settings.open_meteo_air_quality_url,
            params=params,
            service_name="open_meteo_air_quality",
            client=client,
        )
        if isinstance(raw, list):
            raw = raw[0] if raw else {}
    except UpstreamUnavailableError as exc:
        stale = app_cache.get_stale(cache_key)
        if stale is not None:
            stale["status"] = DataStatus.STALE.value
            stale["retrieval_timestamp"] = retrieval_ts
            stale["data_notice"] = (
                "Live air-quality feed unreachable; displaying cached reading marked stale."
            )
            return AirQualityResponse(**stale)

        logger.warning("Air quality unavailable for %s: %s", location.name, exc.message)
        return AirQualityResponse(
            location=location,
            aqi=None,
            aqi_standard="US EPA AQI (Unavailable)",
            aqi_category=AqiCategory.UNKNOWN,
            category_label="Unavailable",
            health_advisory_summary=(
                "Live air-quality telemetry could not be retrieved. Check local government "
                "pollution advisories before strenuous outdoor activity."
            ),
            dominant_pollutant=None,
            pollutants=_build_pollutant_readings({}, None),
            source=AIR_QUALITY_SOURCE,
            source_reference=AIR_QUALITY_REFERENCE,
            observation_timestamp=None,
            retrieval_timestamp=retrieval_ts,
            status=DataStatus.UNAVAILABLE,
            is_synthetic_aqi=False,
            data_notice=exc.message,
            nearby_stations=[],
        )

    current = raw.get("current", {}) or {}
    obs_ts = current.get("time")
    if obs_ts and "Z" not in obs_ts and "+" not in obs_ts:
        obs_ts = f"{obs_ts}:00+00:00" if len(obs_ts) == 16 else f"{obs_ts}+00:00"

    pollutants = _build_pollutant_readings(current, obs_ts)
    us_aqi = _safe_int(current.get("us_aqi"))
    pm25_val = next((p.value for p in pollutants if p.code == "pm2_5"), None)
    has_any = us_aqi is not None or any(p.value is not None for p in pollutants)

    status, freshness_notice = evaluate_freshness(obs_ts, has_any_data=has_any)

    if us_aqi is not None:
        category, category_label, advisory = classify_us_aqi(us_aqi)
        aqi_standard = "US EPA AQI (Open-Meteo)"
        notice = freshness_notice
    else:
        category, category_label, advisory = classify_from_pm25_fallback(pm25_val)
        aqi_standard = "US EPA AQI Unavailable (Individual Pollutants Shown)"
        missing_aqi_msg = (
            "Source AQI index was omitted; displaying individual pollutant values without fabricating AQI."
        )
        notice = f"{freshness_notice} {missing_aqi_msg}".strip() if freshness_notice else missing_aqi_msg

    stations = (
        await fetch_nearby_zone_readings(location, client=client)
        if include_stations
        else []
    )

    result = AirQualityResponse(
        location=location,
        aqi=us_aqi,
        aqi_standard=aqi_standard,
        aqi_category=category,
        category_label=category_label,
        health_advisory_summary=advisory,
        dominant_pollutant=_find_dominant_pollutant(pollutants),
        pollutants=pollutants,
        source=AIR_QUALITY_SOURCE,
        source_reference=AIR_QUALITY_REFERENCE,
        observation_timestamp=obs_ts,
        retrieval_timestamp=retrieval_ts,
        status=status,
        is_synthetic_aqi=False,
        data_notice=notice,
        nearby_stations=stations,
    )
    app_cache.set(cache_key, result.model_dump())
    return result
