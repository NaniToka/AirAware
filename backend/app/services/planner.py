"""Adaptive Personalized Daily Routine Planner service."""

import uuid
from datetime import datetime, timezone
from typing import List, Optional

from app.schemas.common import AqiCategory
from app.schemas.decision import (
    DailyPlannerRequest,
    DailyPlannerResponse,
    RoutineSlot,
)
from app.schemas.environment import AirQualityResponse, TrendsResponse, WeatherResponse
from app.services.decision_engine import run_decision_engine


def _format_hour(hour_24: int) -> str:
    suffix = "AM" if hour_24 < 12 else "PM"
    hour_12 = hour_24 % 12 or 12
    return f"{hour_12}:00 {suffix}"


def _build_routine_slots(
    req: DailyPlannerRequest,
    air_quality: AirQualityResponse,
    weather: WeatherResponse,
    trends: TrendsResponse,
) -> List[RoutineSlot]:
    cat = air_quality.aqi_category
    severe_or_poor = cat in {
        AqiCategory.POOR,
        AqiCategory.VERY_POOR,
        AqiCategory.SEVERE,
    }
    sensitive_or_worse = severe_or_poor or cat == AqiCategory.SENSITIVE
    lowest_win = trends.lowest_exposure_window or "mid-afternoon (around 2:00-4:00 PM)"
    commute_start = max(0, req.work_start_hour - 1)
    commute_return = min(23, req.work_end_hour)

    aqi_note = (
        f"{air_quality.aqi_standard}: {air_quality.aqi}"
        if air_quality.aqi is not None
        else "Source AQI unavailable; relying on pollutant readings"
    )

    slots: List[RoutineSlot] = [
        RoutineSlot(
            time_window="6:30 AM – 7:30 AM",
            phase="Morning Check & Conditioning",
            action_title="Review Morning Smog & Ventilation Readiness",
            guidance=(
                "Keep windows closed during cool early-morning stagnation; run indoor filtration if available and check live hourly trends before stepping out."
                if sensitive_or_worse or weather.stagnation_risk == "high"
                else "Check updated morning AQI before outdoor exercise and open windows briefly if outdoor dust is low."
            ),
            exposure_level="elevated" if sensitive_or_worse else "moderate",
            low_emission_alternative="Batch morning tea/breakfast cooking under an active exhaust hood to keep indoor PM2.5 down.",
            evidence_note=f"{aqi_note}; wind {weather.wind_speed_kmh} km/h ({weather.stagnation_risk} stagnation).",
        ),
        RoutineSlot(
            time_window=f"{_format_hour(commute_start)} – {_format_hour(req.work_start_hour)}",
            phase="Morning Commute",
            action_title=(
                f"Adjust {req.commute_mode.replace('_', ' ').title()} Commute"
            ),
            guidance=(
                "High traffic emissions coincide with cooler morning air. Prefer enclosed public metro/bus or carpool; if riding a two-wheeler or walking, wear a snug N95/KN95 mask and avoid idling intersections."
                if sensitive_or_worse and req.commute_mode in {"two_wheeler", "walking", "bicycle"}
                else f"Continue planned {req.commute_mode.replace('_', ' ')} commute; choose shaded side streets away from heavy diesel traffic where possible."
            ),
            exposure_level="high" if sensitive_or_worse else "moderate",
            low_emission_alternative="Swap solo petrol trips for metro, bus, or carpooling to reduce per-km tailpipe emissions.",
            evidence_note=f"Commute duration ~{req.commute_duration_minutes} min; persona: {req.persona}.",
        ),
        RoutineSlot(
            time_window=f"{_format_hour(req.work_start_hour)} – 1:00 PM",
            phase="Midday Work / Study Block",
            action_title="Follow Indoor Exposure-Reduction Practices",
            guidance=(
                "Stay in filtered or closed-window indoor rooms when outdoor haze persists; hydrate regularly and place seating away from street-facing open vents."
                if severe_or_poor
                else "Keep workspace air fresh; use brief cross-ventilation only if outdoor readings remain moderate or good."
            ),
            exposure_level="low-moderate",
            low_emission_alternative="Coordinate remote meetings or combine errands near campus/office to avoid an extra midday trip.",
            evidence_note="Indoor concentration depends on filtration and sealing; no indoor sensor telemetry is assumed.",
        ),
        RoutineSlot(
            time_window="2:00 PM – 4:30 PM",
            phase="Afternoon Activity Window",
            action_title=f"Adapt {req.outdoor_activity_preference.title()} Plan",
            guidance=(
                "Shift vigorous workouts indoors (home bodyweight, yoga, indoor gym) while ambient pollution remains unhealthy."
                if severe_or_poor
                else f"Best modeled lower-exposure window is near {lowest_win}. Keep intensity moderate and stop if throat or airway irritation occurs."
            ),
            exposure_level="low" if not severe_or_poor else "indoor-recommended",
            low_emission_alternative="Walk or cycle short errands only when AQI stays below unhealthy thresholds.",
            evidence_note=f"Lowest modeled exposure window: {lowest_win}.",
        ),
        RoutineSlot(
            time_window=f"{_format_hour(commute_return)} – {_format_hour(min(23, commute_return + 1))}",
            phase="Evening Return",
            action_title="Navigate Evening Peak Traffic & Cooling",
            guidance=(
                "Evening cooling traps vehicle exhaust near street level. Take enclosed transit if available, leave a few minutes off peak if your schedule allows, and wash hands/face upon returning home."
                if sensitive_or_worse
                else "Check evening readings before walking home; choose quieter residential paths away from arterial roads."
            ),
            exposure_level="elevated" if sensitive_or_worse else "moderate",
            low_emission_alternative="Combine grocery or pharmacy stops along your return route instead of making a second cold-start vehicle trip.",
            evidence_note=f"Observation status: {air_quality.status.value}.",
        ),
        RoutineSlot(
            time_window="8:30 PM – 10:30 PM",
            phase="Night Indoor Air Reset",
            action_title="Prepare Cleaner Sleeping Environment",
            guidance=(
                "Use damp dusting instead of dry sweeping, keep bedroom windows closed during overnight winter smog buildup, and run a clean-filter air purifier on low/sleep mode."
                if req.has_air_purifier
                else "Avoid burning incense or candles indoors, wipe floors with a damp cloth, and keep bedroom doors/windows sealed when outdoor haze builds overnight."
            ),
            exposure_level="indoor-controlled",
            low_emission_alternative="Unplug standby electronics and prep tomorrow's transit/carpool plan to skip last-minute solo driving.",
            evidence_note="Indoor actions reduce indoor particulate buildup but do not substitute for measured home AQI sensors.",
        ),
    ]
    return slots


