"""Indoor Air Quality Assistant route."""

from fastapi import APIRouter

from app.api.deps import fetch_environmental_bundle
from app.schemas.lifestyle import IndoorGuidanceRequest, IndoorGuidanceResponse
from app.services.air_quality import get_air_quality
from app.services.indoor_guidance import build_indoor_guidance
from app.services.locations import resolve_location
from app.services.trends import get_trends
from app.services.weather import get_weather

router = APIRouter(prefix="/indoor", tags=["indoor"])


@router.post("/guidance", response_model=IndoorGuidanceResponse)
async def get_indoor_guidance(
    body: IndoorGuidanceRequest,
) -> IndoorGuidanceResponse:
    """Evaluate outdoor conditions and household factors to generate indoor guidance."""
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
    return build_indoor_guidance(req=body, air_quality=aq, weather=wx, trends=trends)
