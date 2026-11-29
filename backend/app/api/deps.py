"""Shared FastAPI dependencies for user authentication, isolation, and environmental bundles."""

import asyncio
from typing import Any, Awaitable, Callable, Dict, Optional, Tuple

from fastapi import Depends, Header
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.exceptions import UnauthorizedAccessError
from app.core.security import decode_session_token, extract_bearer_token
from app.models.db_models import User, UserPreference
from app.schemas.common import LocationRef, SupportedLanguage
from app.schemas.environment import AirQualityResponse, TrendsResponse, WeatherResponse
from app.schemas.user import UserPreferencesPayload


def ensure_user_preferences(db: Session, user: User) -> UserPreference:
    """Return existing UserPreference row or initialize defaults for user."""
    if user.preferences is not None:
        return user.preferences
    pref = UserPreference(user_id=user.id)
    db.add(pref)
    db.commit()
    db.refresh(pref)
    return pref


def build_user_context(pref: Optional[UserPreference]) -> Dict[str, Any]:
    """Extract normalized lifestyle and household context dictionary from UserPreference."""
    if pref is None:
        return {}
    activity = pref.activity_preferences or {}
    indoor = pref.indoor_resources or {}
    return {
        "persona": pref.persona,
        "commute_mode": pref.commute_mode,
        "commute_duration_minutes": pref.commute_duration_minutes,
        "work_schedule": pref.work_schedule,
        "intensity": activity.get("intensity", "moderate"),
        "has_air_purifier": indoor.get("has_air_purifier", False),
        "cooking_smoke_level": indoor.get("cooking_smoke_level", "moderate"),
    }


async def fetch_environmental_bundle(
    location: LocationRef,
    aq_fn: Callable[..., Awaitable[AirQualityResponse]],
    wx_fn: Callable[..., Awaitable[WeatherResponse]],
    trends_fn: Callable[..., Awaitable[TrendsResponse]],
    include_stations: bool = False,
    hours: int = 48,
) -> Tuple[AirQualityResponse, WeatherResponse, TrendsResponse]:
    """Fetch air quality, weather, and trends concurrently for a location."""
    aq, wx, trends = await asyncio.gather(
        aq_fn(location, include_stations=include_stations),
        wx_fn(location),
        trends_fn(location, hours=hours),
    )
    return aq, wx, trends


def preferences_to_payload(user: User, pref: UserPreference) -> UserPreferencesPayload:
    """Convert ORM User + UserPreference into Pydantic schema."""
    loc_data = pref.preferred_location or {}
    lang = SupportedLanguage.EN
    try:
        lang = SupportedLanguage(user.preferred_language)
    except ValueError:
        lang = SupportedLanguage.EN
    return UserPreferencesPayload(
        preferred_language=lang,
        preferred_location=LocationRef(**loc_data),
        persona=pref.persona,
        commute_mode=pref.commute_mode,
        commute_duration_minutes=pref.commute_duration_minutes,
        work_schedule=pref.work_schedule or {},
        activity_preferences=pref.activity_preferences or {},
        indoor_resources=pref.indoor_resources or {},
        accessibility_preferences=pref.accessibility_preferences or {},
    )


def get_current_user(
    authorization: Optional[str] = Header(default=None),
    x_session_token: Optional[str] = Header(default=None, alias="X-Session-Token"),
    db: Session = Depends(get_db),
) -> User:
    """Require a valid signed session token and return the owning User record."""
    token = extract_bearer_token(authorization, x_session_token)
    if not token:
        raise UnauthorizedAccessError(
            "Missing session token. Obtain a workspace session via POST /api/v1/auth/session."
        )
    payload = decode_session_token(token)
    user_id = str(payload["sub"])
    user = db.get(User, user_id)
    if user is None:
        raise UnauthorizedAccessError("Session user no longer exists.")
    return user


def get_optional_user(
    authorization: Optional[str] = Header(default=None),
    x_session_token: Optional[str] = Header(default=None, alias="X-Session-Token"),
    db: Session = Depends(get_db),
) -> Optional[User]:
    """Return authenticated User when token is provided, or None for public read routes."""
    token = extract_bearer_token(authorization, x_session_token)
    if not token:
        return None
    payload = decode_session_token(token)
    return db.get(User, str(payload["sub"]))