def generate_daily_plan(
    req: DailyPlannerRequest,
    air_quality: AirQualityResponse,
    weather: WeatherResponse,
    trends: TrendsResponse,
    plan_id: Optional[str] = None,
) -> DailyPlannerResponse:
    """Build an adaptive, explainable daily routine anchored to live data."""
    decision = run_decision_engine(
        air_quality=air_quality,
        weather=weather,
        user_context={
            "persona": req.persona,
            "commute_mode": req.commute_mode,
            "intensity": "vigorous"
            if req.outdoor_activity_preference.lower() in {"running", "jogging", "cycling", "football"}
            else "moderate",
            "has_air_purifier": req.has_air_purifier,
        },
        trends=trends,
    )
    slots = _build_routine_slots(req, air_quality, weather, trends)
    today_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    aqi_desc = (
        f"AQI {air_quality.aqi} ({air_quality.category_label})"
        if air_quality.aqi is not None
        else f"{air_quality.category_label}"
    )
    summary = (
        f"Adaptive {req.persona.replace('_', ' ')} plan for {air_quality.location.name} "
        f"under {aqi_desc} and {weather.stagnation_risk} atmospheric stagnation risk."
    )

    return DailyPlannerResponse(
        plan_id=plan_id or str(uuid.uuid4()),
        plan_date=today_str,
        location=air_quality.location,
        persona=req.persona,
        aqi_snapshot=air_quality.aqi,
        aqi_category=air_quality.aqi_category,
        data_status=air_quality.status,
        summary=summary,
        slots=slots,
        decision_output=decision,
        ai_narrative=None,
        used_fallback=True,
        disclaimer=(
            "This routine combines live environmental data with transparent exposure-reduction rules. "
            "It does not constitute medical advice or guarantee pollution-free travel corridors."
        ),
    )
