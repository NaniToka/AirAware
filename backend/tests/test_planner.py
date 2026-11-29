"""Tests verifying that user preferences adapt the Personalized Daily Routine Planner."""

from app.schemas.common import AqiCategory, DataStatus, LocationRef
from app.schemas.decision import DailyPlannerRequest
from app.schemas.environment import (
    AirQualityResponse,
    PollutantReading,
    TrendsResponse,
    WeatherResponse,
)
from app.services.planner import generate_daily_plan


def test_user_preferences_shape_daily_plan():
    loc = LocationRef(
        id="delhi", name="New Delhi", country="India", latitude=28.61, longitude=77.21
    )
    aq = AirQualityResponse(
        location=loc,
        aqi=190,
        aqi_standard="US EPA AQI (Open-Meteo)",
        aqi_category=AqiCategory.POOR,
        category_label="Unhealthy (151-200)",
        health_advisory_summary="Limit outdoor activity.",
        dominant_pollutant="PM2_5",
        pollutants=[
            PollutantReading(
                code="pm2_5",
                label="PM2.5",
                value=96.0,
                unit="µg/m³",
                who_24h_guideline=15.0,
                exceeds_who_guideline=True,
                source="Open-Meteo",
                status=DataStatus.CURRENT,
            )
        ],
        source="Open-Meteo",
        source_reference="https://open-meteo.com",
        observation_timestamp="2026-11-29T06:00:00+00:00",
        retrieval_timestamp="2026-11-29T06:05:00+00:00",
        status=DataStatus.CURRENT,
    )
    wx = WeatherResponse(
        location=loc,
        temperature_c=14.0,
        humidity_percent=78.0,
        wind_speed_kmh=5.5,
        stagnation_risk="high",
        stagnation_explanation="Stagnant winter air.",
        source="Open-Meteo",
        source_reference="https://open-meteo.com",
        retrieval_timestamp="2026-11-29T06:05:00+00:00",
        status=DataStatus.CURRENT,
    )
    trends = TrendsResponse(
        location=loc,
        hours_requested=24,
        points=[],
        lowest_exposure_window="Nov 29 14:00 UTC",
        peak_pollution_window="Nov 29 06:00 UTC",
        source="Open-Meteo",
        retrieval_timestamp="2026-11-29T06:05:00+00:00",
        status=DataStatus.CURRENT,
    )

    student_req = DailyPlannerRequest(
        latitude=28.61,
        longitude=77.21,
        persona="student",
        commute_mode="two_wheeler",
        work_start_hour=9,
        work_end_hour=16,
        has_air_purifier=False,
    )
    prof_req = DailyPlannerRequest(
        latitude=28.61,
        longitude=77.21,
        persona="working_professional",
        commute_mode="metro_rail",
        work_start_hour=10,
        work_end_hour=19,
        has_air_purifier=True,
    )

    student_plan = generate_daily_plan(student_req, aq, wx, trends)
    prof_plan = generate_daily_plan(prof_req, aq, wx, trends)

    assert student_plan.persona == "student"
    assert prof_plan.persona == "working_professional"
    assert student_plan.slots[1].time_window != prof_plan.slots[1].time_window
    assert "n95" in student_plan.slots[1].guidance.lower()
    assert "air purifier" in prof_plan.slots[-1].guidance.lower()
