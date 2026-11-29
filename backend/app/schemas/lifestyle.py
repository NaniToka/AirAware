"""Indoor air-quality guidance and sustainable emissions impact schemas."""

from typing import Dict, List, Optional

from pydantic import BaseModel, Field

from app.schemas.common import AqiCategory, DataStatus, LocationRef, SupportedLanguage


class IndoorGuidanceRequest(BaseModel):
    """Household context for context-aware indoor air-quality guidance."""

    latitude: float = Field(..., ge=-90.0, le=90.0)
    longitude: float = Field(..., ge=-180.0, le=180.0)
    location_name: Optional[str] = Field(default=None, max_length=120)
    has_air_purifier: bool = False
    has_kitchen_exhaust: bool = True
    housing_type: str = Field(default="apartment", max_length=40)
    can_control_windows: bool = True
    cooking_smoke_level: str = Field(default="moderate", max_length=24)
    uses_incense_or_candles: bool = False
    household_size: int = Field(default=3, ge=1, le=20)
    language: SupportedLanguage = SupportedLanguage.EN


class IndoorGuidanceItem(BaseModel):
    """Actionable indoor air quality strategy with clear evidence and limitations."""

    topic: str
    title: str
    recommendation: str
    timing_advice: str
    reason: str
    low_cost_hack: str
    priority: str


class IndoorGuidanceResponse(BaseModel):
    """Context-aware indoor air-quality report with explicit non-sensor disclosure."""

    location: LocationRef
    outdoor_aqi: Optional[int] = None
    outdoor_pm25: Optional[float] = None
    outdoor_category: AqiCategory
    data_status: DataStatus
    ventilation_verdict: str
    recommended_ventilation_window: Optional[str] = None
    sensor_limitation_notice: str
    guidance_items: List[IndoorGuidanceItem]
    ai_summary: Optional[str] = None
    used_fallback: bool = False


class ImpactCalculateRequest(BaseModel):
    """Inputs for comparing two daily transportation options."""

    current_mode: str = Field(..., min_length=2, max_length=40)
    alternative_mode: str = Field(..., min_length=2, max_length=40)
    distance_km: float = Field(..., gt=0.0, le=500.0)
    trips_per_week: int = Field(default=10, ge=1, le=50)
    save_estimate: bool = True
    language: SupportedLanguage = SupportedLanguage.EN


class TransportOptionResult(BaseModel):
    """Emissions estimate for a single transport mode."""

    mode: str
    label: str
    distance_km: float
    emission_factor_kg_per_km: float
    estimated_emissions_kg_per_trip: float
    weekly_emissions_kg: float
    annual_emissions_kg: float
    factor_source: str
    boundary_note: str


class ImpactCalculateResponse(BaseModel):
    """Transparent comparison between two travel choices."""

    formula: str
    current_option: TransportOptionResult
    alternative_option: TransportOptionResult
    savings_per_trip_kg: float
    weekly_savings_kg: float
    annual_savings_kg: float
    percent_reduction: float
    assumptions: List[str]
    aqi_scope_disclaimer: str
    sustainable_tips: List[str]
    ai_explanation: Optional[str] = None
    saved_estimate_id: Optional[str] = None


class SustainableAlternativeCard(BaseModel):
    """Actionable low-emission alternative across transport, household, or community."""

    id: str
    domain: str
    title: str
    description: str
    cost_level: str
    estimated_benefit_note: str
    best_when: str
    assumptions: str


class EmissionFactorInfo(BaseModel):
    """Metadata describing a supported transport mode and its emission factor."""

    mode: str
    label: str
    kg_co2e_per_pkm: float
    source: str
    assumptions: Dict[str, str]
