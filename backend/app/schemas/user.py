"""Assistant chat, user preferences, and authentication schemas."""

import json
import re
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field, field_validator

from app.schemas.common import LocationRef, SupportedLanguage
from app.schemas.decision import DecisionEngineOutput

EMAIL_REGEX = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
SLUG_REGEX = re.compile(r"^[a-z0-9_-]{1,40}$")


def _validate_bounded_context_dict(value: Dict[str, Any]) -> Dict[str, Any]:
    """Ensure preference context JSON objects stay compact and bounded in key count."""
    if len(value) > 20:
        raise ValueError("Preference section exceeds maximum allowed key count (20).")
    encoded = json.dumps(value, default=str)
    if len(encoded) > 4096:
        raise ValueError("Preference section exceeds maximum allowed payload size.")
    return value


class AuthRegisterRequest(BaseModel):
    """Optional account creation request."""

    email: str = Field(..., min_length=5, max_length=255)
    password: str = Field(..., min_length=8, max_length=128)
    display_name: str = Field(default="Community Member", min_length=1, max_length=120)
    preferred_language: SupportedLanguage = SupportedLanguage.EN

    @field_validator("email")
    @classmethod
    def validate_email_format(cls, value: str) -> str:
        cleaned = value.strip().lower()
        if not EMAIL_REGEX.match(cleaned):
            raise ValueError("Enter a valid email address.")
        return cleaned


class AuthLoginRequest(BaseModel):
    """Account sign-in request."""

    email: str = Field(..., min_length=5, max_length=255)
    password: str = Field(..., min_length=1, max_length=128)

    @field_validator("email")
    @classmethod
    def validate_email_format(cls, value: str) -> str:
        cleaned = value.strip().lower()
        if not EMAIL_REGEX.match(cleaned):
            raise ValueError("Enter a valid email address.")
        return cleaned


class AuthSessionResponse(BaseModel):
    """Session bootstrap or login payload."""

    user_id: str
    display_name: str
    email: Optional[str] = None
    is_anonymous: bool
    preferred_language: SupportedLanguage
    access_token: str
    token_type: str = "bearer"


class UserPreferencesPayload(BaseModel):
    """Editable user context for personalization without sensitive medical collection."""

    preferred_language: SupportedLanguage = SupportedLanguage.EN
    preferred_location: LocationRef = Field(
        default_factory=lambda: LocationRef(
            id="delhi",
            name="New Delhi",
            country="India",
            region="Delhi",
            latitude=28.6139,
            longitude=77.209,
            timezone_name="Asia/Kolkata",
        )
    )
    persona: str = Field(default="family", max_length=40)
    commute_mode: str = Field(default="public_bus", max_length=40)
    commute_duration_minutes: int = Field(default=35, ge=0, le=360)
    work_schedule: Dict[str, Any] = Field(
        default_factory=lambda: {"start_hour": 9, "end_hour": 17, "days": "mon-fri"}
    )
    activity_preferences: Dict[str, Any] = Field(
        default_factory=lambda: {
            "outdoor_frequency": "daily",
            "preferred_window": "morning",
            "intensity": "moderate",
            "household_size": 3,
        }
    )
    indoor_resources: Dict[str, Any] = Field(
        default_factory=lambda: {
            "has_air_purifier": False,
            "has_kitchen_exhaust": True,
            "housing_type": "apartment",
            "can_control_windows": True,
            "cooking_smoke_level": "moderate",
            "uses_incense_or_candles": False,
        }
    )
    accessibility_preferences: Dict[str, Any] = Field(
        default_factory=lambda: {"simple_language": True, "high_contrast_charts": False}
    )

    @field_validator("persona", "commute_mode")
    @classmethod
    def validate_slug(cls, value: str) -> str:
        cleaned = value.strip().lower()
        if not SLUG_REGEX.match(cleaned):
            raise ValueError("Invalid identifier slug format.")
        return cleaned

    @field_validator(
        "work_schedule",
        "activity_preferences",
        "indoor_resources",
        "accessibility_preferences",
    )
    @classmethod
    def validate_context_bounds(cls, value: Dict[str, Any]) -> Dict[str, Any]:
        return _validate_bounded_context_dict(value)


class AssistantChatRequest(BaseModel):
    """Context-aware conversational request to AirAware AI."""

    message: str = Field(..., min_length=1, max_length=2000)
    session_id: Optional[str] = Field(default=None, max_length=64)
    latitude: Optional[float] = Field(default=None, ge=-90.0, le=90.0)
    longitude: Optional[float] = Field(default=None, ge=-180.0, le=180.0)
    location_name: Optional[str] = Field(default=None, max_length=120)
    language: Optional[SupportedLanguage] = None


class KnowledgeSourceCitation(BaseModel):
    """Authoritative reference document metadata attached to AI responses."""

    id: str
    title: str
    source: str
    published_or_updated: str
    jurisdiction: str
    applicable_standard: str
    reference_url: str


class StructuredAssistantReply(BaseModel):
    """Structured grounded response returned by the GenAI assistant."""

    reply_mode: str = Field(
        default="advisory",
        description="'conversational' for greetings/small-talk, 'advisory' for 6-part environmental guidance.",
    )
    direct_answer: str
    environmental_context: str
    personalized_recommendations: List[str]
    explanation: str
    sustainable_alternative: str
    data_limitations: str
    safety_disclaimer: str


class AssistantChatResponse(BaseModel):
    """Full conversational response returned by /api/v1/assistant/chat."""

    session_id: str
    message_id: str
    language: SupportedLanguage
    structured_reply: StructuredAssistantReply
    formatted_text: str
    sources: List[KnowledgeSourceCitation]
    decision_output: DecisionEngineOutput
    model_used: str
    used_fallback: bool = False
    safety_checks_passed: bool = True
    created_at: str
