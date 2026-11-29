"""End-to-end FastAPI route validation, health, and workflow tests."""

from app.schemas.common import AqiCategory, DataStatus, LocationRef
from app.schemas.environment import (
    AirQualityResponse,
    PollutantReading,
    TrendsResponse,
    WeatherResponse,
)


def _mock_env(monkeypatch, module_prefix: str):
    async def fake_aq(location: LocationRef, include_stations: bool = True, client=None):
        return AirQualityResponse(
            location=location,
            aqi=174,
            aqi_standard="US EPA AQI (Open-Meteo)",
            aqi_category=AqiCategory.POOR,
            category_label="Unhealthy (151-200)",
            health_advisory_summary="Reduce prolonged outdoor exertion.",
            dominant_pollutant="PM2_5",
            pollutants=[
                PollutantReading(
                    code="pm2_5",
                    label="PM2.5",
                    value=88.5,
                    unit="µg/m³",
                    who_24h_guideline=15.0,
                    exceeds_who_guideline=True,
                    source="Open-Meteo",
                    observation_timestamp="2026-11-29T06:00:00+00:00",
                    status=DataStatus.CURRENT,
                )
            ],
            source="Open-Meteo Air Quality API",
            source_reference="https://open-meteo.com",
            observation_timestamp="2026-11-29T06:00:00+00:00",
            retrieval_timestamp="2026-11-29T06:05:00+00:00",
            status=DataStatus.CURRENT,
        )

    async def fake_wx(location: LocationRef, client=None):
        return WeatherResponse(
            location=location,
            temperature_c=14.5,
            humidity_percent=76.0,
            wind_speed_kmh=5.2,
            surface_pressure_hpa=1018.0,
            weather_condition="Fog / Haze",
            stagnation_risk="high",
            stagnation_explanation="Calm inversion conditions.",
            source="Open-Meteo Weather API",
            source_reference="https://open-meteo.com",
            observation_timestamp="2026-11-29T06:00:00+00:00",
            retrieval_timestamp="2026-11-29T06:05:00+00:00",
            status=DataStatus.CURRENT,
        )

    async def fake_trends(location: LocationRef, hours: int = 48, client=None):
        return TrendsResponse(
            location=location,
            hours_requested=hours,
            points=[],
            lowest_exposure_window="Nov 29 14:00 UTC",
            peak_pollution_window="Nov 29 06:00 UTC",
            source="Open-Meteo",
            retrieval_timestamp="2026-11-29T06:05:00+00:00",
            status=DataStatus.CURRENT,
        )

    monkeypatch.setattr(f"{module_prefix}.get_air_quality", fake_aq)
    if module_prefix != "app.api.environment":
        monkeypatch.setattr(f"{module_prefix}.get_weather", fake_wx)
        monkeypatch.setattr(f"{module_prefix}.get_trends", fake_trends)


def test_health_and_security_headers(client):
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"
    assert res.headers["X-Content-Type-Options"] == "nosniff"
    assert res.headers["X-Frame-Options"] == "DENY"


def test_invalid_coordinates_are_rejected(client):
    bad_lat = client.get("/api/v1/air-quality?latitude=140&longitude=77")
    assert bad_lat.status_code == 422
    assert bad_lat.json()["error"]["code"] == "request_validation_error"

    bad_lon = client.get("/api/v1/weather?latitude=28&longitude=-240")
    assert bad_lon.status_code == 422


def test_full_planner_indoor_and_impact_endpoints(client, monkeypatch):
    _mock_env(monkeypatch, "app.api.planner")
    _mock_env(monkeypatch, "app.api.indoor")

    session = client.post("/api/v1/auth/session").json()
    headers = {"Authorization": f"Bearer {session['access_token']}"}

    plan_res = client.post(
        "/api/v1/planner/generate",
        json={
            "latitude": 28.6139,
            "longitude": 77.209,
            "location_name": "New Delhi",
            "persona": "student",
            "commute_mode": "two_wheeler",
        },
        headers=headers,
    )
    assert plan_res.status_code == 200
    assert len(plan_res.json()["slots"]) == 6

    today_res = client.get("/api/v1/planner/today", headers=headers)
    assert today_res.status_code == 200
    assert today_res.json()["plan_id"] == plan_res.json()["plan_id"]

    indoor_res = client.post(
        "/api/v1/indoor/guidance",
        json={
            "latitude": 28.6139,
            "longitude": 77.209,
            "has_air_purifier": False,
            "has_kitchen_exhaust": True,
        },
    )
    assert indoor_res.status_code == 200
    assert "sensor" in indoor_res.json()["sensor_limitation_notice"].lower()

    impact_res = client.post(
        "/api/v1/impact/calculate",
        json={
            "current_mode": "petrol_car_solo",
            "alternative_mode": "public_bus",
            "distance_km": 12.0,
            "trips_per_week": 10,
        },
        headers=headers,
    )
    assert impact_res.status_code == 200
    assert impact_res.json()["savings_per_trip_kg"] > 0
    assert impact_res.json()["saved_estimate_id"] is not None

    history_res = client.get("/api/v1/impact/history", headers=headers)
    assert history_res.status_code == 200
    assert len(history_res.json()) == 1


def test_account_register_and_login_flow(client):
    reg = client.post(
        "/api/v1/auth/register",
        json={
            "email": "family@example.com",
            "password": "StrongPassword123!",
            "display_name": "Family User",
            "preferred_language": "hi",
        },
    )
    assert reg.status_code == 201
    assert reg.json()["is_anonymous"] is False

    login = client.post(
        "/api/v1/auth/login",
        json={"email": "family@example.com", "password": "StrongPassword123!"},
    )
    assert login.status_code == 200
    assert login.json()["preferred_language"] == "hi"
