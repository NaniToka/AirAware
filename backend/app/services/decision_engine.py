"""Contextual Environmental Decision Engine (deterministic 6-step pipeline).

Rules decide. Data supports. AI explains. Validation checks.
"""

from typing import Any, Dict, List, Optional

from app.schemas.common import AqiCategory, DataStatus
from app.schemas.decision import DecisionEngineOutput, ExplainableRecommendation
from app.schemas.environment import AirQualityResponse, TrendsResponse, WeatherResponse


def evaluate_outdoor_activity(
    aqi_category: AqiCategory,
    activity_intensity: str,
    official_advisory: str,
    stagnation_risk: str,
) -> Dict[str, str]:
    """Evaluate outdoor activity suitability using deterministic category rules."""
    if official_advisory == "avoid_outdoor_activity":
        return {
            "recommendation": "indoor_alternative",
            "reason": "Current pollution category warrants avoiding strenuous outdoor exposure and checking municipal advisories.",
        }
    if aqi_category in {AqiCategory.POOR, AqiCategory.VERY_POOR, AqiCategory.SEVERE}:
        return {
            "recommendation": "reduce_outdoor_exposure",
            "reason": f"Air quality is classified as {aqi_category.value.replace('_', ' ')} and vigorous {activity_intensity} exertion increases inhaled dose.",
        }
    if aqi_category == AqiCategory.SENSITIVE:
        return {
            "recommendation": "limit_prolonged_exertion",
            "reason": "Sensitive groups and high-intensity exercise face elevated particulate exposure; shorten outdoor duration or shift indoors.",
        }
    if stagnation_risk == "high":
        return {
            "recommendation": "prefer_midday_ventilation_and_lighter_pace",
            "reason": "Calm, cool stagnation conditions can trap vehicle exhaust near street level.",
        }
    if aqi_category == AqiCategory.UNKNOWN:
        return {
            "recommendation": "review_local_advisory",
            "reason": "Verified AQI index is currently unavailable; review individual pollutant readings before outdoor exertion.",
        }
    return {
        "recommendation": "proceed_with_awareness",
        "reason": "Current readings fall in good or moderate range; stay clear of heavy roadside exhaust corridors.",
    }


def _confidence_label(status: DataStatus, aqi: Optional[int]) -> str:
    if status == DataStatus.UNAVAILABLE:
        return "low (live telemetry unavailable)"
    if status == DataStatus.STALE:
        return "low-moderate (cached reading older than freshness threshold)"
    if status == DataStatus.DELAYED or aqi is None:
        return "moderate (partial or delayed telemetry)"
    return "high (current verified upstream reading)"


