"""Location intelligence service: coordinate validation, search, and resolution."""

import logging
import re
from typing import List, Optional

import httpx

from app.core.cache import app_cache
from app.core.config import get_settings
from app.core.exceptions import UpstreamUnavailableError, ValidationDomainError
from app.core.http_client import fetch_json
from app.schemas.common import LocationRef
from app.services.city_catalog import (
    CITY_BY_ID,
    CURATED_CITIES,
    find_nearest_curated_city,
)

logger = logging.getLogger(__name__)


def validate_coordinates(latitude: float, longitude: float) -> None:
    """Reject out-of-range or NaN geographic coordinates."""
    if not (-90.0 <= latitude <= 90.0) or not (-180.0 <= longitude <= 180.0):
        raise ValidationDomainError(
            "Coordinates must fall within latitude [-90, 90] and longitude [-180, 180].",
            details={"latitude": latitude, "longitude": longitude},
        )


def resolve_location(
    latitude: Optional[float] = None,
    longitude: Optional[float] = None,
    city_id: Optional[str] = None,
    location_name: Optional[str] = None,
) -> LocationRef:
    """Resolve coordinates or supported city ID into a normalized LocationRef."""
    if city_id:
        normalized_id = city_id.strip().lower()
        if normalized_id in CITY_BY_ID:
            return CITY_BY_ID[normalized_id]
        raise ValidationDomainError(
            f"Unsupported city identifier '{city_id}'. Provide coordinates or search locations.",
            details={"city_id": city_id},
        )

    if latitude is None or longitude is None:
        return CITY_BY_ID["delhi"]

    validate_coordinates(latitude, longitude)
    nearest = find_nearest_curated_city(latitude, longitude, max_distance_km=15.0)
    if nearest and not location_name:
        return nearest

    clean_name = (location_name or f"Custom ({latitude:.3f}, {longitude:.3f})").strip()
    slug = re.sub(r"[^a-z0-9]+", "-", clean_name.lower()).strip("-") or "custom"
    return LocationRef(
        id=f"{slug}-{latitude:.2f}-{longitude:.2f}",
        name=clean_name,
        country=nearest.country if nearest else "",
        region=nearest.region if nearest else None,
        latitude=round(latitude, 4),
        longitude=round(longitude, 4),
        timezone_name=nearest.timezone_name if nearest else "auto",
    )


async def search_locations(
    query: str,
    limit: int = 8,
    client: Optional[httpx.AsyncClient] = None,
) -> List[LocationRef]:
    """Search global cities via Open-Meteo Geocoding with curated catalog fallback."""
    cleaned = query.strip()
    if not cleaned:
        return CURATED_CITIES[:limit]

    q_lower = cleaned.lower()
    local_matches = [
        city
        for city in CURATED_CITIES
        if q_lower in city.name.lower()
        or q_lower in city.country.lower()
        or (city.region and q_lower in city.region.lower())
    ]

    cache_key = f"geo:{q_lower}:{limit}"
    cached = app_cache.get(cache_key)
    if cached is not None:
        return [LocationRef(**item) for item in cached]

    settings = get_settings()
    results: List[LocationRef] = list(local_matches)
    seen_coords = {(round(c.latitude, 2), round(c.longitude, 2)) for c in results}

    try:
        data = await fetch_json(
            settings.open_meteo_geocoding_url,
            params={"name": cleaned, "count": limit, "language": "en", "format": "json"},
            service_name="open_meteo_geocoding",
            client=client,
        )
        for item in data.get("results", []) or []:
            lat = float(item["latitude"])
            lon = float(item["longitude"])
            key = (round(lat, 2), round(lon, 2))
            if key in seen_coords:
                continue
            seen_coords.add(key)
            name = item.get("name", "Unknown")
            country = item.get("country", "")
            region = item.get("admin1")
            slug = re.sub(r"[^a-z0-9]+", "-", f"{name}-{country}".lower()).strip("-")
            results.append(
                LocationRef(
                    id=f"{slug}-{item.get('id', 'loc')}",
                    name=name,
                    country=country,
                    region=region,
                    latitude=round(lat, 4),
                    longitude=round(lon, 4),
                    timezone_name=item.get("timezone", "UTC"),
                    population=item.get("population"),
                )
            )
    except UpstreamUnavailableError as exc:
        logger.warning("Geocoding upstream failed, returning curated matches: %s", exc.message)

    sliced = results[:limit]
    app_cache.set(cache_key, [item.model_dump() for item in sliced], ttl_seconds=3600)
    return sliced
