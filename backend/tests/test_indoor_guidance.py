"""Tests verifying Indoor Air Quality guidance and explicit non-sensor disclosure."""

from app.schemas.common import AqiCategory, DataStatus, LocationRef
from app.schemas.environment import AirQualityResponse, PollutantReading, WeatherResponse
from app.schemas.lifestyle import IndoorGuidanceRequest
from app.services.indoor_guidance import SENSOR_LIMITATION_NOTICE, build_indoor_guidance


def test_indoor_guidance_discloses_missing_sensor_and_adapts_to_household():
    loc = LocationRef(
        id="delhi", name="New Delhi", country="India", latitude=28.61, longitude=77.21
    )
    aq = AirQualityResponse(
        location=loc,
        aqi=220,
        aqi_standard="US EPA AQI (Open-Meteo)",
        aqi_category=AqiCategory.VERY_POOR,
        category_label="Very Unhealthy",
        health_advisory_summary="Avoid outdoor exertion.",
        pollutants=[
            PollutantReading(
                code="pm2_5",
                label="PM2.5",
                value=150.0,
                unit="µg/m³",
                source="Open-Meteo",
                status=DataStatus.CURRENT,
            )
        ],
        source="Open-Meteo",
        source_reference="https://open-meteo.com",
        retrieval_timestamp="2026-11-29T06:00:00+00:00",
        status=DataStatus.CURRENT,
    )
    wx = WeatherResponse(
        location=loc,
        wind_speed_kmh=4.0,
        temperature_c=12.0,
        humidity_percent=80.0,
        stagnation_risk="high",
        stagnation_explanation="Inversion risk.",
        source="Open-Meteo",
        source_reference="https://open-meteo.com",
        retrieval_timestamp="2026-11-29T06:00:00+00:00",
        status=DataStatus.CURRENT,
    )

    req = IndoorGuidanceRequest(
        latitude=28.61,
        longitude=77.21,
        has_air_purifier=False,
        has_kitchen_exhaust=False,
        cooking_smoke_level="high",
        uses_incense_or_candles=True,
    )
    res = build_indoor_guidance(req, aq, wx)

    assert res.sensor_limitation_notice == SENSOR_LIMITATION_NOTICE
    assert "closed" in res.ventilation_verdict.lower()
    topics = {item.topic for item in res.guidance_items}
    assert {"ventilation", "filtration", "cooking_pollution", "dust_management", "indoor_sources"} == topics
    source_item = next(i for i in res.guidance_items if i.topic == "indoor_sources")
    assert "incense" in source_item.recommendation.lower()
