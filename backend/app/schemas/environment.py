"""Air quality, weather, forecast, and trend Pydantic response schemas."""

from typing import List, Optional

from pydantic import BaseModel, Field

from app.schemas.common import AqiCategory, DataStatus, LocationRef, StationReading


class PollutantReading(BaseModel):
    """Single pollutant measurement with explicit units, provenance, and status."""

    code: str
    label: str
    value: Optional[float] = None
    unit: str
    who_24h_guideline: Optional[float] = None
    exceeds_who_guideline: Optional[bool] = None
    source: str
    observation_timestamp: Optional[str] = None
    status: DataStatus = DataStatus.CURRENT


class AirQualityResponse(BaseModel):
    """Full air-quality snapshot without synthetic AQI fabrication."""

    location: LocationRef
    aqi: Optional[int] = Field(
        default=None,
        description="Source-provided AQI index; null when upstream AQI is unavailable.",
    )
    aqi_standard: str
    aqi_category: AqiCategory
    category_label: str
    health_advisory_summary: str
    dominant_pollutant: Optional[str] = None
    pollutants: List[PollutantReading]
    source: str
    source_reference: str
    observation_timestamp: Optional[str] = None
    retrieval_timestamp: str
    status: DataStatus
    is_synthetic_aqi: bool = False
    data_notice: Optional[str] = None
    nearby_stations: List[StationReading] = Field(default_factory=list)


class WeatherResponse(BaseModel):
    """Weather telemetry and winter smog stagnation diagnostics."""

    location: LocationRef
    temperature_c: Optional[float] = None
    apparent_temperature_c: Optional[float] = None
    humidity_percent: Optional[float] = None
    wind_speed_kmh: Optional[float] = None
    wind_direction_deg: Optional[float] = None
    surface_pressure_hpa: Optional[float] = None
    precipitation_mm: Optional[float] = None
    weather_condition: str = "Unknown"
    stagnation_risk: str = "unknown"
    stagnation_explanation: str = ""
    source: str
    source_reference: str
    observation_timestamp: Optional[str] = None
    retrieval_timestamp: str
    status: DataStatus


class HourlyTrendPoint(BaseModel):
    """Single hourly data point for charts and exposure-window analysis."""

    timestamp: str
    hour_label: str
    us_aqi: Optional[int] = None
    pm25: Optional[float] = None
    pm10: Optional[float] = None
    no2: Optional[float] = None
    o3: Optional[float] = None
    temperature_c: Optional[float] = None
    wind_speed_kmh: Optional[float] = None
    is_forecast: bool = False


class TrendsResponse(BaseModel):
    """Historical and short-horizon forecast environmental trends."""

    location: LocationRef
    hours_requested: int
    points: List[HourlyTrendPoint]
    lowest_exposure_window: Optional[str] = None
    peak_pollution_window: Optional[str] = None
    source: str
    retrieval_timestamp: str
    status: DataStatus


class CityComparisonItem(BaseModel):
    """Normalized summary row for multi-city watchlist comparison."""

    location: LocationRef
    aqi: Optional[int] = None
    aqi_standard: str
    aqi_category: AqiCategory
    category_label: str
    pm25: Optional[float] = None
    pm10: Optional[float] = None
    temperature_c: Optional[float] = None
    wind_speed_kmh: Optional[float] = None
    status: DataStatus
    observation_timestamp: Optional[str] = None
