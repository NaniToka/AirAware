"""Context-aware Indoor Air Quality Assistant service."""

from typing import List, Optional

from app.schemas.common import AqiCategory
from app.schemas.environment import AirQualityResponse, TrendsResponse, WeatherResponse
from app.schemas.lifestyle import (
    IndoorGuidanceItem,
    IndoorGuidanceRequest,
    IndoorGuidanceResponse,
)

SENSOR_LIMITATION_NOTICE = (
    "Important limitation: AirAware AI does not have live indoor air-quality sensor readings "
    "for your home. These recommendations represent context-aware indoor air-quality guidance "
    "derived from outdoor conditions and your household inputs, not measured indoor PM2.5."
)


def build_indoor_guidance(
    req: IndoorGuidanceRequest,
    air_quality: AirQualityResponse,
    weather: WeatherResponse,
    trends: Optional[TrendsResponse] = None,
) -> IndoorGuidanceResponse:
    """Generate household-specific indoor air quality guidance."""
    pm25_val = next(
        (p.value for p in air_quality.pollutants if p.code == "pm2_5"), None
    )
    cat = air_quality.aqi_category
    poor_outdoor = cat in {
        AqiCategory.SENSITIVE,
        AqiCategory.POOR,
        AqiCategory.VERY_POOR,
        AqiCategory.SEVERE,
    } or (pm25_val is not None and pm25_val > 35.0)

    best_window = trends.lowest_exposure_window if trends else None

    if poor_outdoor:
        ventilation_verdict = "Keep windows closed during smog peaks; ventilate briefly only during cleaner midday hours."
        timing_advice = (
            f"If needed for fresh air or cooking clearance, limit cross-ventilation to 10-15 min near {best_window}."
            if best_window
            else "Wait until afternoon breeze picks up (>10 km/h) before briefly cracking windows."
        )
    else:
        ventilation_verdict = "Natural cross-ventilation is generally favorable today, away from busy road surges."
        timing_advice = "Open opposite windows for 20-30 minutes during late morning or afternoon to flush indoor CO₂ and cooking VOCs."

    if not req.can_control_windows:
        timing_advice += " Because window control is limited, seal door gaps with draft stoppers and rely on internal air circulation."

    items: List[IndoorGuidanceItem] = [
        IndoorGuidanceItem(
            topic="ventilation",
            title="Window Opening & Ventilation Timing",
            recommendation=ventilation_verdict,
            timing_advice=timing_advice,
            reason=(
                f"Outdoor PM2.5 is {pm25_val} µg/m³ ({air_quality.category_label}) with {weather.stagnation_risk} stagnation."
                if pm25_val is not None
                else f"Outdoor status is {air_quality.category_label}; match ventilation to local wind dispersion."
            ),
            low_cost_hack="Place rolled damp towels or weatherstripping along leaky window frames during winter smog episodes.",
            priority="high" if poor_outdoor else "medium",
        )
    ]

    if req.has_air_purifier:
        purifier_rec = (
            "Run your HEPA purifier continuously in the most occupied room (living room by day, bedroom at night) with doors closed."
        )
        purifier_hack = "Check pre-filter dust weekly and vacuum/wash only the reusable pre-filter mesh; never wash a true HEPA paper filter."
    else:
        purifier_rec = (
            "Without a dedicated air purifier, create one 'clean-air room' by minimizing drafts, avoiding indoor smoke, and keeping doors shut during smog peaks."
        )
        purifier_hack = "For severe winter smog days, a DIY box-fan + MERV-13 filter (Corsi-Rosenthal style) can significantly lower indoor particulates at low cost."

    items.append(
        IndoorGuidanceItem(
            topic="filtration",
            title="Air Purifier & Clean-Room Setup",
            recommendation=purifier_rec,
            timing_advice="Operate on medium/high for 30 minutes before sleep, then switch to quiet mode overnight.",
            reason=f"Adapted for {req.housing_type} housing with household size {req.household_size}.",
            low_cost_hack=purifier_hack,
            priority="high" if poor_outdoor else "low",
        )
    )

    if req.has_kitchen_exhaust:
        cooking_rec = (
            "Turn on your kitchen exhaust fan before igniting the stove and leave it running 10-15 minutes after cooking."
        )
    else:
        cooking_rec = (
            "Without a mechanical exhaust hood, cook with lids on, use rear burners, and briefly vent the kitchen window during high-heat frying."
        )

    items.append(
        IndoorGuidanceItem(
            topic="cooking_pollution",
            title="Cooking Smoke & Fine Particulate Control",
            recommendation=cooking_rec,
            timing_advice=(
                "High-smoke frying generates steep indoor PM2.5 spikes; batch heavy cooking during cleaner afternoon windows."
                if req.cooking_smoke_level in {"high", "moderate"}
                else "Keep exhaust active even when boiling or simmering with gas stoves to vent NO₂."
            ),
            reason="Cooking aerosols and gas combustion are leading indoor sources of PM2.5 and NO₂.",
            low_cost_hack="Clean greasy range-hood mesh filters every 2-4 weeks with warm soapy water so airflow stays unobstructed.",
            priority="high" if req.cooking_smoke_level == "high" or not req.has_kitchen_exhaust else "medium",
        )
    )

    items.append(
        IndoorGuidanceItem(
            topic="dust_management",
            title="Dust Management Without Resuspension",
            recommendation="Use damp microfiber mopping and wet wiping instead of dry brooms or feather dusters.",
            timing_advice="Clean floors mid-morning when outdoor dust infiltration is lowest; leave shoes at the entryway.",
            reason="Dry sweeping launches settled fine particles back into the breathing zone for hours.",
            low_cost_hack="Place a washable doormat outside and inside the front door and adopt a shoes-off entryway habit.",
            priority="medium",
        )
    )

    source_rec = (
        "Pause burning incense, dhoop, scented candles, or mosquito coils indoors during winter smog alerts."
        if req.uses_incense_or_candles
        else "Keep indoor spaces smoke-free and choose low-VOC or unscented cleaning products."
    )
    items.append(
        IndoorGuidanceItem(
            topic="indoor_sources",
            title="Indoor Combustion & VOC Source Control",
            recommendation=source_rec,
            timing_advice="If ceremonial incense is used, place near an open exhaust vent only during cleaner outdoor periods.",
            reason="Smoldering incense and candles release concentrated ultra-fine particulates indoors.",
            low_cost_hack="Swap aerosol air fresheners for baking-soda odor absorbers and simmering citrus peel or herbs.",
            priority="high" if req.uses_incense_or_candles else "low",
        )
    )

    return IndoorGuidanceResponse(
        location=air_quality.location,
        outdoor_aqi=air_quality.aqi,
        outdoor_pm25=pm25_val,
        outdoor_category=cat,
        data_status=air_quality.status,
        ventilation_verdict=ventilation_verdict,
        recommended_ventilation_window=best_window,
        sensor_limitation_notice=SENSOR_LIMITATION_NOTICE,
        guidance_items=items,
        ai_summary=None,
        used_fallback=True,
    )
