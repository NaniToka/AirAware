"""Tests for the 6-step Contextual Environmental Decision Engine."""

from app.schemas.common import AqiCategory, DataStatus, LocationRef
from app.schemas.environment import AirQualityResponse, PollutantReading, WeatherResponse
from app.services.decision_engine import run_decision_engine


def _sample_aq(aqi: int, cat: AqiCategory, pm25: float) -> AirQualityResponse:
    loc = LocationRef(
        id="delhi", name="New Delhi", country="India", latitude=28.61, longitude=77.21
    )
    return AirQualityResponse(
        location=loc,
        aqi=aqi,
        aqi_standard="US EPA AQI (Open-Meteo)",
        aqi_category=cat,
        category_label="Very Unhealthy" if aqi > 200 else "Good",
        health_advisory_summary="Advisory summary",
        dominant_pollutant="PM2_5",
        pollutants=[
            PollutantReading(
                code="pm2_5",
                label="PM2.5",
                value=pm25,
                unit="µg/m³",
                who_24h_guideline=15.0,
                exceeds_who_guideline=pm25 > 15.0,
                source="Open-Meteo",
                observation_timestamp="2026-11-29T06:00:00+00:00",
                status=DataStatus.CURRENT,
            )
        ],
        source="Open-Meteo",
        source_reference="https://open-meteo.com",
        observation_timestamp="2026-11-29T06:00:00+00:00",
        retrieval_timestamp="2026-11-29T06:05:00+00:00",
        status=DataStatus.CURRENT,
    )


def _sample_wx(wind: float, temp: float) -> WeatherResponse:
    loc = LocationRef(
        id="delhi", name="New Delhi", country="India", latitude=28.61, longitude=77.21
    )
    return WeatherResponse(
        location=loc,
        temperature_c=temp,
        humidity_percent=82.0,
        wind_speed_kmh=wind,
        surface_pressure_hpa=1018.0,
        stagnation_risk="high" if wind < 7 else "low",
        stagnation_explanation="Calm inversion trap" if wind < 7 else "Breezy dispersion",
        source="Open-Meteo",
        source_reference="https://open-meteo.com",
        observation_timestamp="2026-11-29T06:00:00+00:00",
        retrieval_timestamp="2026-11-29T06:05:00+00:00",
        status=DataStatus.CURRENT,
    )


def test_decision_engine_triggers_winter_smog_and_commute_protection():
    aq = _sample_aq(aqi=265, cat=AqiCategory.VERY_POOR, pm25=185.0)
    wx = _sample_wx(wind=4.2, temp=11.0)
    output = run_decision_engine(
        aq,
        wx,
        user_context={"persona": "student", "commute_mode": "two_wheeler"},
    )

    assert len(output.trace_steps) == 6
    assert output.official_advisory_action == "avoid_outdoor_activity"
    rule_ids = {rec.rule_id for rec in output.recommendations}
    assert "RULE_OUTDOOR_EXPOSURE" in rule_ids
    assert "RULE_COMMUTE_EXPOSURE" in rule_ids
    assert "RULE_INDOOR_VENTILATION" in rule_ids
    assert "RULE_WINTER_SMOG_STAGNATION" in rule_ids
    commute_rec = next(r for r in output.recommendations if r.rule_id == "RULE_COMMUTE_EXPOSURE")
    assert "enclosed public transit" in commute_rec.recommendation.lower()
