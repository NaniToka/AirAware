"""Environmental telemetry, location search, trends, comparison, and knowledge routes."""

import asyncio
from typing import List, Optional

from fastapi import APIRouter, Depends, Query

from app.api.deps import get_optional_user
from app.models.db_models import User
from app.schemas.common import LocationRef
from app.schemas.decision import DecisionEngineOutput
from app.schemas.environment import (
    AirQualityResponse,
    CityComparisonItem,
    TrendsResponse,
    WeatherResponse,
)
from app.schemas.user import KnowledgeSourceCitation
from app.services.air_quality import get_air_quality
from app.services.comparison import compare_cities
from app.services.decision_engine import run_decision_engine
from app.services.knowledge_base import KNOWLEDGE_CORPUS, retrieve_knowledge
from app.services.locations import resolve_location, search_locations
from app.services.trends import get_trends
from app.services.weather import get_weather

router = APIRouter(tags=["environment"])


@router.get("/air-quality", response_model=AirQualityResponse)
async def fetch_air_quality(
    latitude: Optional[float] = Query(default=None, ge=-90.0, le=90.0),
    longitude: Optional[float] = Query(default=None, ge=-180.0, le=180.0),
    city_id: Optional[str] = Query(default=None, max_length=64),
    location_name: Optional[str] = Query(default=None, max_length=120),
    include_stations: bool = Query(default=True),
) -> AirQualityResponse:
    """Retrieve live air quality readings, pollutant breakdown, and freshness metadata."""
    location = resolve_location(latitude, longitude, city_id, location_name)
    return await get_air_quality(location, include_stations=include_stations)


@router.get("/weather", response_model=WeatherResponse)
async def fetch_weather(
    latitude: Optional[float] = Query(default=None, ge=-90.0, le=90.0),
    longitude: Optional[float] = Query(default=None, ge=-180.0, le=180.0),
    city_id: Optional[str] = Query(default=None, max_length=64),
    location_name: Optional[str] = Query(default=None, max_length=120),
) -> WeatherResponse:
    """Retrieve weather telemetry and winter smog stagnation risk."""
    location = resolve_location(latitude, longitude, city_id, location_name)
    return await get_weather(location)


@router.get("/locations/search", response_model=List[LocationRef])
async def search_supported_locations(
    q: str = Query(default="", max_length=120),
    limit: int = Query(default=8, ge=1, le=20),
) -> List[LocationRef]:
    """Search curated cities and global geocoded locations."""
    return await search_locations(query=q, limit=limit)


@router.get("/locations/compare", response_model=List[CityComparisonItem])
async def compare_supported_cities(
    cities: Optional[str] = Query(
        default=None,
        description="Comma-separated supported city IDs (e.g. delhi,mumbai,hyderabad)",
    ),
) -> List[CityComparisonItem]:
    """Compare live air-quality and weather metrics across supported cities."""
    city_ids = (
        [c.strip().lower() for c in cities.split(",") if c.strip()] if cities else None
    )
    return await compare_cities(city_ids=city_ids)


@router.get("/trends", response_model=TrendsResponse)
async def fetch_trends(
    latitude: Optional[float] = Query(default=None, ge=-90.0, le=90.0),
    longitude: Optional[float] = Query(default=None, ge=-180.0, le=180.0),
    city_id: Optional[str] = Query(default=None, max_length=64),
    location_name: Optional[str] = Query(default=None, max_length=120),
    hours: int = Query(default=48, ge=12, le=96),
) -> TrendsResponse:
    """Retrieve historical and short-horizon hourly environmental trends."""
    location = resolve_location(latitude, longitude, city_id, location_name)
    return await get_trends(location, hours=hours)


@router.get("/decision-evaluate", response_model=DecisionEngineOutput)
async def evaluate_decision_context(
    latitude: Optional[float] = Query(default=None, ge=-90.0, le=90.0),
    longitude: Optional[float] = Query(default=None, ge=-180.0, le=180.0),
    city_id: Optional[str] = Query(default=None, max_length=64),
    location_name: Optional[str] = Query(default=None, max_length=120),
    user: Optional[User] = Depends(get_optional_user),
) -> DecisionEngineOutput:
    """Run the 6-step Contextual Environmental Decision Engine for the selected location."""
    location = resolve_location(latitude, longitude, city_id, location_name)
    aq, wx, trends = await asyncio.gather(
        get_air_quality(location, include_stations=False),
        get_weather(location),
        get_trends(location, hours=48),
    )
    user_context = {}
    if user and user.preferences:
        pref = user.preferences
        user_context = {
            "persona": pref.persona,
            "commute_mode": pref.commute_mode,
            "intensity": (pref.activity_preferences or {}).get("intensity", "moderate"),
            "has_air_purifier": (pref.indoor_resources or {}).get(
                "has_air_purifier", False
            ),
            "cooking_smoke_level": (pref.indoor_resources or {}).get(
                "cooking_smoke_level", "moderate"
            ),
        }
    return run_decision_engine(aq, wx, user_context=user_context, trends=trends)


@router.get("/knowledge/search", response_model=List[KnowledgeSourceCitation])
def search_knowledge_sources(
    q: str = Query(default="", max_length=120),
) -> List[KnowledgeSourceCitation]:
    """List or search authoritative environmental knowledge sources."""
    docs = retrieve_knowledge(q, top_k=5) if q.strip() else KNOWLEDGE_CORPUS
    return [doc.to_citation() for doc in docs]
