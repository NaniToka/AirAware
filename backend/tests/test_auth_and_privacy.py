"""Security & privacy tests verifying user isolation and secret hygiene."""


def test_users_cannot_access_other_users_private_preferences_or_chats(client, monkeypatch):
    # Create two isolated user sessions
    session_a = client.post("/api/v1/auth/session").json()
    session_b = client.post("/api/v1/auth/session").json()

    headers_a = {"Authorization": f"Bearer {session_a['access_token']}"}
    headers_b = {"Authorization": f"Bearer {session_b['access_token']}"}

    # User A updates private preferences
    pref_a = client.get("/api/v1/preferences", headers=headers_a).json()
    pref_a["persona"] = "older_adult"
    pref_a["commute_mode"] = "metro_rail"
    put_res = client.put("/api/v1/preferences", json=pref_a, headers=headers_a)
    assert put_res.status_code == 200

    # User B should still have default preferences, isolated from User A
    pref_b = client.get("/api/v1/preferences", headers=headers_b).json()
    assert pref_b["persona"] != "older_adult"

    # Mock environmental upstreams so assistant creates a persisted session for User A
    async def fake_aq(location, include_stations=True, client=None):
        from app.schemas.common import AqiCategory, DataStatus
        from app.schemas.environment import AirQualityResponse, PollutantReading

        return AirQualityResponse(
            location=location,
            aqi=145,
            aqi_standard="US EPA AQI (Open-Meteo)",
            aqi_category=AqiCategory.SENSITIVE,
            category_label="Unhealthy for Sensitive Groups",
            health_advisory_summary="Caution",
            pollutants=[
                PollutantReading(
                    code="pm2_5",
                    label="PM2.5",
                    value=52.0,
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

    async def fake_wx(location, client=None):
        from app.schemas.common import DataStatus
        from app.schemas.environment import WeatherResponse

        return WeatherResponse(
            location=location,
            temperature_c=16.0,
            humidity_percent=65.0,
            wind_speed_kmh=8.0,
            stagnation_risk="moderate",
            stagnation_explanation="Moderate wind.",
            source="Open-Meteo",
            source_reference="https://open-meteo.com",
            retrieval_timestamp="2026-11-29T06:00:00+00:00",
            status=DataStatus.CURRENT,
        )

    async def fake_trends(location, hours=48, client=None):
        from app.schemas.common import DataStatus
        from app.schemas.environment import TrendsResponse

        return TrendsResponse(
            location=location,
            hours_requested=hours,
            points=[],
            source="Open-Meteo",
            retrieval_timestamp="2026-11-29T06:00:00+00:00",
            status=DataStatus.CURRENT,
        )

    monkeypatch.setattr("app.api.assistant.get_air_quality", fake_aq)
    monkeypatch.setattr("app.api.assistant.get_weather", fake_wx)
    monkeypatch.setattr("app.api.assistant.get_trends", fake_trends)

    chat_res = client.post(
        "/api/v1/assistant/chat",
        json={"message": "Should I open my windows?"},
        headers=headers_a,
    )
    assert chat_res.status_code == 200
    session_id = chat_res.json()["session_id"]

    # User B must receive 403 Forbidden when attempting to read or append to User A's chat session
    read_forbidden = client.get(
        f"/api/v1/assistant/sessions/{session_id}", headers=headers_b
    )
    assert read_forbidden.status_code == 403

    append_forbidden = client.post(
        "/api/v1/assistant/chat",
        json={"message": "Hijack attempt", "session_id": session_id},
        headers=headers_b,
    )
    assert append_forbidden.status_code == 403


def test_unauthenticated_access_to_private_routes_is_rejected(client):
    assert client.get("/api/v1/preferences").status_code == 401
    assert client.get("/api/v1/assistant/sessions").status_code == 401
    assert client.get("/api/v1/planner/today").status_code == 401


def test_oversized_preferences_payload_rejected_and_login_unknown_email_fails_cleanly(client):
    session = client.post("/api/v1/auth/session").json()
    headers = {"Authorization": f"Bearer {session['access_token']}"}
    pref = client.get("/api/v1/preferences", headers=headers).json()

    pref["indoor_resources"] = {f"key_{idx}": idx for idx in range(25)}
    rejected = client.put("/api/v1/preferences", json=pref, headers=headers)
    assert rejected.status_code == 422

    login_err = client.post(
        "/api/v1/auth/login",
        json={"email": "nobody-registered@example.com", "password": "wrong-password-123"},
    )
    assert login_err.status_code == 401
