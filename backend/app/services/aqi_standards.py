"""Authoritative AQI standard mappings and WHO 2021 pollutant reference thresholds.

Note: AirAware AI preserves source-provided AQI indices (such as US EPA AQI from
Open-Meteo) and NEVER synthesizes an AQI number by averaging raw pollutant
concentrations.
"""

from typing import Dict, Optional, Tuple

from app.schemas.common import AqiCategory

POLLUTANT_METADATA: Dict[str, Dict[str, Optional[float] | str]] = {
    "pm2_5": {
        "code": "pm2_5",
        "label": "PM2.5 (Fine Particulate Matter)",
        "unit": "µg/m³",
        "who_24h_guideline": 15.0,
    },
    "pm10": {
        "code": "pm10",
        "label": "PM10 (Coarse Particulate Matter)",
        "unit": "µg/m³",
        "who_24h_guideline": 45.0,
    },
    "nitrogen_dioxide": {
        "code": "no2",
        "label": "NO₂ (Nitrogen Dioxide)",
        "unit": "µg/m³",
        "who_24h_guideline": 25.0,
    },
    "sulphur_dioxide": {
        "code": "so2",
        "label": "SO₂ (Sulfur Dioxide)",
        "unit": "µg/m³",
        "who_24h_guideline": 40.0,
    },
    "ozone": {
        "code": "o3",
        "label": "O₃ (Ground-level Ozone)",
        "unit": "µg/m³",
        "who_24h_guideline": 100.0,
    },
    "carbon_monoxide": {
        "code": "co",
        "label": "CO (Carbon Monoxide)",
        "unit": "µg/m³",
        "who_24h_guideline": 4000.0,
    },
}


def classify_us_aqi(us_aqi: Optional[int]) -> Tuple[AqiCategory, str, str]:
    """Classify a source-provided US EPA AQI value into category, label, and advisory."""
    if us_aqi is None:
        return (
            AqiCategory.UNKNOWN,
            "Unavailable",
            "Source AQI index is unavailable; inspect individual pollutant concentrations and local advisories.",
        )
    if us_aqi <= 50:
        return (
            AqiCategory.GOOD,
            "Good (0-50)",
            "Air quality poses minimal risk for most outdoor activities.",
        )
    if us_aqi <= 100:
        return (
            AqiCategory.MODERATE,
            "Moderate (51-100)",
            "Air quality is acceptable; unusually sensitive individuals should monitor symptoms during prolonged outdoor exertion.",
        )
    if us_aqi <= 150:
        return (
            AqiCategory.SENSITIVE,
            "Unhealthy for Sensitive Groups (101-150)",
            "Children, older adults, and people with respiratory or heart sensitivity should reduce prolonged or heavy outdoor exertion.",
        )
    if us_aqi <= 200:
        return (
            AqiCategory.POOR,
            "Unhealthy (151-200)",
            "Everyone may begin to experience effects; shift strenuous workouts indoors and shorten roadside exposure.",
        )
    if us_aqi <= 300:
        return (
            AqiCategory.VERY_POOR,
            "Very Unhealthy (201-300)",
            "Elevated health risk for all groups; avoid strenuous outdoor exertion, keep windows sealed during peaks, and use indoor filtration if available.",
        )
    return (
        AqiCategory.SEVERE,
        "Hazardous (301+)",
        "Severe pollution alert; avoid non-essential outdoor activity, follow municipal emergency advisories, and prioritize cleaner indoor air.",
    )


def classify_from_pm25_fallback(pm25: Optional[float]) -> Tuple[AqiCategory, str, str]:
    """Classify general severity from PM2.5 µg/m³ only when source AQI is absent, without fabricating an AQI integer."""
    if pm25 is None:
        return classify_us_aqi(None)
    if pm25 <= 12.0:
        return (
            AqiCategory.GOOD,
            "Low PM2.5 (AQI Unavailable)",
            "PM2.5 is within low range, though source AQI index is unavailable.",
        )
    if pm25 <= 35.4:
        return (
            AqiCategory.MODERATE,
            "Moderate PM2.5 (AQI Unavailable)",
            "PM2.5 is moderate; source AQI is unavailable so review individual readings.",
        )
    if pm25 <= 55.4:
        return (
            AqiCategory.SENSITIVE,
            "Elevated PM2.5 (AQI Unavailable)",
            "PM2.5 is elevated for sensitive groups; source AQI index is unavailable.",
        )
    if pm25 <= 150.4:
        return (
            AqiCategory.POOR,
            "High PM2.5 (AQI Unavailable)",
            "PM2.5 concentration is high; reduce outdoor exertion and check official advisories.",
        )
    return (
        AqiCategory.VERY_POOR,
        "Very High PM2.5 (AQI Unavailable)",
        "PM2.5 concentration is very high; limit outdoor exposure and use indoor mitigation.",
    )
