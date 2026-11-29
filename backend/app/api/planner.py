"""Daily Routine Planner routes with user-scoped plan persistence."""

from datetime import datetime, timezone

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import ensure_user_preferences, fetch_environmental_bundle, get_current_user
from app.core.database import get_db
from app.core.exceptions import AirAwareError
from app.models.db_models import DailyPlan, User
from app.schemas.decision import DailyPlannerRequest, DailyPlannerResponse
from app.services.air_quality import get_air_quality
from app.services.locations import resolve_location
from app.services.planner import generate_daily_plan
from app.services.trends import get_trends
from app.services.weather import get_weather

router = APIRouter(prefix="/planner", tags=["planner"])


@router.post("/generate", response_model=DailyPlannerResponse)
async def create_daily_plan(
    body: DailyPlannerRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DailyPlannerResponse:
    """Generate and persist a personalized low-emission daily routine."""
    location = resolve_location(
        latitude=body.latitude,
        longitude=body.longitude,
        location_name=body.location_name,
    )
    aq, wx, trends = await fetch_environmental_bundle(
        location,
        aq_fn=get_air_quality,
        wx_fn=get_weather,
        trends_fn=get_trends,
    )

    plan = generate_daily_plan(req=body, air_quality=aq, weather=wx, trends=trends)

    record = DailyPlan(
        id=plan.plan_id,
        user_id=current_user.id,
        plan_date=plan.plan_date,
        location_name=location.name,
        recommendations=plan.model_dump(),
    )
    db.add(record)
    db.commit()
    return plan


@router.get("/today", response_model=DailyPlannerResponse)
async def get_today_plan(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DailyPlannerResponse:
    """Retrieve today's saved routine for the authenticated user, or generate one from saved preferences."""
    today_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    existing = (
        db.query(DailyPlan)
        .filter(DailyPlan.user_id == current_user.id, DailyPlan.plan_date == today_str)
        .order_by(DailyPlan.created_at.desc())
        .first()
    )
    if existing is not None:
        return DailyPlannerResponse(**existing.recommendations)

    pref = ensure_user_preferences(db, current_user)
    loc = pref.preferred_location or {}
    schedule = pref.work_schedule or {}
    activity = pref.activity_preferences or {}
    indoor = pref.indoor_resources or {}

    try:
        req = DailyPlannerRequest(
            latitude=float(loc.get("latitude", 28.6139)),
            longitude=float(loc.get("longitude", 77.2090)),
            location_name=str(loc.get("name", "New Delhi")),
            persona=pref.persona,
            work_start_hour=int(schedule.get("start_hour", 9)),
            work_end_hour=int(schedule.get("end_hour", 17)),
            commute_mode=pref.commute_mode,
            commute_duration_minutes=pref.commute_duration_minutes,
            outdoor_activity_preference=str(activity.get("outdoor_frequency", "walking")),
            has_air_purifier=bool(indoor.get("has_air_purifier", False)),
        )
    except Exception as exc:
        raise AirAwareError("Stored preference profile is invalid.") from exc

    return await create_daily_plan(req, current_user=current_user, db=db)