def run_decision_engine(
    air_quality: AirQualityResponse,
    weather: WeatherResponse,
    user_context: Optional[Dict[str, Any]] = None,
    trends: Optional[TrendsResponse] = None,
) -> DecisionEngineOutput:
    """Execute the 6-step Contextual Environmental Decision Engine pipeline."""
    ctx = user_context or {}
    persona = str(ctx.get("persona", "family"))
    commute_mode = str(ctx.get("commute_mode", "public_bus"))
    activity_intensity = str(ctx.get("intensity", "moderate"))
    has_purifier = bool(ctx.get("has_air_purifier", False))
    cooking_smoke = str(ctx.get("cooking_smoke_level", "moderate"))

    pm25_reading = next((p for p in air_quality.pollutants if p.code == "pm2_5"), None)
    pm25_val = pm25_reading.value if pm25_reading else None

    # Step 1: Context collection
    step1 = {
        "step": 1,
        "name": "Context collection",
        "summary": (
            f"Location={air_quality.location.name}, persona={persona}, "
            f"commute={commute_mode}, intensity={activity_intensity}, purifier={has_purifier}"
        ),
    }

    # Step 2: Data validation
    missing_pollutants = [p.code for p in air_quality.pollutants if p.value is None]
    step2 = {
        "step": 2,
        "name": "Data validation",
        "summary": (
            f"status={air_quality.status.value}, aqi={air_quality.aqi}, "
            f"pm25={pm25_val}, missing_pollutants={missing_pollutants}"
        ),
    }

    # Step 3: Situation classification
    cat = air_quality.aqi_category
    official_action = (
        "avoid_outdoor_activity"
        if cat in {AqiCategory.VERY_POOR, AqiCategory.SEVERE}
        else "caution"
        if cat in {AqiCategory.SENSITIVE, AqiCategory.POOR}
        else "normal"
    )
    lowest_window = trends.lowest_exposure_window if trends else None
    step3 = {
        "step": 3,
        "name": "Situation classification",
        "summary": (
            f"category={cat.value}, stagnation={weather.stagnation_risk}, "
            f"official_advisory={official_action}, lowest_window={lowest_window or 'n/a'}"
        ),
    }

    # Step 4: Deterministic recommendations
    confidence = _confidence_label(air_quality.status, air_quality.aqi)
    aqi_evidence = (
        f"{air_quality.aqi_standard}: {air_quality.aqi} ({air_quality.category_label})"
        if air_quality.aqi is not None
        else "Source AQI unavailable; evaluated from individual pollutant measurements."
    )
    pm25_evidence = (
        f"PM2.5 is {pm25_val} µg/m³ (WHO 24h guideline: 15 µg/m³)."
        if pm25_val is not None
        else "PM2.5 reading currently unavailable."
    )
    outdoor_eval = evaluate_outdoor_activity(
        cat, activity_intensity, official_action, weather.stagnation_risk
    )

    recommendations: List[ExplainableRecommendation] = [
        ExplainableRecommendation(
            rule_id="RULE_OUTDOOR_EXPOSURE",
            category="outdoor_activity",
            title="Outdoor Activity & Exercise Guidance",
            recommendation=outdoor_eval["recommendation"].replace("_", " ").capitalize(),
            evidence=f"{aqi_evidence} {pm25_evidence}",
            reason=outdoor_eval["reason"],
            confidence=confidence,
            limitation="Ambient city-grid data cannot capture hyperlocal micro-environments beside idling traffic.",
            alternative=(
                f"Target lower-exposure window around {lowest_window} or choose indoor stretching/yoga."
                if lowest_window
                else "Choose an indoor exercise routine during peak smog hours."
            ),
            priority="high"
            if cat in {AqiCategory.POOR, AqiCategory.VERY_POOR, AqiCategory.SEVERE}
            else "medium",
        )
    ]

    # Rule 2: Commute exposure & low-emission routing
    if commute_mode in {"two_wheeler", "walking", "bicycle"} and cat in {
        AqiCategory.SENSITIVE,
        AqiCategory.POOR,
        AqiCategory.VERY_POOR,
        AqiCategory.SEVERE,
    }:
        commute_rec = (
            "Switch open-air two-wheeler/active commute to enclosed public transit or carpool during severe pollution."
        )
        commute_alt = "If transit is unavailable, travel off-peak away from arterial highways and wear a well-fitted N95/KN95 respirator."
        commute_priority = "high"
    else:
        commute_rec = (
            "Prefer metro, electric bus, or carpooling to cut per-passenger tailpipe emissions."
        )
        commute_alt = "Combine errands into one trip or work/study remotely when feasible."
        commute_priority = "medium"

    recommendations.append(
        ExplainableRecommendation(
            rule_id="RULE_COMMUTE_EXPOSURE",
            category="commute",
            title="Commute Exposure & Lower-Emission Travel",
            recommendation=commute_rec,
            evidence=f"Active commute mode: {commute_mode.replace('_', ' ')}; {aqi_evidence}",
            reason="Roadside corridors concentrate vehicle exhaust and resuspended dust, especially during rush hours.",
            confidence=confidence,
            limitation="AirAware cannot guarantee a pollution-free route without street-level mobile sensors.",
            alternative=commute_alt,
            priority=commute_priority,
        )
    )

    # Rule 3: Indoor air & ventilation timing
    if cat in {AqiCategory.POOR, AqiCategory.VERY_POOR, AqiCategory.SEVERE} or (
        pm25_val is not None and pm25_val > 35.0
    ):
        indoor_rec = (
            "Keep exterior windows closed during peak morning/evening smog; run HEPA filtration if available and use kitchen exhaust when cooking."
        )
        indoor_alt = "If cooking creates smoke and windows must stay shut, run an exhaust hood and damp-mop dust instead of dry sweeping."
        indoor_priority = "high"
    else:
        indoor_rec = (
            "Cross-ventilate briefly during cleaner afternoon wind hours, especially while cooking."
        )
        indoor_alt = "Avoid indoor combustion sources such as incense or unfiltered biomass smoke."
        indoor_priority = "medium"

    recommendations.append(
        ExplainableRecommendation(
            rule_id="RULE_INDOOR_VENTILATION",
            category="indoor_air",
            title="Indoor Ventilation & Source Control",
            recommendation=indoor_rec,
            evidence=f"{pm25_evidence} Weather stagnation risk: {weather.stagnation_risk}; cooking smoke: {cooking_smoke}.",
            reason="Outdoor particulate matter infiltrates indoors, while indoor cooking fumes add fine particles when ventilation is restricted.",
            confidence=confidence,
            limitation="Without a home indoor air sensor, AirAware estimates indoor risk from outdoor levels and household inputs rather than measuring indoor PM2.5.",
            alternative=indoor_alt,
            priority=indoor_priority,
        )
    )

    # Rule 4: Winter stagnation awareness if applicable
    if weather.stagnation_risk in {"high", "moderate"}:
        recommendations.append(
            ExplainableRecommendation(
                rule_id="RULE_WINTER_SMOG_STAGNATION",
                category="weather_context",
                title="Winter Smog Inversion & Dispersion Alert",
                recommendation="Expect slower pollutant clearing in early morning and late evening; schedule essential errands for warmer afternoon hours.",
                evidence=(
                    f"Wind={weather.wind_speed_kmh} km/h, Temp={weather.temperature_c} °C, "
                    f"Humidity={weather.humidity_percent}%."
                ),
                reason=weather.stagnation_explanation,
                confidence=confidence,
                limitation="Boundary-layer inversion height is inferred from surface wind, temperature, and pressure.",
                alternative="Monitor hourly trend shifts before ventilating rooms or planning family outdoor play.",
                priority="high" if weather.stagnation_risk == "high" else "medium",
            )
        )

    step4 = {
        "step": 4,
        "name": "Recommendation generation",
        "summary": f"Generated {len(recommendations)} deterministic explainable rules.",
    }
    step5 = {
        "step": 5,
        "name": "AI explanation handoff",
        "summary": "Passing verified telemetry and rule outputs to GenAI narrator without allowing ungrounded numbers.",
    }
    safety_constraints = [
        "Do not invent or alter live AQI, pollutant, or weather measurements.",
        "Do not diagnose respiratory or cardiovascular conditions.",
        "Do not claim indoor PM2.5 is measured without an indoor sensor.",
        "Do not claim individual trip changes directly reduce city-wide AQI.",
        "Preserve observation timestamps and mark stale/unavailable data clearly.",
    ]
    step6 = {
        "step": 6,
        "name": "Safety validation gates",
        "summary": f"Enforcing {len(safety_constraints)} mandatory grounding and safety checks.",
    }

    return DecisionEngineOutput(
        location=air_quality.location,
        situation_category=cat,
        stagnation_risk=weather.stagnation_risk,
        data_status=air_quality.status,
        official_advisory_action=official_action,
        lowest_exposure_window=lowest_window,
        recommendations=recommendations,
        trace_steps=[step1, step2, step3, step4, step5, step6],
        safety_constraints=safety_constraints,
    )
