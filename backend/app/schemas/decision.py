"""Explainable Contextual Environmental Decision Engine and Planner schemas."""

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field

from app.schemas.common import AqiCategory, DataStatus, LocationRef, SupportedLanguage


class ExplainableRecommendation(BaseModel):
    """Traceable recommendation produced by the deterministic decision engine."""

    rule_id: str
    category: str
    title: str
    recommendation: str
    evidence: str
    reason: str
    confidence: str
    limitation: str
    alternative: str
    priority: str = "medium"


class DecisionEngineOutput(BaseModel):
    """Complete 6-step deterministic environmental evaluation bundle."""

    location: LocationRef
    situation_category: AqiCategory
    stagnation_risk: str
    data_status: DataStatus
    official_advisory_action: str
    lowest_exposure_window: Optional[str] = None
    recommendations: List[ExplainableRecommendation]
    trace_steps: List[Dict[str, Any]]
    safety_constraints: List[str]


class DailyPlannerRequest(BaseModel):
    """Inputs for generating an adaptive low-emission daily routine."""

    latitude: float = Field(..., ge=-90.0, le=90.0)
    longitude: float = Field(..., ge=-180.0, le=180.0)
    location_name: Optional[str] = Field(default=None, max_length=120)
    persona: str = Field(default="student", max_length=40)
    work_start_hour: int = Field(default=9, ge=0, le=23)
    work_end_hour: int = Field(default=17, ge=0, le=23)
    commute_mode: str = Field(default="two_wheeler", max_length=40)
    commute_duration_minutes: int = Field(default=30, ge=0, le=360)
    outdoor_activity_preference: str = Field(default="jogging", max_length=60)
    priority: str = Field(default="reduce_exposure_and_emissions", max_length=60)
    has_air_purifier: bool = False
    language: SupportedLanguage = SupportedLanguage.EN


class RoutineSlot(BaseModel):
    """Single time-slotted recommendation in the daily routine plan."""

    time_window: str
    phase: str
    action_title: str
    guidance: str
    exposure_level: str
    low_emission_alternative: str
    evidence_note: str


class DailyPlannerResponse(BaseModel):
    """Personalized low-emission daily routine plan backed by decision trace."""

    plan_id: str
    plan_date: str
    location: LocationRef
    persona: str
    aqi_snapshot: Optional[int] = None
    aqi_category: AqiCategory
    data_status: DataStatus
    summary: str
    slots: List[RoutineSlot]
    decision_output: DecisionEngineOutput
    ai_narrative: Optional[str] = None
    used_fallback: bool = False
    disclaimer: str
