"""User personalization preferences routes with strict per-user access control."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import (
    ensure_user_preferences,
    get_current_user,
    preferences_to_payload,
)
from app.core.database import get_db
from app.models.db_models import User
from app.schemas.user import UserPreferencesPayload

router = APIRouter(prefix="/preferences", tags=["preferences"])


@router.get("", response_model=UserPreferencesPayload)
def get_preferences(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> UserPreferencesPayload:
    """Retrieve the authenticated user's preferences."""
    pref = ensure_user_preferences(db, current_user)
    return preferences_to_payload(current_user, pref)


@router.put("", response_model=UserPreferencesPayload)
def update_preferences(
    body: UserPreferencesPayload,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> UserPreferencesPayload:
    """Persist updated lifestyle, location, and indoor resource preferences."""
    pref = ensure_user_preferences(db, current_user)
    current_user.preferred_language = body.preferred_language.value
    pref.preferred_location = body.preferred_location.model_dump()
    pref.persona = body.persona
    pref.commute_mode = body.commute_mode
    pref.commute_duration_minutes = body.commute_duration_minutes
    pref.work_schedule = body.work_schedule
    pref.activity_preferences = body.activity_preferences
    pref.indoor_resources = body.indoor_resources
    pref.accessibility_preferences = body.accessibility_preferences

    db.add(current_user)
    db.add(pref)
    db.commit()
    db.refresh(current_user)
    db.refresh(pref)
    return preferences_to_payload(current_user, pref)
